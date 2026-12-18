#!/usr/bin/env python3
"""
links.py: internal-link helper for the internal-linking skill. Standard library only.

    python3 -I links.py sitemap https://example.com/sitemap.xml [--include /blog/] [--out urls.txt]
        List every URL in a sitemap (follows sitemap indexes).

    python3 -I links.py lint draft.md --domain example.com [--min 3] [--max 12]
                         [--forbid /pricing --forbid /] [--allowlist seo/internal-links.md] [--check-live]
        Mechanical checks on the internal links in a markdown draft.

    python3 -I links.py inbound urls.txt --target https://example.com/new-post
                         --terms "interactive demo,product tour" [--limit 150] [--json out.json]
        Find pages that mention the topic but don't link to the target yet:
        the candidates to add an inbound link from.

Exit code for lint: 0 if no FAIL, 1 if any FAIL. WARN never fails the run.
"""

import argparse
import gzip
import html
import json
import re
import sys
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

UA = "seo-content-toolkit/0.2 (+https://github.com/ryancarruthers-builds/seo-content-toolkit)"
GENERIC_ANCHORS = {"click here", "learn more", "this article", "here", "read more",
                   "this post", "this page", "this", "link", "more"}


# ---------- fetching ----------

def fetch(url, method="GET", timeout=20):
    req = urllib.request.Request(url, method=method, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        data = r.read() if method == "GET" else b""
        if data[:2] == b"\x1f\x8b":
            data = gzip.decompress(data)
        return r.status, r.geturl(), data


# ---------- sitemap ----------

def sitemap_urls(url, seen=None):
    seen = seen if seen is not None else set()
    if url in seen:
        return []
    seen.add(url)
    _, _, data = fetch(url)
    root = ET.fromstring(data)
    tag = root.tag.split("}")[-1]
    locs = [el.text.strip() for el in root.iter() if el.tag.split("}")[-1] == "loc" and el.text]
    if tag == "sitemapindex":
        out = []
        for child in locs:
            out.extend(sitemap_urls(child, seen))
        return out
    return locs


def cmd_sitemap(a):
    try:
        urls = sitemap_urls(a.url)
    except Exception as e:  # noqa: BLE001
        sys.exit(f"Couldn't read {a.url} ({getattr(e, 'code', type(e).__name__)}). "
                 "Check robots.txt for the sitemap's real address.")
    if a.include:
        urls = [u for u in urls if any(p in urllib.parse.urlparse(u).path for p in a.include)]
    urls = sorted(set(urls))
    text = "\n".join(urls) + "\n"
    if a.out:
        open(a.out, "w", encoding="utf-8").write(text)
        print(f"{len(urls)} URLs → {a.out}")
    else:
        sys.stdout.write(text)


# ---------- lint ----------

def body_of(text):
    if text.lstrip().startswith("---"):
        parts = text.split("---", 2)
        if len(parts) >= 3:
            return parts[2]
    return text


def md_links(body):
    return re.findall(r"(?<!!)\[([^\]]+)\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)", body)


def norm_path(url, domain):
    p = urllib.parse.urlparse(url)
    if p.netloc and domain not in p.netloc:
        return None
    path = p.path.rstrip("/") or "/"
    return path


def allowlist_paths(path, domain):
    paths = set()
    for m in re.finditer(r"(https?://[^\s)`>]+|(?<![\w.])/[a-z0-9][\w\-/.]*)", open(path, encoding="utf-8").read()):
        np = norm_path(m.group(1), domain)
        if np:
            paths.add(np)
    return paths


def cmd_lint(a):
    raw = open(a.path, encoding="utf-8").read()
    body = body_of(raw)
    # the trailing "Internal links used:" list repeats the body links; don't count it twice
    split = re.split(r"(?im)^\W*internal links used:?.*$", body, maxsplit=1)
    article = split[0]
    has_block = len(split) > 1
    words = len(re.findall(r"[A-Za-z0-9']+", re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", article)))

    internal = []
    for anchor, url in md_links(article):
        if url.startswith(("#", "mailto:", "tel:")):
            continue
        np = norm_path(url, a.domain) if (url.startswith("/") or a.domain in url) else None
        if np:
            internal.append((anchor.strip(), url, np))

    rows = []

    def add(status, label, detail=""):
        rows.append((status, label, detail))

    n = len(internal)
    add("OK" if a.min <= n <= a.max else "FAIL", f"{a.min}–{a.max} internal links",
        "" if a.min <= n <= a.max else f"found {n}")
    if n:
        add("OK", "Density", f"one internal link per {words // n} words ({words} words)")

    paths = [p for _, _, p in internal]
    dupes = sorted({p for p in paths if paths.count(p) > 1})
    add("OK" if not dupes else "FAIL", "No page linked twice", ", ".join(dupes))

    forbid = {f.rstrip("/") or "/" for f in (a.forbid or [])}
    bad = sorted({p for p in paths if p in forbid})
    add("OK" if not bad else "FAIL", "No forbidden targets", ", ".join(bad))

    generic = [an for an, _, _ in internal if an.lower() in GENERIC_ANCHORS]
    add("OK" if not generic else "WARN", "Descriptive anchors", ", ".join(generic))

    by_anchor = {}
    for an, _, p in internal:
        by_anchor.setdefault(an.lower(), set()).add(p)
    reused = sorted(an for an, ps in by_anchor.items() if len(ps) > 1)
    add("OK" if not reused else "WARN", "No anchor text reused for different links", ", ".join(reused))

    if a.allowlist:
        allowed = allowlist_paths(a.allowlist, a.domain)
        off = sorted({p for p in paths if p not in allowed})
        add("OK" if not off else "WARN", "Targets on the allowlist",
            "not listed (confirm live): " + ", ".join(off) if off else "")

    add("OK" if has_block else "WARN", "'Internal links used:' block at the end",
        "" if has_block else "add it so reviewers see every link at a glance")

    if a.check_live:
        dead, done = [], set()
        for _, url, p in internal:
            if p in done:
                continue
            done.add(p)
            full = url if url.startswith("http") else f"https://{a.domain}{url}"
            try:
                status, final, _ = fetch(full, method="HEAD")
                if status >= 400:
                    dead.append(f"{p} ({status})")
                elif norm_path(final, a.domain) != p:
                    dead.append(f"{p} → redirects to {final}")
            except Exception as e:  # noqa: BLE001
                code = getattr(e, "code", type(e).__name__)
                dead.append(f"{p} ({code})")
            time.sleep(0.3)
        add("OK" if not dead else "FAIL", "Every target resolves without a redirect", "; ".join(dead))

    icon = {"OK": "✓", "WARN": "⚠", "FAIL": "✗"}
    print(f"\nInternal links in {a.path} (domain {a.domain})\n")
    for status, label, detail in rows:
        print(f"  {icon[status]} [{status}] {label}" + (f": {detail}" if detail else ""))
    fails = sum(1 for s, _, _ in rows if s == "FAIL")
    warns = sum(1 for s, _, _ in rows if s == "WARN")
    print(f"\n{fails} FAIL, {warns} WARN. Relevance, placement and anchor mix are judgement calls: see SKILL.md.")
    sys.exit(1 if fails else 0)


# ---------- inbound ----------

def visible_text(html_bytes):
    t = html_bytes.decode("utf-8", errors="replace")
    t = re.sub(r"(?is)<(script|style|noscript|svg|nav|header|footer)[^>]*>.*?</\1>", " ", t)
    t = re.sub(r"(?s)<[^>]+>", " ", t)
    return re.sub(r"\s+", " ", html.unescape(t))


def cmd_inbound(a):
    urls = [u.strip() for u in open(a.urls, encoding="utf-8") if u.strip() and not u.startswith("#")]
    target = urllib.parse.urlparse(a.target)
    tpath = target.path.rstrip("/") or "/"
    terms = [t.strip().lower() for t in a.terms.split(",") if t.strip()]
    out = []
    checked = 0
    for u in urls:
        if checked >= a.limit:
            break
        if (urllib.parse.urlparse(u).path.rstrip("/") or "/") == tpath:
            continue
        checked += 1
        try:
            _, _, data = fetch(u)
        except Exception as e:  # noqa: BLE001
            print(f"  skip {u}: {getattr(e, 'code', type(e).__name__)}", file=sys.stderr)
            continue
        hrefs = re.findall(r'href=["\']([^"\']+)', data.decode("utf-8", errors="replace"))
        links_target = any((urllib.parse.urlparse(urllib.parse.urljoin(u, h)).path.rstrip("/") or "/") == tpath
                           and target.netloc in urllib.parse.urljoin(u, h) for h in hrefs)
        text = visible_text(data).lower()
        hits = {t: text.count(t) for t in terms if t in text}
        if hits and not links_target:
            first = min(text.find(t) for t in hits)
            snippet = text[max(0, first - 90): first + 110].strip()
            out.append({"url": u, "mentions": sum(hits.values()), "terms": hits, "snippet": snippet})
        time.sleep(a.delay)
    out.sort(key=lambda r: -r["mentions"])
    print(f"\nChecked {checked} pages. {len(out)} mention the topic and don't link to {a.target} yet.\n")
    for r in out[:40]:
        print(f"  {r['mentions']:>3}  {r['url']}\n       …{r['snippet']}…")
    if a.json:
        json.dump(out, open(a.json, "w", encoding="utf-8"), indent=2)
        print(f"\nAll {len(out)} → {a.json}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("sitemap")
    s.add_argument("url")
    s.add_argument("--include", action="append", help="keep only URLs whose path contains this (repeatable)")
    s.add_argument("--out")
    s.set_defaults(fn=cmd_sitemap)

    l = sub.add_parser("lint")
    l.add_argument("path")
    l.add_argument("--domain", required=True, help="your site, e.g. example.com")
    l.add_argument("--min", type=int, default=3)
    l.add_argument("--max", type=int, default=12)
    l.add_argument("--forbid", action="append", help="path never to link to (repeatable)")
    l.add_argument("--allowlist", help="markdown file listing linkable URLs or paths")
    l.add_argument("--check-live", action="store_true", help="HEAD every target; fail on 4xx/5xx or redirects")
    l.set_defaults(fn=cmd_lint)

    i = sub.add_parser("inbound")
    i.add_argument("urls", help="file with one URL per line (e.g. from the sitemap command)")
    i.add_argument("--target", required=True)
    i.add_argument("--terms", required=True, help="comma-separated topic phrases")
    i.add_argument("--limit", type=int, default=150)
    i.add_argument("--delay", type=float, default=0.5)
    i.add_argument("--json")
    i.set_defaults(fn=cmd_inbound)

    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
