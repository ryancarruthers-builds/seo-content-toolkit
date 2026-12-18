# How to measure each criterion

`seo/link-rules.md` says what passes. This file says how to get each number, and which numbers to distrust. It stays the same when the rules change.

## Domain rating

- **Ahrefs** Domain Rating (0–100) is the scale most link policies are written against. Use subdomain mode so `www.` and other subdomains count.
- **DataForSEO** domain rank is a different scale. Use it as a rough stand-in only, label it "DataForSEO, not DR", and mark any domain near a threshold as borderline so the person checks DR by hand.
- Nothing connected: ask the person to paste the DR from the Ahrefs free checker.

## Organic traffic (global)

- **Ahrefs** site metrics with subdomain mode and no country filter gives global organic traffic directly. This is the number the traffic rule is about.
- **DataForSEO** traffic estimates are per country and tend to read high against Ahrefs global, sometimes by three or four times. Never treat one country's figure as global. Sum the main markets, or check Ahrefs, before failing a domain on traffic.

## Traffic by country

- Ahrefs "top countries" (metrics by country), or DataForSEO per-location estimates run for each market.
- Compare the target-market share with the rule. A site that clears every other bar but gets most of its search traffic outside your markets is borderline, not a pass: its readers aren't your buyers.

## Spam score

- DataForSEO's bulk spam score (0–100) is DataForSEO's own metric. Always label it "DataForSEO". It isn't a Moz spam score and shouldn't be described as one.
- Treat a high score as a reason to look closely at the site's outbound links and content, not as a verdict on its own.

## Domain type

Read the homepage and the about page (any scraper, a web fetch, or a browser). Write one line on what the company does and classify it. If it's genuinely unclear, say "ambiguous" rather than forcing a pass or fail.

## Existing links from the partner

Before anyone asks for a link, check whether the partner already links to the site.

- Query **both** link indexes when both are connected. Each catches links the other misses.
  - Ahrefs all backlinks: target = your domain, subdomain mode, live links only, filtered to the partner's root domain. Select the source URL, target URL, anchor, dofollow flag, in-content flag and lost flag.
  - DataForSEO backlinks: target = your domain, filtered to the partner domain.
- Combine the results and remove mirrors. One article syndicated across `blog.`, `docs.` and `www.` is one placement.
- Report each link as: page · anchor · dofollow or nofollow · in the content or in the footer/sidebar · live.
- This is a link-graph lookup from source to target, so it finds image links and bare-URL links too, not just anchor text.
- **Unlinked mentions** (the partner names you without a link) won't appear. A `site:partner.com "your brand"` search finds them, and "add a link to the mention you already have" is the easiest ask there is.

## Redirects

Always resolve the domain first and measure the host it lands on. A domain that redirects elsewhere returns almost no data of its own, and a real, strong site would be rejected by mistake.
