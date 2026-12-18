#!/usr/bin/env python3
"""seo_math.py: the counting half of the SEO content toolkit. Standard library only.

Search engines still count. This script measures the pages that rank for a
keyword and turns them into hard targets (word count, term ranges, page
elements, schema, keyword placement), then checks a draft against them.
Agents do the reading and the writing; every number comes from here.

Subcommands
  fetch      URL list -> raw HTML files (plain urllib; use a scraper tool when sites block it)
  import     scraper JSON (markdown + metadata) -> .md page with front matter, schema kept
  parse      one page -> JSON of what is on it (debugging)
  benchmark  folder of ranking pages -> benchmark.json, terms.csv, BENCHMARK.md
  audit      benchmark.json + draft or live page -> gap report and score
  overlap    keyword<TAB>url rows from SERPs -> keyword clusters that share a page

Pages can be .html (best: keeps JSON-LD schema) or .md. A .md page may start with
front matter:  ---  url: ...  title: ...  meta_description: ...  schema: Article, FAQPage
author: ...  date: ...  ---   (title defaults to the first "# " heading).

Method (own implementation of the term-range idea Kyle Roof describes publicly;
not Page Optimizer Pro's algorithm):
  * Terms are 1-3 word n-grams that don't start or end with a stopword.
  * A term is "important" when it appears on at least --min-share of benchmark pages.
  * Each page's count is turned into a rate per 1,000 words; the target range is the
    25th-75th percentile of those rates (zeros included), scaled to the target length.
  * Target length = median word count of the benchmark pages (range = p25-p75).
  * Danger zone = total important-term mentions more than 1 SD below the benchmark mean.
English stopwords only; for other languages pass --stopwords FILE (one per line).
"""
import argparse, csv, json, math, os, re, statistics, sys, urllib.request
from collections import Counter
from html.parser import HTMLParser

STOP = set("""a about above after again against all also am an and any are aren't as at be because been before being
below between both but by can can't cannot could couldn't did didn't do does doesn't doing don't down during each
even ever every few for from further get gets got had hadn't has hasn't have haven't having he her here hers herself
him himself his how however i if in into is isn't it it's its itself just let's like make many may me might more
most much must mustn't my myself near need new no nor not now of off often on once one only or other our ours
ourselves out over own per really same say says she should shouldn't since so some such than that that's the their
theirs them themselves then there there's these they they're this those though through to too under until up upon us
use used using very via was wasn't we we're well were weren't what what's when where which while who whom whose why
will with within without won't would wouldn't yes yet you you're your yours yourself yourselves
let lets behind works work thing things way ways lot lots bit keep keeps look looks sure right good great back makes
made take takes put go goes going want wants end start give gives find see sees know try tried come comes plus actually
probably simply quite pretty still already ago around away whether thanks thank click share comment comments
subscribe newsletter sign""".split())
NON_PAGE_SCHEMA = {"Person", "Organization", "ImageObject", "ListItem", "PostalAddress", "NewsMediaOrganization", "Brand",
                   "Offer", "WebSite", "SiteNavigationElement", "WPHeader", "WPFooter", "SearchAction", "Rating",
                   "AggregateRating", "VideoObject", "ContactPoint", "Place", "Answer", "Question", "HowToStep"}

SKIP_TAGS = {"script", "style", "noscript", "svg", "nav", "header", "footer", "aside", "form", "iframe", "template"}
VOID = {"br", "img", "hr", "meta", "link", "input", "source", "area", "base", "col", "embed", "param", "track", "wbr"}
TOKEN = re.compile(r"[^\W_]+(?:'[^\W_]+)?")
QUESTION_START = re.compile(r"^(how|what|why|when|where|which|who|can|does|do|is|are|should|will)\b", re.I)


