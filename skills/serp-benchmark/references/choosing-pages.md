# Choosing the benchmark pages

The benchmark is only as good as the pages it's built from. Average the wrong pages and every target is wrong.

## 1. Read the intent off page one

Intent isn't what the searcher had in mind. It's what Google has decided to show. Classify each of the top 10 results:

| Page type | What it looks like |
|---|---|
| Guide / how-to | Steps, explanation, one topic in depth |
| List post | "Best X", "N ways to…", one section per item |
| Comparison | "X vs Y", tables, verdicts |
| Category / collection | Grid of products or items with short copy |
| Product / service page | One offer, price, features, CTA |
| Tool / calculator | Interactive, little text |
| Local page | Address, map, service area |
| Forum / UGC | Reddit, Quora, community threads |
| Video | YouTube and other video results |

The type that holds most of page one is the target. If it's split, for example five guides and four category pages, Google hasn't settled on one. Benchmark the type the user can build, and say the SERP is mixed.

When a client says "the tool says I need 20 images on a product page", check the SERP first. Often Google is ranking category pages there, so of course the benchmark has 20 images. The fix is to build the page type Google wants, not to bolt 20 images onto the wrong one.

## 2. Exclude pages that rank for other reasons

Drop a page, and note why, when:
- **it's a different type** from the target, including forums, videos, PDFs and marketplaces;
- **the domain carries it**: a household-name site whose page is thin, off-topic or a stub;
- **it's a fixture**: the same page has held the spot for years and is clearly unmaintained (where you have rank history, check it);
- **it's a near-duplicate** of another page already in the set (syndicated or scraped copies);
- **it can't be read**: paywalled, mostly script-rendered, or blocked by every tool you have.

Don't drop a page just because it's long or short. The range exists to cover that spread.

## 3. How many and how deep

- 4–8 pages. Fewer than 3 is not a benchmark. More than 10 rarely changes the targets.
- Prefer the top 10. Go to positions 11–30 only to fill the set with the right page type. Don't go past page three.
- With more pages you can be stricter. Raise `--min-share` to 0.5 so a term needs half the pages behind it.

## 4. When to look harder at the top result

The script averages the set, but sometimes it's worth asking which page does the best SEO job: the one ranking highest with the least authority behind it. If one page clearly wins on content alone, read it in full. Its structure (H2 order, where the steps go, what the FAQ answers) is often a better outline than the average.
