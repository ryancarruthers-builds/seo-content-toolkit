---
name: backlink-placement-finder
description: For a partner domain that has already been qualified, pick which of your pages to link to, find the 3 best spots on the partner's blog, check each spot against your placement rules and the partner's own rules, and draft each request as either a text-fragment link (the anchor already appears on the page) or a minimal before/after edit. Discovery maps the blog and reads only a shortlist, never a full crawl. Use when someone says "find placements on X", "where could our link go on their site", "draft the link swap request", "what anchor should we ask for", or hands over a qualified partner and their guidelines. Runs after backlink-partner-qualifier. Not for qualifying domains, cold outreach, or internal links.
---

# Backlink placement finder

A link-exchange reply that names an exact page, an exact sentence and the exact edit gets accepted far more often than "could you link to us somewhere?". This skill produces that reply's content.

**Rules:** `seo/link-rules.md` (placement section). If it's missing, run `backlink-partner-qualifier` first, which creates it.
**Trackers:** target pages and exchange log, at the paths named in the rules file (CSV by default).

**Only run this on a qualified domain.** If the domain hasn't been through `backlink-partner-qualifier`, run that first.

## What the person provides

1. The partner domain (qualified).
2. **The partner's own placement rules**, pasted from their email. These differ for every partner. Never assume them and never reuse another partner's.
3. Scope. The default is the partner's blog, because editorial exchanges almost always land in blog posts. Scan wider only when the person asks.

Ask for anything missing before scanning.

## Step 0: Don't duplicate

Check the exchange log for this partner, and check for existing links from the partner to your site (method in `backlink-partner-qualifier/references/measuring.md`). Never propose a page that already links to you. A nofollow or footer link already on a page is an upgrade ask; say so.

## Step 1: Pick the target page

Read the target-pages tracker (`url, preferred_anchor, status, goal, links_live, notes`). If it doesn't exist yet, create it with the person: 5–10 pages they want links to, usually money pages and the posts closest to page one. Propose the **Active** target page whose topic best fits the partner's site, picking on topical fit before link gap. Give the pick and a one-line reason, then wait for a yes or a swap before scanning.

## Step 2: Map, shortlist, then read

1. **Map the blog for URLs only.** Use any site-map tool with a topic search (Firecrawl map, for example), or fetch `sitemap.xml` and filter blog slugs, or run a `site:partner.com/blog <topic>` search. None of these read page bodies, so they're cheap.
2. **Shortlist 5–10 URLs** by how close the slug and title are to the target page's topic.
3. **Read only the shortlist** for content and publish dates. Drop anything older than the freshness window in the rules.

Never crawl the whole site. A scoped crawl with a page cap is a last resort, for a small site with no sitemap.

## Step 3: Check both rule sets

Each candidate must pass **your placement rules** and **the partner's rules**, applied as written. If a candidate only works by bending a rule, drop it. Don't stretch to reach three. Fewer good candidates is a fine answer.

## Step 4: Write the request

Check whether the anchor, or a close variant, already appears on the page.

**Type A: the anchor is already there.** No edit needed. Point at the sentence with a text fragment:

```
From:      https://partner.com/blog/post
To:        https://yoursite.com/target-page
Anchor:    <anchor text>
Placement: https://partner.com/blog/post#:~:text=<url-encoded nearby phrase>
```

The fragment can be the nearest distinctive phrase, such as a heading, when the anchor itself is awkward to encode.

**Type B: the anchor needs a small edit.** Write the smallest edit that works: add a clause, swap one list item, add one sentence that strengthens the point, or as a last resort rewrite one sentence while keeping its meaning. Match the post's tone, so the edit reads as if it was always there.

```
From:   https://partner.com/blog/post
To:     https://yoursite.com/target-page
Anchor: <anchor text>
Before: <exact original sentence>
After:  <edited sentence with [anchor text](https://yoursite.com/target-page) in place>
```

Vary anchors across partners. The same exact-match anchor from every site reads as manipulation. Mix exact, partial, branded and descriptive versions of the target page's preferred anchor.

## Step 5: Output

Up to 3 ranked candidates, each in its format, with one line on why it passes both rule sets.

Most exchanges are inbound (the partner emailed first), so the message is a reply in their thread, and it's a trade. When asked to draft the reply, it states both sides: the placement you want on their page, and the link you'll give them in return.

**Wait.** Don't draft the reply and don't write to the log until the person picks a candidate and confirms it's going out. Then add one row to the log: `date, partner_domain, target_url, anchor, placement_url, status (Sent), reciprocal_url, notes`. Update the status to Live once the link is checked and found on the page.