# ---------------------------------------------------------------- parsing
class _HTML(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.title, self.meta, self.heads = "", "", []
        self.text_all, self.text_main = [], []
        self.skip = 0
        self.main = 0
        self.cur = None            # tag whose text we are capturing (title / h1-h6 / ld+json)
        self.buf = []
        self.el = Counter()
        self.el_main = Counter()
        self.ld = []
        self.author = False
        self.dates = False
        self.out_links = 0
        self.lists = []            # open ul/ol frames: [items, link_only_items, text_index, main_index, in_li_link, li_text]
        self.in_a = 0

    def _count(self, k):
        self.el[k] += 1
        if self.main:
            self.el_main[k] += 1

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "meta":
            n = (a.get("name") or a.get("property") or "").lower()
            if n in ("description", "og:description") and not self.meta:
                self.meta = a.get("content", "")
            if n in ("author", "article:author"):
                self.author = True
            if n in ("article:published_time", "article:modified_time", "date"):
                self.dates = True
            return
        if tag == "script" and (a.get("type") or "").lower() == "application/ld+json":
            self.cur, self.buf = "ld", []
            self.skip += 1
            return
        if tag in VOID:
            if tag == "img" and not self.skip and not self.in_a:
                self._count("images")
            return
        if tag in SKIP_TAGS:
            self.skip += 1
            return
        if self.skip:
            return
        if tag in ("main", "article"):
            self.main += 1
        if tag in ("title", "h1", "h2", "h3", "h4"):
            self.cur, self.buf = tag, []
        if tag in ("ul", "ol"):
            self.lists.append([0, 0, len(self.text_all), len(self.text_main), Counter()])
        elif tag == "li" and self.lists:
            self.lists[-1][0] += 1
            self.lists[-1][4] = Counter()
        elif tag == "table":
            self._count("tables")
        elif tag in ("video",) or (tag == "iframe" and "youtube" in (a.get("src") or "")):
            self._count("videos")
        elif tag in ("details",):
            self._count("accordions")
        elif tag == "time":
            self.dates = True
        elif tag == "a":
            self.in_a += 1
            rel = (a.get("rel") or "").lower()
            if "author" in rel:
                self.author = True
            if (a.get("href") or "").startswith("http"):
                self.out_links += 1
        cls = " ".join([a.get("class") or "", a.get("itemprop") or ""]).lower()
        if "author" in cls or "byline" in cls:
            self.author = True

    def handle_endtag(self, tag):
        if tag == "script" and self.cur == "ld":
            self.ld.append("".join(self.buf))
            self.cur = None
            self.skip = max(0, self.skip - 1)
            return
        if tag in SKIP_TAGS:
            self.skip = max(0, self.skip - 1)
            return
        if self.skip:
            return
        if tag == "a":
            self.in_a = max(0, self.in_a - 1)
        if tag == "li" and self.lists:
            c = self.lists[-1][4]
            if c["link"] and c["link"] >= 0.8 * (c["link"] + c["plain"]):
                self.lists[-1][1] += 1
        if tag in ("ul", "ol") and self.lists:
            items, link_only, ti, mi, _ = self.lists.pop()
            if items and link_only >= 0.6 * items:      # a menu, not content: drop its text too
                del self.text_all[ti:]
                del self.text_main[mi:]
            elif items:
                self._count("lists")
                for _ in range(items):
                    self._count("list_items")
        if tag in ("main", "article"):
            self.main = max(0, self.main - 1)
        if tag == self.cur:
            t = " ".join("".join(self.buf).split())
            if tag == "title":
                self.title = self.title or t
            elif t:
                self.heads.append((tag, t))
            self.cur = None
        if tag in ("p", "li", "h1", "h2", "h3", "h4", "td", "th", "div", "br", "tr"):
            self.text_all.append("\n")
            if self.main:
                self.text_main.append("\n")

    def handle_data(self, data):
        if self.cur in ("ld", "title", "h1", "h2", "h3", "h4"):
            self.buf.append(data)
            if self.cur in ("ld", "title"):
                return
        if self.skip:
            return
        if self.lists and data.strip():
            self.lists[-1][4]["link" if self.in_a else "plain"] += len(data.strip())
        self.text_all.append(data)
        if self.main:
            self.text_main.append(data)


def _schema_types(blobs):
    """Top-level JSON-LD types only (root objects and @graph items), not nested ones like Person or ImageObject."""
    types = set()

    def add(o):
        if isinstance(o, dict):
            if "@graph" in o:
                for x in o["@graph"]:
                    add(x)
            t = o.get("@type")
            for x in (t if isinstance(t, list) else [t]):
                if isinstance(x, str):
                    types.add(x)
        elif isinstance(o, list):
            for x in o:
                add(x)
    for b in blobs:
        try:
            add(json.loads(b))
        except Exception:
            continue
    return sorted(types)


def _front_matter(raw):
    meta = {}
    if raw.startswith("---"):
        end = raw.find("\n---", 3)
        if end != -1:
            for line in raw[3:end].splitlines():
                if ":" in line:
                    k, v = line.split(":", 1)
                    meta[k.strip().lower()] = v.strip().strip('"')
            raw = raw[end + 4:]
    return meta, raw


def parse_page(path):
    raw = open(path, encoding="utf-8", errors="replace").read()
    is_html = path.lower().endswith((".html", ".htm")) or raw.lstrip()[:15].lower().startswith(("<!doctype", "<html"))
    p = {"file": os.path.basename(path)}
    if is_html:
        h = _HTML()
        h.feed(raw)
        main = "".join(h.text_main)
        use_main = len(main.split()) >= 200
        text = main if use_main else "".join(h.text_all)
        heads = h.heads
        ld = " ".join(h.ld)
        p.update(title=h.title, meta_description=h.meta, schema=_schema_types(h.ld),
                 author=h.author or '"author"' in ld, dated=h.dates or '"datePublished"' in ld or '"dateModified"' in ld, outbound_links=h.out_links,
                 elements=dict(h.el_main if use_main else h.el))
        m = re.search(r'<link[^>]+rel=["\']canonical["\'][^>]+href=["\']([^"\']+)', raw, re.I)
        p["url"] = m.group(1) if m else ""
    else:
        meta, body = _front_matter(raw)
        body = re.sub(r"\[(ADD|IMAGE|TODO)[^\]]*\]", " ", body)   # writer placeholders aren't content
        # menu items and breadcrumbs: list lines that are nothing but a link
        body = "\n".join(l for l in body.splitlines()
                         if not re.match(r"^\s*([-*+]|\d+[.)])\s+\[[^\]]*\]\([^)]*\)\s*$", l))
        lines = body.splitlines()
        heads, el, in_list = [], Counter(), False
        for ln in lines:
            s = ln.strip()
            m = re.match(r"^(#{1,4})\s+(.*)", s)
            if m:
                heads.append((f"h{len(m.group(1))}", re.sub(r"[*_`\[\]]", "", m.group(2)).strip()))
            is_item = bool(re.match(r"^([-*+]|\d+[.)])\s+", s))
            if is_item:
                el["list_items"] += 1
                if not in_list:
                    el["lists"] += 1
            in_list = is_item or (in_list and s == "")
            if re.match(r"^\|.*\|$", s) and not re.match(r"^\|[\s:|-]+\|$", s):
                el["table_rows"] += 1
            el["images"] += len(re.findall(r"!\[[^\]]*\]\(", s))
            el["videos"] += len(re.findall(r"youtube\.com|youtu\.be|vimeo\.com", s))
        el["tables"] = sum(1 for i, l in enumerate(lines) if re.match(r"^\s*\|[\s:|-]+\|\s*$", l))
        el.pop("table_rows", None)
        text = re.sub(r"!\[[^\]]*\]\([^)]*\)", " ", body)
        text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)
        text = re.sub(r"[#>*_`|]", " ", text)
        h1 = [t for tag, t in heads if tag == "h1"]
        p.update(title=meta.get("title") or (h1[0] if h1 else ""), meta_description=meta.get("meta_description", ""),
                 schema=sorted(x.strip(" '\"") for x in meta.get("schema", "").strip("[]").split(",") if x.strip(" '\"")),
                 author=bool(meta.get("author")) or bool(re.search(r"^\s*(by|written by|author:)\s+[A-Z]", body, re.M | re.I)),
                 dated=bool(meta.get("date")) or bool(re.search(r"\b(updated|published|last reviewed)\b", body[:1500], re.I)),
                 outbound_links=len(re.findall(r"\]\(https?://", body)), elements=dict(el), url=meta.get("url", ""))
    text = text.replace("\u2019", "'").replace("\u2018", "'")
    words = TOKEN.findall(text.lower())
    p["h1"] = [t for tag, t in heads if tag == "h1"]
    p["h2"] = [t for tag, t in heads if tag == "h2"]
    p["h3"] = [t for tag, t in heads if tag in ("h3", "h4")]
    p["elements"]["faq_questions"] = sum(1 for tag, t in heads if tag != "h1" and (t.endswith("?") or QUESTION_START.match(t)))
    p["word_count"] = len(words)
    statements = " ".join(x for x in re.split(r"(?<=[.!?])\s+|\n+", text) if not x.strip().endswith("?"))
    p["first_person"] = len(re.findall(r"\b(i|we) (tested|tried|found|use|used|recommend|spent|visited|ran|measured)\b|\bin my experience\b|\bour (test|team)\b", statements.lower()))
    p["numbers"] = len(re.findall(r"\b\d[\d,.]*\s?(%|percent|minutes|hours|days|years|\$)?", text))
    p["_words"] = words
    return p


