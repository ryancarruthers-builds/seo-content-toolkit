---
name: internal-linking
description: Plan the internal links for one page in both directions. Outbound means the links the page sends to your other pages. Inbound means the existing pages that should link to it, which is the internal lever that actually helps the page itself rank. Builds a page inventory from the sitemap, picks targets from an allowlist of priority pages, sets anchor text and placement, finds pages that already mention the topic but don't link yet, and lints the draft with a script (link count, duplicates, forbidden targets, generic anchors, dead or redirecting URLs). Use when someone says "add internal links", "which pages should this link to", "which pages should link to this", "help this page rank", "build a topic cluster", or as the linking step after seo-content-writer. Not for links from other sites (use the backlink skills).
---

# Internal linking

A page you want to rank needs links **into** it from pages that already have authority. Most linking passes only add links **out** of the new page, which helps the pages it points to and does little for the page itself. This skill does both, every time.

| Direction | What it is | Who it helps |
|---|---|---|
| **Outbound** | links this page sends to your other pages | the pages it links to (money pages, pillar pages) and the reader |
| **Inbound** | links your existing pages send to this page | **this page**: the strongest internal signal for its ranking |

**Script:** `scripts/links.py` (Python 3, standard library only). Run it with `python3 -I`.
**Project files** (create them with the person on first run):
- `seo/internal-links.md`: the allowlist. **Priority** pages (money pages: product, features, use cases, comparisons; about 60% of links) and **secondary** pages (pillar posts, then other posts), plus a **never link** list (usually the homepage, pricing and legal pages). Date it, and re-check it when the site structure changes.
- `seo/urls.txt`: every live URL, from `python3 -I scripts/links.py sitemap https://yoursite.com/sitemap.xml --out seo/urls.txt`.

## Step 1: Know what exists

Refresh `seo/urls.txt` from the sitemap if it's older than a month. Never link to a URL that isn't on the allowlist or in the sitemap. A guessed URL is a dead link waiting to happen.

## Step 2: Outbound links (from this page)

- **Budget:** about one internal link per 150–250 words of body copy, so 3–5 for a short post and 8–12 for a long guide. Relevance beats count: nine relevant links beat twelve padded ones.
- **Mix:** about 60% priority pages, 40% secondary. Among secondary pages, use pillar posts before other posts.
- **Placement:** links early in the body, next to the sentence they support, pass more than links in an FAQ or footer. Put the most important ones there. One or two links per paragraph at most.
- **Never** link the same page twice, link to the page itself, or link to anything on the never-link list.
- **Clusters:** a spoke post links up to its pillar and across to one or two sibling spokes. Keep a cluster inside one category or topic. Tight clusters are how search engines, and increasingly AI answers, decide a site is an authority on a topic.

## Step 3: Inbound links (to this page)

Do this for every new page, and for any existing page that's stuck just off page one.

1. **Find candidates.** Run
   ```bash
   python3 -I scripts/links.py inbound seo/urls.txt --target <page URL> --terms "<main keyword>,<2–4 close variants>" --json seo/<slug>/inbound.json
   ```
   It lists pages that mention the topic and don't link to the page yet, most mentions first. Narrow `urls.txt` with `--include /blog/` on the sitemap command for big sites. Prefer pillar pages and pages that already rank or get cited for nearby terms, because they have the most to pass on. Search Console's top pages help here.
2. **Propose 3–5**, each with the source page, the exact sentence the link goes in, and the anchor.
3. **Vary the anchors** across the set: exact match, partial match, descriptive, branded. Every inbound link using the same exact-match phrase looks manipulative.
4. **Edits to live pages are changes.** Propose them, and apply them only when the person says so: as CMS drafts if there's a CMS connection, or as a before/after list for whoever edits the site.

## Anchor text

Each anchor describes the page it points to, ideally close to that page's own target keyword, so both a reader and a crawler know what's on the other side. Never "click here", "learn more" or "this article". Don't reuse one anchor for two different pages.

## Step 4: Check and hand off

Run the linter on the draft:

```bash
python3 -I scripts/links.py lint draft.md --domain yoursite.com --min 3 --max 12 \
  --forbid / --forbid /pricing --allowlist seo/internal-links.md --check-live
```

It fails on: the wrong link count, a page linked twice, a forbidden target, or (with `--check-live`) a target that returns an error or redirects. It warns on generic anchors, one anchor reused for different pages, targets missing from the allowlist, and a missing summary block. Fix every FAIL. A WARN needs a reason to keep it.

Finish with two blocks:

```
Internal links used:
- <anchor> → <URL> (section)

Inbound links proposed (apply on confirmation):
- from <source URL> → anchor "<anchor>" in: "<sentence it goes in>"
```

The script checks the mechanics only. Whether a link is relevant, well placed and worth a reader's click is still a judgement call.
