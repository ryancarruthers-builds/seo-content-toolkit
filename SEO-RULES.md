# SEO rules for AI-written pages

Paste this into a `CLAUDE.md`, a project's custom instructions, or the top of any content prompt. "Optimize this for SEO" gives a model nothing to aim at, and drafts written from that prompt come back short and missing the terms ranking pages share. These rules spell out what "optimized" means, and every one of them can be checked.

## Before writing

1. **One page, one keyword.** Name the primary keyword before drafting. If two keywords share three or more of the same top-10 results, they belong on one page. If they don't, they need separate pages.
2. **Google has already shown you the intent.** The pages ranking on page one show what kind of page Google wants for this keyword: a guide, a list, a category page, a product page, a tool. Build that kind of page, even if you'd rather build another.
3. **Measure the pages that rank, not the whole SERP.** Take 4–8 results of the dominant page type from the top 30. Leave out forums, videos and pages that rank for other reasons, such as a famous domain with a thin page or a page that hasn't moved in years.
4. **Get the numbers before writing.** Target word count, important terms with a target range for each, H2 count, page elements (lists, tables, images, FAQs) and schema types all come from those pages. No numbers means no brief.

## While writing

5. **Keyword in the title tag, near the front.** This is still the strongest on-page placement.
6. **Keyword in the H1.** Use the exact phrase or the closest natural phrasing. One H1 per page.
7. **Match the length of the ranking pages.** Write to their median word count. Running well short leaves too little room for the terms the topic needs.
8. **Cover the important terms within their ranges.** Use each term the ranking pages share at least as often as their low end, and not far above their high end. Put them in real sentences that say something. A term listed for its own sake does more harm than leaving it out.
9. **Put the core terms in headings** when the ranking pages do.
10. **Include the elements the ranking pages have.** If most of them have numbered steps, a comparison table or an FAQ, so does this page. These aren't ranking factors in themselves, but they're the shape Google expects, and AI Overviews and LLM answers pick them up.
11. **Write so it's easy to read.** Aim for short sentences and plain words, around an 8th-grade reading level.

## Trust signals (they keep a page ranking; they don't push it up)

12. **Name a real author and give a published or updated date.**
13. **Show first-hand experience:** what was tested, measured, tried or seen. Never invent it. If you don't have it, ask the person for it.
14. **Use specific numbers and cite two or more sources for them.**

## Links

15. **Link out to your own pages where it helps the reader:** about one internal link per 150–250 words, to pages that exist, with anchors that describe the page they point to. Never "click here".
16. **Link in from your existing pages.** A new page needs links from related pages that already have authority. This is the internal signal that helps the page itself rank, and most linking passes skip it.

## Before publishing

17. **Add schema that matches the page** (Article or BlogPosting, plus HowTo, FAQPage, Product or BreadcrumbList when the ranking pages use them). It helps with indexing and rich results. On its own it doesn't lift rankings.
18. **Audit against the benchmark and fix the gaps.** Ship at a score of 80 or more, with no term over-used and total term mentions out of the danger zone (more than one standard deviation below the ranking pages).
19. **Thin pages can drag a whole site down.** A page far below the benchmark is a liability, not a placeholder. Fix it, merge it or noindex it.