# ---------------------------------------------------------------- terms
def ngrams(words, stop):
    out = Counter()
    n = len(words)
    for i in range(n):
        w = words[i]
        if w not in stop and len(w) > 2 and not w.isdigit() and "'" not in w:
            out[w] += 1
        for k in (2, 3):
            if i + k <= n:
                g = words[i:i + k]
                if g[0] in stop or g[-1] in stop or "'" in g[0] or "'" in g[-1] or any(x.isdigit() for x in (g[0], g[-1])):
                    continue
                out[" ".join(g)] += 1
    return out


def pct(vals, q):
    v = sorted(vals)
    if not v:
        return 0.0
    k = (len(v) - 1) * q
    f, c = math.floor(k), math.ceil(k)
    return v[f] + (v[c] - v[f]) * (k - f)


def load_pages(folder, exclude):
    files = sorted(f for f in os.listdir(folder) if f.lower().endswith((".html", ".htm", ".md")) and not f.startswith("_"))
    pages = [parse_page(os.path.join(folder, f)) for f in files if f not in exclude]
    return [p for p in pages if p["word_count"] >= 100]


def kw_in(keyword, text, stop):
    t = " ".join(TOKEN.findall((text or "").lower()))
    kw = " ".join(TOKEN.findall(keyword.lower()))
    if kw and kw in t:
        return "exact"
    core = [w for w in kw.split() if w not in stop]
    tw = set(t.split())
    if core and all(w in tw or w.rstrip("s") in tw or w + "s" in tw for w in core):
        return "partial"
    return "missing"


