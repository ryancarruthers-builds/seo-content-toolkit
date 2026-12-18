---
name: serp-benchmark
description: Measure the pages that rank on Google for one keyword and turn them into hard on-page targets: page type, word count range, important terms with a target range of uses for each, keyword placement, H2 count, page elements (lists, tables, images, FAQs) and schema types. A script does the counting; the skill picks which ranking pages count as the benchmark. The output (BENCHMARK.md, terms.csv, benchmark.json) feeds seo-content-writer and on-page-audit. Use when someone says "benchmark the SERP for <keyword>", "what do the top pages for X have", "how long should a page for X be", "what terms do I need for X", "reverse engineer page one for X", "build an SEO brief for X", or before writing or fixing any page meant to rank. Not for AI-answer visibility (use prompt-research) or choosing which keywords get pages (use keyword-page-plan).
---

# SERP benchmark

Search engines still count. The pages Google ranks for a keyword share a length, a set of terms used at certain rates, a structure and a page type. This skill measures them so a writer, human or AI, has numbers to hit instead of "optimize for SEO".

**Input:** one keyword, plus the country and language if they aren't obvious.
**Output:** a folder `seo/<keyword-slug>/` holding `pages/`, `BENCHMARK.md`, `terms.csv` and `benchmark.json`.
**Script:** `scripts/seo_math.py` (Python 3, standard library only). Run it with `python3 -I`.

## Step 1: Get the top results

Get the top 10–30 organic URLs for the keyword in the right country, from whatever is connected: a SERP API (DataForSEO, Ahrefs SERP overview, Semrush, SerpApi), a search tool, or a list the user pastes. Write down which SERP features show (AI Overview, featured snippet, People Also Ask, video, local pack); they hint at the page type and the elements to include.

## Step 2: Choose the benchmark pages (this is the judgement step)

Read `references/choosing-pages.md`. In short:

- **Find the dominant page type** on page one (guide, list post, category, product, tool, local service page). That is the intent. If it isn't the kind of page the user planned to build, say so before going further. It's the most valuable finding this skill can produce.
- **Keep 4–8 pages of that type** from the top 30, preferring the top 10. Don't go past page three.
- **Leave out** forums (Reddit, Quora), videos, PDFs, pages of a different type, and pages that rank for reasons other than their content: a famous domain with a thin or off-topic page, or a page that has held its spot for years without being touched. Note each exclusion and why.
- If fewer than 3 pages survive, stop and tell the user the SERP is too mixed or too thin to benchmark.

## Step 3: Save the pages

Save each page into `pages/` as `NN-domain.html` or `NN-domain.md`. HTML is better because it keeps the JSON-LD schema.

1. Try `python3 -I scripts/seo_math.py fetch urls.txt --out pages`. It uses a plain, honest user agent.
2. For pages it can't fetch, use the scraper tool you have (Firecrawl, a browser tool or a web fetch). Ask for raw HTML if the tool can return it. Otherwise ask for markdown of the main content and either:
   - save the tool's JSON result and convert it with `python3 -I scripts/seo_math.py import result.json pages/NN-domain.md`, which keeps the title, description and schema types, or
   - write the markdown with front matter yourself (`url`, `title`, `meta_description`, `schema`, `author`, `date`).
3. **Never get around a block** by spoofing a browser, rotating IPs or similar. If a site refuses every tool you have, drop it and say so.

Spot-check one page with `seo_math.py parse <file>`. The word count and H1 should look like the real article, not a menu or a cookie banner.

## Step 4: Run the benchmark

```bash
python3 -I <skill>/scripts/seo_math.py benchmark seo/<slug>/pages --keyword "<keyword>" --page-type "<type from step 2>" --out seo/<slug>
```

Options: `--exclude FILE…` drops pages without deleting them. `--min-share 0.4` is the share of pages a term must appear on (raise it to 0.5 with 8 or more pages). `--core-terms 50` and `--max-terms 120` set the list sizes. `--stopwords FILE` handles non-English pages.

The script drops any term that mostly comes from a single page (a site's name, its menu). Read the term list anyway before trusting it. If a site's brand name, its menu text or a single page's quirks show up among the terms, that page's text is polluted. Re-save it with main content only, or exclude it, and rerun.

## Step 5: Report

Tell the user, in about ten lines:
- the page type Google wants, and the pages excluded and why;
- target word count and range, and the H2 count;
- where ranking pages put the keyword (title, H1, first 100 words, URL);
- the elements and schema most ranking pages have;
- the top 15 core terms, plus any term that looks surprising, since surprises often reveal a subtopic the plan missed;
- the danger-zone line for total important-term mentions.

Then offer the next step: write the page (`seo-content-writer`) or audit an existing one (`on-page-audit`).

## How the numbers work (say this when asked)

- Terms are one- to three-word phrases that don't start or end with a filler word. A term counts as important when it appears on at least 40% of the benchmark pages.
- For each term, every page's count becomes a rate per 1,000 words. The target range is the 25th–75th percentile of those rates, scaled to the target word count, which is the benchmark pages' median.
- The danger zone is total important-term mentions more than one standard deviation below the benchmark mean. Kyle Roof reports that sites hit in recent updates, AI-written or not, sat in this zone.
- This is the toolkit's own implementation of a public idea, not any vendor's algorithm. Term ranges correlate with ranking; they don't guarantee it. Links, site authority and freshness still matter.
