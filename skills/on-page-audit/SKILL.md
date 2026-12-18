---
name: on-page-audit
description: Audit an existing page, or a whole set of pages, against what ranks for its keyword, and say exactly what to fix. For one page it checks the gaps that come up again and again in AI-era content (keyword missing from title or H1, word count well short, important terms under range or in the danger zone, missing lists/tables/FAQs/images, missing schema, no trust signals) and returns a fix list in priority order. For a site it triages every page into keep / fix / rewrite / merge / noindex, the way sites hit by core updates recover. Use when someone says "audit this page for <keyword>", "why isn't this page ranking", "check our content against the top results", "which of our pages are thin", "we got hit by an update", "audit our AI content", or "find the pages dragging the site down". Not for technical SEO (crawling, speed, indexing errors) or AI-answer visibility.
---

# On-page audit

The point of this skill: most hits on AI-written content come from thin term coverage, not from the AI itself. Kyle Roof found the same pattern on hand-written sites. A model can't eyeball this reliably, so the script measures it.

The script lives at `<skills>/serp-benchmark/scripts/seo_math.py`. The fix standards are in `SEO-RULES.md` at the toolkit root.

## Mode A: one page

1. **Keyword.** Use the keyword the user gives. Otherwise take the page's top query by clicks from Search Console, or the keyword its title clearly targets. Confirm it if it's unclear: auditing against the wrong keyword gives confident, wrong advice.
2. **Benchmark.** Reuse `seo/<slug>/benchmark.json` if it's under about three months old. Otherwise run `serp-benchmark`. If the page itself ranks in the top 10, exclude it from its own benchmark (`--exclude`).
3. **Save the live page** as HTML, so its schema and real title are read, using the same fetch rules as `serp-benchmark` step 3.
4. **Audit:**
   ```bash
   python3 -I <script> audit seo/<slug>/benchmark.json seo/<slug>/live.html --json seo/<slug>/audit.json
   ```
5. **Check the page type before anything else.** If the benchmark's page type differs from this page's type (a product page where Google ranks guides, say), that's the finding. No amount of term work will fix it.
6. **Report the fixes in this order**, with the specific change for each:
   1. keyword in the title tag and H1;
   2. important terms: the core terms under range, and whether total mentions are in the danger zone;
   3. word count against the range;
   4. structure and elements the ranking pages share;
   5. schema;
   6. trust signals (author, date, first-hand experience, sources).

   Give the before and after numbers: score, words, core terms covered. Offer to make the changes with `seo-content-writer`.

## Mode B: a site or a section

For "we got hit", "audit our blog" or "which pages are hurting us":

1. **List the pages** with their main keyword and last 3–6 months of clicks and impressions (Search Console page report plus each page's top query). Cap the first pass at about 30 pages, starting with the most impressions and the biggest drops.
2. **Group pages by keyword.** Pages that share a keyword share a benchmark. Two pages that target the same keyword are a cannibalization finding in their own right.
3. **Benchmark each keyword and audit each page** (as in Mode A). Batch the work. Subagents can save pages in parallel, but every score comes from the script.
4. **Triage each page:**

| Score / state | Has search value (clicks, impressions or a keyword worth winning) | No search value |
|---|---|---|
| 80+ | Keep | Keep |
| 50–79 | Fix: the specific gaps | Fix if cheap, else leave |
| Below 50 or danger zone | Rewrite with `seo-content-writer` | Merge into a stronger page (301) or noindex |
| Duplicate keyword | Merge the weaker page into the stronger one | Merge |

5. **Report:** a table of page, keyword, score, words, core terms covered, danger flag and decision, plus a one-paragraph read on the site. How much of the site sits in the danger zone? Is it AI-produced in bulk? Note that recovery is slow: Kyle's example site took about 8 months, mainly by noindexing weak pages in bulk and fixing the easy gaps on the rest.

**Never noindex, delete or redirect anything yourself.** Those decisions go to the person who owns the site.