def benchmark(args):
    stop = STOP | (set(open(args.stopwords).read().split()) if args.stopwords else set())
    pages = load_pages(args.folder, set(args.exclude or []))
    if len(pages) < 3:
        sys.exit(f"Need at least 3 readable pages (100+ words) in {args.folder}; found {len(pages)}.")
    n = len(pages)
    wc = [p["word_count"] for p in pages]
    target = args.target_words or int(statistics.median(wc))
    grams = [ngrams(p["_words"], stop) for p in pages]
    df = Counter()
    for g in grams:
        df.update(g.keys())
    need = max(2, math.ceil(args.min_share * n))
    cand = [t for t, d in df.items() if d >= need]
    rows = []
    for t in cand:
        counts = [g.get(t, 0) for g in grams]
        if max(counts) > 0.75 * sum(counts) and n >= 3:   # one page's quirk (its brand, its menu), not the topic's
            continue
        rates = [g.get(t, 0) * 1000 / p["word_count"] for g, p in zip(grams, pages)]
        lo, hi = pct(rates, .25) * target / 1000, pct(rates, .75) * target / 1000
        mean = statistics.mean(rates) * target / 1000
        mn = max(1, round(lo)) if df[t] / n >= .5 else round(lo)
        mx = max(mn, math.ceil(hi))
        place = sum(1 for p in pages if t in " ".join(TOKEN.findall(" ".join(p["h1"] + p["h2"] + p["h3"] + [p["title"]]).lower())))
        rows.append(dict(term=t, pages=df[t], share=round(df[t] / n, 2), min=mn, max=mx, avg=round(mean, 1),
                         in_headings=place, words=len(t.split())))
    # drop a shorter term when a longer one covers nearly all its uses (keeps the list readable)
    rows.sort(key=lambda r: (-r["share"], -r["avg"]))
    keep = []
    for r in rows:
        if r["words"] == 1:
            longer = [x for x in rows if x["words"] > 1 and f" {r['term']} " in f" {x['term']} " and x["avg"] >= .8 * r["avg"]]
            if longer:
                continue
        keep.append(r)
    keep.sort(key=lambda r: -(r["share"] * math.log1p(r["avg"])))
    keep = keep[:args.max_terms]
    core_n = 0
    for r in keep:
        is_core = r["share"] >= .7 and core_n < args.core_terms
        r["tier"] = "core" if is_core else "supporting"
        core_n += is_core
    terms = [r["term"] for r in keep]
    totals = [sum(g.get(t, 0) for t in terms) * target / p["word_count"] for g, p in zip(grams, pages)]
    el_keys = sorted({k for p in pages for k in p["elements"]})
    elements = {}
    for k in el_keys:
        vals = [p["elements"].get(k, 0) for p in pages]
        elements[k] = dict(share=round(sum(1 for v in vals if v) / n, 2), median=statistics.median(vals))
    schema = Counter(s for p in pages for s in set(p["schema"]))
    place = {}
    for field in ("title", "h1", "first_100_words", "url"):
        c = Counter()
        for p in pages:
            src = {"title": p["title"], "h1": " ".join(p["h1"]), "first_100_words": " ".join(p["_words"][:100]),
                   "url": re.sub(r"[-_/]", " ", p.get("url", ""))}[field]
            c[kw_in(args.keyword, src, stop)] += 1
        place[field] = {k: round(v / n, 2) for k, v in c.items()}
    bench = dict(keyword=args.keyword, pages=[dict(file=p["file"], url=p["url"], title=p["title"], word_count=p["word_count"],
                                                  important_mentions=round(t), schema=p["schema"], elements=p["elements"],
                                                  h2_count=len(p["h2"])) for p, t in zip(pages, totals)],
                 word_count=dict(target=target, p25=int(pct(wc, .25)), p75=int(pct(wc, .75)), min=min(wc), max=max(wc)),
                 important_mentions=dict(mean=round(statistics.mean(totals)), sd=round(statistics.pstdev(totals)),
                                         p25=round(pct(totals, .25)), p75=round(pct(totals, .75))),
                 h2_median=statistics.median([len(p["h2"]) for p in pages]),
                 elements=elements, schema={k: round(v / n, 2) for k, v in schema.most_common()},
                 keyword_placement=place, author_share=round(sum(p["author"] for p in pages) / n, 2),
                 dated_share=round(sum(p["dated"] for p in pages) / n, 2), terms=keep,
                 page_type=args.page_type or "",
                 method=dict(min_share=args.min_share, max_terms=args.max_terms, scaled_to_words=target))
    out = args.out or args.folder.rstrip("/") + "/.."
    os.makedirs(out, exist_ok=True)
    json.dump(bench, open(os.path.join(out, "benchmark.json"), "w"), indent=1)
    with open(os.path.join(out, "terms.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["term", "tier", "min", "max", "avg", "pages", "share", "in_headings"], extrasaction="ignore")
        w.writeheader()
        w.writerows(keep)
    md = render_benchmark(bench)
    open(os.path.join(out, "BENCHMARK.md"), "w").write(md)
    print(md)


def render_benchmark(b):
    n = len(b["pages"])
    L = [f"# Benchmark: {b['keyword']}", "", f"**Page type Google ranks:** {b.get('page_type') or 'not recorded (pass --page-type)'}", "",
         f"Built from {n} ranking pages. Every target below is scaled to **{b['word_count']['target']} words**.", "", "## Pages", "",
         "| File | Words | Important-term mentions | H2s | Schema |", "|---|---|---|---|---|"]
    for p in b["pages"]:
        L.append(f"| {p['file']} | {p['word_count']} | {p['important_mentions']} | {p['h2_count']} | {', '.join(p['schema']) or '—'} |")
    w, m = b["word_count"], b["important_mentions"]
    L += ["", "## Targets", "",
          f"- **Word count:** {w['target']} (range {w['p25']}–{w['p75']}; ranking pages ran {w['min']}–{w['max']}).",
          f"- **Important-term mentions:** {m['p25']}–{m['p75']} (mean {m['mean']}, SD {m['sd']}). "
          f"Below {max(0, m['mean'] - m['sd'])} is the danger zone.",
          f"- **H2 sections:** about {b['h2_median']:g}.",
          f"- **Byline on** {int(b['author_share'] * 100)}% of pages; **dates on** {int(b['dated_share'] * 100)}%.", "",
          "## Keyword placement on ranking pages", "", "| Where | Exact | Partial | Missing |", "|---|---|---|---|"]
    for k, v in b["keyword_placement"].items():
        L.append(f"| {k} | {int(v.get('exact', 0) * 100)}% | {int(v.get('partial', 0) * 100)}% | {int(v.get('missing', 0) * 100)}% |")
    L += ["", "## Page elements", "", "| Element | Share of pages | Median count |", "|---|---|---|"]
    for k, v in sorted(b["elements"].items(), key=lambda kv: -kv[1]["share"]):
        L.append(f"| {k} | {int(v['share'] * 100)}% | {v['median']:g} |")
    L += ["", "## Schema types", "", "Supporting types (Person, Organization, ImageObject…) are listed but not required by the audit.", ""]
    L += [f"- {k}: {int(v * 100)}% of pages" + (" (supporting)" if k in NON_PAGE_SCHEMA else "") for k, v in b["schema"].items()] or ["- None found (save pages as HTML to read JSON-LD)."]
    L += ["", f"## Important terms ({len(b['terms'])})", "", "| Term | Tier | Target uses | On pages | In headings |", "|---|---|---|---|---|"]
    for t in b["terms"][:60]:
        L.append(f"| {t['term']} | {t['tier']} | {t['min']}–{t['max']} | {t['pages']}/{n} | {t['in_headings']} |")
    if len(b["terms"]) > 60:
        L.append(f"\n…{len(b['terms']) - 60} more in terms.csv.")
    return "\n".join(L) + "\n"


# ---------------------------------------------------------------- audit
def audit(args):
    b = json.load(open(args.benchmark))
    stop = STOP | (set(open(args.stopwords).read().split()) if args.stopwords else set())
    p = parse_page(args.page)
    g = ngrams(p["_words"], stop)
    kw = args.keyword or b["keyword"]
    target = b["word_count"]["target"]
    res, gaps = {}, []

    t_title, t_h1 = kw_in(kw, p["title"], stop), kw_in(kw, " ".join(p["h1"]), stop)
    res["title"] = {"exact": 10, "partial": 6}.get(t_title, 0)
    res["h1"] = {"exact": 10, "partial": 6}.get(t_h1, 0)
    if t_title != "exact":
        gaps.append(f"Title tag: keyword is {t_title} (title: \"{p['title'][:90]}\").")
    if t_h1 != "exact":
        gaps.append(f"H1: keyword is {t_h1} (H1: \"{(p['h1'] or [''])[0][:90]}\"). The page has {len(p['h1'])} H1 tag(s).")

    w = b["word_count"]
    wc = p["word_count"]
    if w["p25"] <= wc <= w["p75"] * 1.15:
        res["words"] = 15
    else:
        res["words"] = round(15 * max(0, 1 - abs(wc - target) / target))
        gaps.append(f"Word count {wc}; ranking pages' range is {w['p25']}–{w['p75']} (target {target}).")

    # Under-use is judged against the target length (the page should grow to it);
    # over-use is judged by density, so a short page can't hide stuffing.
    under, over, ok = [], [], 0
    core = [t for t in b["terms"] if t["tier"] == "core"]
    dens = max(wc / target, 0.8) if wc else 0   # short drafts get some slack; they are meant to grow
    for t in b["terms"]:
        have = g.get(t["term"], 0)
        if have < t["min"]:
            under.append((t, have))
        elif have > max(t["max"] * dens * 1.4, t["max"] * dens + 3):
            over.append((t, have))
        else:
            ok += 1
    core_met = sum(1 for t in core if g.get(t["term"], 0) >= t["min"])
    cov = core_met / len(core) if core else 1
    res["terms"] = round(40 * (0.7 * cov + 0.3 * ok / max(1, len(b["terms"]))))
    m = b["important_mentions"]
    mentions = sum(g.get(t["term"], 0) for t in b["terms"])
    danger = mentions < m["mean"] - m["sd"]
    stuffed = mentions > m["mean"] + 2 * max(m["sd"], 1)

    need_el = [(k, v) for k, v in b["elements"].items() if v["share"] >= .5 and v["median"] > 0]
    miss_el = [(k, v) for k, v in need_el if p["elements"].get(k, 0) == 0]
    res["elements"] = round(10 * (1 - len(miss_el) / len(need_el))) if need_el else 10
    want_schema = [k for k, v in b["schema"].items() if v >= .3 and k not in NON_PAGE_SCHEMA]
    miss_schema = [k for k in want_schema if k not in p["schema"]]
    res["schema"] = round(5 * (1 - len(miss_schema) / len(want_schema))) if want_schema else 5
    eeat = {"byline": p["author"], "date": p["dated"], "first-hand experience": p["first_person"] > 0,
            "outbound sources": p["outbound_links"] >= 2, "specific numbers": p["numbers"] >= 5}
    res["eeat"] = 2 * sum(eeat.values())
    score = sum(res.values())

    L = [f"# Audit: {os.path.basename(args.page)} vs \"{kw}\"", "",
         f"**Score {score}/100** (title {res['title']}/10, H1 {res['h1']}/10, length {res['words']}/15, terms {res['terms']}/40, "
         f"elements {res['elements']}/10, schema {res['schema']}/5, trust {res['eeat']}/10). "
         "Aim for 80+. This is the toolkit's own heuristic, not any vendor's score.", "",
         f"- Words: {wc} (target {target}, range {w['p25']}–{w['p75']})",
         f"- Core terms covered: {core_met}/{len(core)}; all terms in range: {ok}/{len(b['terms'])}",
         f"- Important-term mentions: {mentions} vs ranking pages {m['p25']}–{m['p75']} (danger zone below {max(0, m['mean'] - m['sd'])})"
         + ("  **DANGER ZONE: more than 1 SD below the ranking pages.**" if danger else "")
         + ("  **OVER-OPTIMIZED: more than 2 SD above the ranking pages; cut repetition.**" if stuffed else ""), ""]
    L += ["## Fix first", ""] + [f"{i}. {x}" for i, x in enumerate(gaps, 1)] if gaps else ["## Fix first", "", "Title, H1 and length are fine."]
    if under:
        L += ["", f"## Terms to add ({len(under)})", "", f"Targets assume the page reaches {target} words. Work them into real sentences; never list them.", "",
              "| Term | Tier | Has | Target | In ranking-page headings |", "|---|---|---|---|---|"]
        for t, have in sorted(under, key=lambda x: (x[0]["tier"] != "core", -x[0]["share"]))[:args.show]:
            L.append(f"| {t['term']} | {t['tier']} | {have} | {t['min']}–{t['max']} | {t['in_headings']} |")
    if over:
        L += ["", "## Overused (stuffing risk)", ""] + [f"- {t['term']}: {have} uses in {wc} words; at this length ranking pages top out near {math.ceil(t['max'] * dens)}" for t, have in over]
    if miss_el:
        L += ["", "## Missing page elements", ""] + [f"- {k}: on {int(v['share'] * 100)}% of ranking pages (median {v['median']:g})" for k, v in miss_el]
    if miss_schema:
        L += ["", "## Missing schema", ""] + [f"- {k} (on {int(b['schema'][k] * 100)}% of ranking pages)" for k in miss_schema]
    missing_trust = [k for k, v in eeat.items() if not v]
    if missing_trust:
        L += ["", "## Trust signals missing", ""] + [f"- {k}" for k in missing_trust]
    out = "\n".join(L) + "\n"
    if args.json:
        json.dump(dict(score=score, parts=res, danger=danger, stuffed=stuffed, words=wc, core_met=core_met, core=len(core),
                       under=[t["term"] for t, _ in under], over=[t["term"] for t, _ in over],
                       missing_elements=[k for k, _ in miss_el], missing_schema=miss_schema, missing_trust=missing_trust),
                  open(args.json, "w"), indent=1)
    print(out)


# ---------------------------------------------------------------- overlap
def overlap(args):
    serp, vol = {}, {}
    for row in csv.reader(open(args.file), delimiter="\t"):
        if not row or row[0].startswith("#") or row[0] == "keyword":
            continue
        kw, url = row[0].strip(), row[1].strip()
        rank = int(row[2]) if len(row) > 2 and row[2].strip().isdigit() else 0
        if len(row) > 3 and row[3].strip().isdigit():
            vol[kw] = int(row[3])
        if rank and rank > args.top:
            continue
        u = re.sub(r"^https?://(www\.)?", "", url).split("#")[0].split("?")[0].rstrip("/")
        serp.setdefault(kw, set()).add(u)
    kws = list(serp)
    parent = {k: k for k in kws}

    def find(k):
        while parent[k] != k:
            parent[k] = parent[parent[k]]
            k = parent[k]
        return k
    for i, a in enumerate(kws):
        for b2 in kws[i + 1:]:
            if len(serp[a] & serp[b2]) >= args.shared:
                parent[find(a)] = find(b2)
    groups = {}
    for k in kws:
        groups.setdefault(find(k), []).append(k)
    out = sorted(groups.values(), key=lambda g: (-sum(vol.get(k, 0) for k in g), -len(g)))
    print(f"# {len(kws)} keywords -> {len(out)} pages (keywords sharing {args.shared}+ of the top {args.top} URLs go on one page)\n")
    for i, g in enumerate(out, 1):
        g.sort(key=lambda k: -vol.get(k, 0))
        shared = set.intersection(*(serp[k] for k in g)) if len(g) > 1 else set()
        v = sum(vol.get(k, 0) for k in g)
        print(f"{i}. **{g[0]}**" + (f"  (volume {v})" if v else ""))
        for k in g[1:]:
            print(f"   - {k}" + (f" ({vol[k]})" if k in vol else ""))
        if shared:
            print(f"   ranks in every SERP: {', '.join(sorted(shared)[:3])}")


def import_json(args):
    """Scraper JSON (markdown + metadata, Firecrawl-style) -> .md page with front matter."""
    d = json.load(open(args.json))
    d = d.get("data", d)
    md, m = d.get("markdown", ""), d.get("metadata", {})
    ld = m.get("jsonLd") or m.get("json_ld") or []
    schema = _schema_types([json.dumps(ld)]) if ld else []
    ldtxt = json.dumps(ld)
    fm = {"url": m.get("canonicalUrl") or m.get("sourceURL") or m.get("url", ""),
          "title": m.get("title") or m.get("ogTitle", ""),
          "meta_description": m.get("description") or m.get("ogDescription", ""),
          "schema": ", ".join(schema),
          "author": "yes" if ('"author"' in ldtxt or m.get("author") or m.get("parsely-author")) else "",
          "date": m.get("article:published_time") or ("yes" if '"datePublished"' in ldtxt else "")}
    head = "---\n" + "".join(f"{k}: {str(v).replace(chr(10), ' ')}\n" for k, v in fm.items() if v) + "---\n"
    open(args.out, "w").write(head + md)
    print(f"saved {args.out}: {fm['title'][:70]} | schema: {fm['schema'] or 'none'}")


def fetch(args):
    os.makedirs(args.out, exist_ok=True)
    urls = [u.strip() for u in open(args.urls) if u.strip() and not u.startswith("#")]
    for i, u in enumerate(urls, 1):
        name = os.path.join(args.out, f"{i:02d}-" + re.sub(r"[^a-z0-9]+", "-", re.sub(r"^https?://(www\.)?", "", u.lower()))[:60].strip("-") + ".html")
        try:
            req = urllib.request.Request(u, headers={"User-Agent": "seo-content-toolkit/0.1 (+https://github.com/ryancarruthers-builds/seo-content-toolkit)"})
            html = urllib.request.urlopen(req, timeout=25).read().decode("utf-8", "replace")
            if "<link" in html and 'rel="canonical"' not in html:
                html = html.replace("<head>", f'<head><link rel="canonical" href="{u}">', 1)
            open(name, "w").write(html)
            print(f"ok   {u} -> {name} ({len(html) // 1024} KB)")
        except Exception as e:
            print(f"FAIL {u}: {e}  (the site refuses plain fetches: save it with your scraper tool instead; never spoof a browser)")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    f = sub.add_parser("fetch"); f.add_argument("urls"); f.add_argument("--out", default="pages")
    im = sub.add_parser("import"); im.add_argument("json"); im.add_argument("out")
    pa = sub.add_parser("parse"); pa.add_argument("page")
    b = sub.add_parser("benchmark"); b.add_argument("folder"); b.add_argument("--keyword", required=True)
    b.add_argument("--exclude", nargs="*"); b.add_argument("--out"); b.add_argument("--target-words", type=int)
    b.add_argument("--min-share", type=float, default=.4); b.add_argument("--max-terms", type=int, default=120)
    b.add_argument("--core-terms", type=int, default=50)
    b.add_argument("--page-type", help="the dominant page type you read off page one, e.g. 'how-to guide'")
    b.add_argument("--stopwords")
    a = sub.add_parser("audit"); a.add_argument("benchmark"); a.add_argument("page"); a.add_argument("--keyword")
    a.add_argument("--json"); a.add_argument("--show", type=int, default=40); a.add_argument("--stopwords")
    o = sub.add_parser("overlap"); o.add_argument("file"); o.add_argument("--shared", type=int, default=3); o.add_argument("--top", type=int, default=10)
    args = ap.parse_args()
    if args.cmd == "parse":
        p = parse_page(args.page); p.pop("_words"); print(json.dumps(p, indent=1))
    else:
        {"benchmark": benchmark, "audit": audit, "overlap": overlap, "fetch": fetch, "import": import_json}[args.cmd](args)


if __name__ == "__main__":
    main()
