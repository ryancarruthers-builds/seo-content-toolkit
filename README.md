# SEO Content Toolkit

Claude Code skills for on-page SEO that **put the rules in the prompt** instead of asking a model to "optimize for SEO".

AI makes content cheap, but AI drafts out of the box are short and missing the terms that ranking pages share. Asking for "SEO-optimized" tends to make them shorter. These skills measure what Google ranks for a keyword, turn it into hard targets, write to those targets, and check the result with a script before anything ships.

## The workflow

```
  keyword-page-plan          which keywords share a page, and what type of page Google wants
          │
          ▼
  serp-benchmark             measure the ranking pages: length, term ranges, elements, schema
          │
     ┌────┴─────────────┐
     ▼                  ▼
  seo-content-writer   on-page-audit
  write to the         score an existing page, or triage a whole site into
  targets, audit,      keep / fix / rewrite / merge / noindex
  revise to 80+
     │
     ▼
  internal-linking           links out to your priority pages, and finds the
                             existing pages that should link in

  backlink-partner-qualifier → backlink-placement-finder
  filter link-exchange         pick the target page, find 3 spots on the
  requests to the ones         partner's blog, draft each request as a
  worth a link                 text-fragment link or a minimal edit
```

## The skills

| Skill | What it does | What it replaces |
|---|---|---|
| [keyword-page-plan](skills/keyword-page-plan) | Clusters keywords by shared top-10 results (3+ shared URLs means one page), reads the page type Google rewards for each cluster, checks for existing or cannibalizing pages, and ranks the plan. | Grouping keywords by how similar they sound |
| [serp-benchmark](skills/serp-benchmark) | Picks the right ranking pages (dominant page type; no forums, videos or pages ranking for other reasons) and measures them: target word count, important terms with a range of uses each, keyword placement, H2 count, elements, schema, bylines. | "Write about 1,500 words and include the keyword a few times" |
| [seo-content-writer](skills/seo-content-writer) | Outlines from the benchmark, drafts in the user's voice, marks where first-hand experience is needed instead of inventing it, then loops: audit with the script, revise, until the draft scores 80+ with no over-use. Also writes briefs for human writers. | Publishing the first AI draft |
| [on-page-audit](skills/on-page-audit) | Scores a live page against its benchmark and lists fixes in priority order, or triages a whole site after an update. | Guessing why a page doesn't rank |
| [internal-linking](skills/internal-linking) | Plans links in both directions. Outbound goes from an allowlist of priority pages, with a budget, anchor rules and cluster logic. Inbound comes from a script that reads your sitemap and finds pages that mention the topic but don't link yet. A linter catches duplicates, forbidden targets, generic anchors and dead or redirecting URLs. | Adding links out of a new page and none into it |
| [backlink-partner-qualifier](skills/backlink-partner-qualifier) | Checks domain rating, global traffic, target-market share, spam score and fit against your own rules file, and checks Ahrefs and DataForSEO for links the partner already gives you. Returns Qualified / Borderline / Unqualified with the reason. | Reading every swap request and eyeballing the DR |
| [backlink-placement-finder](skills/backlink-placement-finder) | For a qualified partner: picks your best-fit target page, maps their blog without crawling it, checks candidates against both sides' rules, and drafts up to 3 ready-to-send requests (a `#:~:text=` link, or a before/after edit). | "Could you link to us somewhere?" |

[`SEO-RULES.md`](SEO-RULES.md) holds the same rules as a drop-in block for a `CLAUDE.md`, a custom GPT or any writing prompt.

## How it's built

- **Scripts count, models write.** [`seo_math.py`](skills/serp-benchmark/scripts/seo_math.py) does all the measuring, in Python with the standard library only. A model can't count term frequencies across six pages reliably. It can write good sentences once it knows the targets.
- **The judgement lives in the skill.** Which ranking pages count as the benchmark is the step that makes or breaks the numbers, so [`choosing-pages.md`](skills/serp-benchmark/references/choosing-pages.md) spells it out.
- **Works with any data source.** SERPs can come from DataForSEO, Ahrefs, Semrush, SerpApi, a search tool or a pasted list. Pages can come from the built-in fetcher (honest user agent), any scraper's JSON output (`import`), or saved HTML or markdown.
- **Policy lives in a file you own.** The backlink skills read `seo/link-rules.md` (copied from [a template](skills/backlink-partner-qualifier/references/link-rules-template.md)) on every run, so a threshold change never means editing a skill. Trackers are plain CSV unless you point them at Notion, a sheet or Airtable.
- **Never fakes experience.** First-hand experience is the one trust signal a model can't produce honestly, so the writer leaves `[ADD: …]` markers for the person to fill.

## Example

[`examples/descale-coffee-maker`](examples/descale-coffee-maker) is a real benchmark for "how to descale a coffee maker", built from four ranking articles (Reddit, YouTube and Quora results excluded as other page types). The saved pages aren't committed, only the numbers derived from them. It holds two drafts and their audits:

| Draft | Score | Words | Core terms | Important-term mentions |
|---|---|---|---|---|
| [`draft-ai.md`](examples/descale-coffee-maker/draft-ai.md): a typical "write an article about this" draft | 12 | 252 | 11/50 | 59 (danger zone; ranking pages 361–399) |
| [`draft-optimized.md`](examples/descale-coffee-maker/draft-optimized.md): `seo-content-writer` run cold by a test agent | 95 | 1,505 | 48/50 | 384 |

The optimized draft still carries `[ADD: …]` markers where first-hand experience belongs. Run an audit yourself without fetching anything:

```bash
cd examples/descale-coffee-maker
python3 -I ../../skills/serp-benchmark/scripts/seo_math.py audit benchmark.json draft-ai.md
```

## Try it

```
/plugin marketplace add ryancarruthers-builds/seo-content-toolkit
/plugin install seo-content-toolkit@seo-content-toolkit
```

Or copy the `skills/` folders into `~/.claude/skills/`. Keep `serp-benchmark` alongside the others, because they use its script. The two backlink skills also share a folder of references, so copy them together.

## Credit and caveats

The method comes from Kyle Roof's talk on testing SEO (single-variable ranking tests, the "rhinoplasty plano" experiment, and his study of about 11,000 first-run pages in which most AI-era content missed the same handful of basics). Watch it [here](https://www.youtube.com/watch?v=SGdsTAyCtEw). The code and its scoring are my own implementation of the publicly described idea. They aren't his tool's algorithm, and the 0–100 score isn't comparable to any vendor's score.

Term coverage correlates with ranking. It isn't the whole picture: links, site authority, freshness and real usefulness still decide close contests. Use the numbers as a floor to clear, not a recipe to stuff, and test on your own sites.

MIT licensed.
