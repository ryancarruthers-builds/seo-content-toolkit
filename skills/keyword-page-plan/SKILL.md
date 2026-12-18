---
name: keyword-page-plan
description: Turn a keyword list (from research, Search Console, a competitor gap or AI prompts' fan-out searches) into a page plan by letting Google decide what goes together. Clusters keywords by shared top-10 results (keywords sharing 3+ ranking URLs go on one page), reads the page type Google rewards for each cluster, checks whether the site already has a page for it, and ranks the plan by demand and fit. Each planned page hands off to serp-benchmark and seo-content-writer. Use when someone says "what content should we create for <topic>", "turn these keywords into pages", "cluster these keywords", "do these keywords need separate pages", "content plan from this keyword list", "map keywords to pages", or "are these pages cannibalizing each other". Not for measuring a single page (use serp-benchmark) or AI-answer prompts (use prompt-research, then bring its searches here).
---

# Keyword-to-page plan

Don't guess which keywords share a page. Google has already decided. If two keywords return largely the same top 10, one page can rank for both. If they don't, two pages are needed. The SERP also shows what type of page each cluster needs.

The script lives at `<skills>/serp-benchmark/scripts/seo_math.py` (the `overlap` subcommand).

## Step 1: Gather the keywords

Take the list the user gives, or build one: seed terms through a keyword tool (Ahrefs, Semrush, DataForSEO, Google Keyword Planner), the site's Search Console queries, a competitor's ranking keywords, or the searches an AI engine runs behind a prompt (fan-out queries). Keep the volume and the country. Cut obvious off-topic and branded-competitor terms, but don't merge anything by hand yet.

## Step 2: Pull the SERPs

Get the top 10 organic URLs for each keyword. Write `serps.tsv` with columns `keyword<TAB>url<TAB>rank<TAB>volume`, one row per result (a header row is optional). For a long list, start with the 50–100 highest-volume keywords: the cost of pulling SERPs is the cost of this skill.

## Step 3: Cluster

```bash
python3 -I <script> overlap serps.tsv --shared 3 --top 10
```

Each group is one page, headed by its highest-volume keyword. Lower `--shared` to 2 for broad topics where SERPs are noisy. Raise it to 4 to split more. Sanity-check a few groups by eye. When a merge looks wrong, compare the two SERPs directly rather than overriding the script on instinct.

## Step 4: Read each cluster's SERP

For each cluster's head keyword, classify the top 10 by page type (see `serp-benchmark/references/choosing-pages.md`). Note:
- **page type to build**, or "mixed";
- **who ranks**: big brands throughout, or smaller sites ranking on content, which marks a winnable SERP;
- **SERP features**: AI Overview, featured snippet, video, People Also Ask;
- **existing page**: does the site already have one (from Search Console, a `site:` search or the sitemap)? Is it ranking, and is it the right type? If two of the site's pages rank for the same cluster, that's cannibalization: merge them.

## Step 5: The plan

Write `PAGE-PLAN.md` with one row per page: head keyword, other keywords covered, total volume, page type, the existing URL or "new", the action (create, rewrite, merge or leave), and a priority. Rank by total volume × fit with what the business sells × how winnable the SERP looks, and say how you weighed them. Clicks matter more than raw volume. A cluster with an AI Overview and a big featured snippet will give fewer clicks than its volume suggests.

Finish by offering to benchmark and write the top pages (`serp-benchmark` → `seo-content-writer`) or audit the existing ones (`on-page-audit`).
