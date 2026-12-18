# Link rules

Copy this file to `seo/link-rules.md` in your project and edit the numbers. Both backlink skills read it at the start of every run, so a policy change is a one-line edit here and never a change to the skills.

The defaults below are starting points for a B2B SaaS site with a domain rating in the 40s–60s. If your own site is much stronger or weaker, move the thresholds with it: a partner well below your own authority adds little, and a partner far above it rarely agrees to an exchange.

## Your site

- **Domain:** example.com
- **What you sell, in one line:** (used to judge topical fit)
- **Target markets:** United States, Canada, United Kingdom, Australia
- **Competitors** (never place links on their pages, and never trade with them): competitor-a.com, competitor-b.com

## Partner domain quality (used by backlink-partner-qualifier)

| Criterion | Pass | Borderline | Fail |
|---|---|---|---|
| Domain rating (Ahrefs DR, 0–100) | 40+ | 30–39 | under 30 |
| Global monthly organic traffic | 10,000+ | 5,000–9,999 | under 5,000 |
| Share of organic traffic from target markets | 50%+ | 30–49% | under 30% |
| Spam score (DataForSEO, 0–100) | under 30 | 30–60: review by hand | not an automatic fail |
| Domain type | SaaS, software or B2B services in or next to your space | agencies, general business media | coupon sites, link farms, casinos, unrelated consumer sites |

A domain passes only if it passes every row. One borderline row makes it borderline, and the person decides.

## Placement rules (used by backlink-placement-finder)

- Links go in blog posts or landing pages, never on the partner's homepage.
- Never in the first two paragraphs of a post.
- The anchor is specific and describes the page it points to. Never "click here", "this tool", "best" or "top".
- Never on a page that targets a keyword one of your own pages targets.
- Listicles ("best X tools") cost more: one listicle placement is worth two in-content links, or a mention of the partner in return.
- Only posts published or updated in the last **8 months**.
- Edits to the partner's text stay minor: add a clause, swap one list item, or add one sentence. The edit should read as if it was always there.

## Trackers

Leave these as they are to use the CSV trackers this toolkit creates, or point them at your own (a Notion database, a Google Sheet, an Airtable base).

- **Target pages:** `seo/backlinks/targets.csv`
- **Exchange log:** `seo/backlinks/log.csv`
