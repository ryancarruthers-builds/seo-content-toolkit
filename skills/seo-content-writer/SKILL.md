---
name: seo-content-writer
description: Write or rewrite a page to rank for one keyword, using a SERP benchmark as hard rules rather than "optimize for SEO". It builds the outline from the ranking pages (page type, H2s, elements), drafts in the user's voice, puts the keyword in the title and H1, works the important terms in within their target ranges, adds schema and trust signals, then audits the draft with the script and revises until it scores 80+ with no over-use and no danger zone. Can also produce a brief for a human writer instead of a draft. Use when someone says "write a page/article/post for <keyword>", "write an SEO article on X", "rewrite this page to rank for X", "make this draft rank", "SEO brief for X", or hands over an AI draft to fix before publishing. Needs serp-benchmark output (runs it first if missing).
---

# SEO content writer

AI drafts don't fail because a model wrote them. They fail because they come back short and missing the terms ranking pages share. In Kyle Roof's 18 months of tests, out-of-the-box LLM articles averaged about 58 on his scoring, where ranking movement starts around 80, and asking them to "optimize for SEO" made them shorter. This skill writes to measured targets and checks its own work with a script.

**Input:** a keyword. Optionally an existing draft or URL to rewrite, the user's notes, first-hand material, and a voice or style guide.
**Needs:** `seo/<slug>/benchmark.json` from `serp-benchmark`. If it's missing, run that skill first. The script lives at `<skills>/serp-benchmark/scripts/seo_math.py`.
**Rules:** follow `SEO-RULES.md` at the toolkit root.

## Step 1: Load the benchmark and the material

Read `BENCHMARK.md` and `terms.csv`. Then collect what only the user has: their product or angle, real examples, numbers, photos, test results and quotes. **Ask for first-hand experience if none was given.** It's the one trust signal a model can't produce honestly. Never invent a test, a customer, a quote or a statistic. Mark a gap as `[ADD: what you tried / measured]` and leave it for the user to fill.

## Step 2: Outline (show it to the user before drafting, unless they asked you to run straight through)

- **Page type:** the one at the top of `BENCHMARK.md` (recorded by `serp-benchmark`). Don't write a guide when Google ranks list posts.
- **Title tag:** the keyword near the front, under about 60 characters, plus one reason to click.
- **H1:** the exact keyword, or its closest natural phrasing. One H1 only.
- **H2s:** about the benchmark's median count. Draw them from core terms the ranking pages put in headings (the `in_headings` column) and from People Also Ask questions.
- **Elements:** every element at least half the ranking pages have, at about their median count (numbered steps, lists, a table, images with descriptive alt text, an FAQ). For images you don't have, write `![descriptive alt text](image-placeholder.jpg)` plus an `[ADD: photo of …]` note, so the layout is right and the person knows what to shoot.
- **Length:** plan section lengths that add up to the target word count.

## Step 3: Draft

- Write for the reader first. Put the answer or the steps early, and keep sentences short (around an 8th-grade reading level).
- Work in the core terms, and as many supporting terms as fit naturally, toward the low end of their ranges. Each term goes in a sentence that says something. Never list terms or force an awkward phrase. Drop a term rather than mangle a sentence.
- Keep the keyword phrase itself at about the ranking pages' rate. Repeating it more doesn't help, and the audit flags over-use.
- Include the trust signals: author line, date, first-hand experience (or `[ADD]` markers), specific numbers, and two or more outbound sources.
- Save the draft as `seo/<slug>/draft.md` with front matter: `title`, `meta_description`, `schema` (a plain comma list such as `schema: Article, HowTo, FAQPage`), `author`, `date`.
- The audit counts body text only. Front matter, alt text and `[ADD …]` markers don't count toward terms or length.

## Step 4: Audit and revise (the loop)

```bash
python3 -I <skills>/serp-benchmark/scripts/seo_math.py audit seo/<slug>/benchmark.json seo/<slug>/draft.md --json seo/<slug>/audit.json
```

Fix in this order: title and H1, length, core terms under range, over-used terms, missing elements, schema, trust signals. Re-run after each pass. Stop at **80+, no DANGER ZONE or OVER-OPTIMIZED line, and no over-used terms**, or after three passes, and then report what's still short and why. If hitting a term range would make the writing worse, leave it short and say so. The score is a guide, not the goal. The same goes for over-use. A flag on the topic's own key noun (such as "scale" on a descaling page) is often fine. Trim it only where a sentence repeats itself, and never swap in vaguer words just to clear the flag.

## Step 5: Deliver

- the final draft (markdown or HTML, whichever the user's CMS takes);
- the title tag and meta description;
- JSON-LD for the schema types the benchmark showed (Article or BlogPosting, plus HowTo, FAQPage, BreadcrumbList as relevant), filled only with facts that are on the page;
- the last audit summary: score, word count, core terms covered and anything left open, including every `[ADD]` marker the user still needs to fill.

Then offer `internal-linking`, which adds the outbound links and proposes the existing pages that should link to the new one.

## Brief mode

When the user wants a brief for a human writer, stop after step 2 and hand over: the keyword and page type, title and H1, the H2 outline with a target length for each section, required elements, core terms with ranges (top 30), supporting terms, schema, the trust signals to include, and the first-hand material to gather. Tell the writer to run the audit before handing in.

## Using it inside another prompt or agent

To make another writing workflow follow this method, point it at `SEO-RULES.md` and give it `BENCHMARK.md` and `terms.csv` as context. Then run the audit on what it returns. Asking a model to "do SEO on this article" without that context gets you SEO done badly, just faster.
