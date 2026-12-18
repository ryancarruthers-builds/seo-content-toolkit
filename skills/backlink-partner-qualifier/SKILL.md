---
name: backlink-partner-qualifier
description: Qualify a domain, or a batch of domains from inbound link-exchange requests, before anyone spends time finding placements on it. Checks domain rating, global organic traffic, where that traffic comes from, spam score and topical fit against the rules in seo/link-rules.md, checks whether the partner already links to you (both Ahrefs and DataForSEO, deduplicated), and returns Qualified / Borderline / Unqualified per domain with the reason. Use when someone says "qualify these partner sites", "is this site worth a backlink swap", "check the DR and traffic of X", "filter these link exchange requests", or pastes a list of domains from outreach emails. Runs before backlink-placement-finder. Not for finding where a link goes (use backlink-placement-finder) or for internal links (use internal-linking).
---

# Backlink partner qualifier

Most link-exchange requests come from sites that aren't worth a link. This skill filters them in minutes, so placement work only happens on domains that clear the bar. It's the first step of the exchange workflow:

```
inbound request → qualify (this skill) → find placements (backlink-placement-finder) → reply → log → check it's live
```

**Input:** one domain or a list.
**Rules:** `seo/link-rules.md` in the project. If it doesn't exist, copy `references/link-rules-template.md` there, show the person the thresholds, and ask them to confirm or change them before qualifying anything. Read the file on every run: never qualify from remembered thresholds.
**Method:** `references/measuring.md` explains how to get each number and which ones to distrust.

## Use what's connected, never block

Say what's available in one line before starting, for example `Link data: Ahrefs ✓ DataForSEO ✓ · Pages: Firecrawl ✓ · Tracker: seo/backlinks/log.csv`.

- **Domain rating and traffic:** Ahrefs if connected. Otherwise DataForSEO as a labelled stand-in (see the method). Neither: ask the person to paste DR and global organic traffic.
- **Reading the homepage:** any scraper or web fetch that's available, else a browser. Otherwise ask for a one-line description of the site.
- **Existing links:** both indexes when both are connected.

## Step 0: Resolve, then check what already exists

1. **Resolve the domain.** Follow redirects and measure the host it lands on. Note in the output when it differs from what was given.
2. **Check the exchange log** (path in the rules file). If the domain is already Live, Sent or Pending, say so and skip it. If it was Rejected or Removed before, flag it at the top of the row.
3. **Check for existing links** to your site from the partner, as the method describes. A dofollow link in the content may make the exchange unnecessary. A nofollow or footer link is an upgrade ask, not a cold ask. Report either one even when the domain qualifies, because it changes what the reply says.

## Step 1: Pull the numbers

For each resolved domain: domain rating, global organic traffic, and traffic by country. Keep global and per-country traffic apart. Global traffic answers the traffic rule. The country split answers the target-market rule.

## Step 2: Check fit

Read the homepage or about page, write one line on what the company does, and apply the rules file's domain-type row. Say "ambiguous" when it is.

## Step 3: Verdict

- **Qualified:** passes every row of the rules.
- **Borderline:** near a threshold, fit is ambiguous, DR came from a stand-in rather than Ahrefs, or most traffic is outside the target markets. Flag it with the reason and let the person decide.
- **Unqualified:** fails at least one row. Name the row.

Report the spam score on every row as a signal, labelled "DataForSEO". It fails a domain only if the rules file says so.

## Output

| Domain | DR (source) | Global organic traffic | Target-market share | Fit | Spam (DataForSEO) | Already links to you? | Verdict |
|---|---|---|---|---|---|---|---|

Sort Qualified first in a batch. Add a one-line note under every Borderline or Unqualified row.

## Handoff

For each Qualified domain, offer to run `backlink-placement-finder`. It needs two more things before it can start, so ask for them: the partner's own placement rules (from their email), and confirmation that the scan stays on their blog. Don't write to the exchange log here. A row is added only when a placement request is actually sent.
