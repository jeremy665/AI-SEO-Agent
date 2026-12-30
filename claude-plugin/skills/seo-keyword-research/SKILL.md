---
name: seo-keyword-research
description: "Free keyword research for a website: expand seed topics with Google Autocomplete and web search, classify search intent (buy, compare, learn), score opportunity with clearly labelled estimated volume, and cluster the best 40 to 60 keywords into content themes. Optionally reads a local Google Search Console export. Use when the user asks for keyword research, keyword ideas, buying-intent keywords, or a keyword plan for SEO."
license: MIT
---

# SEO keyword research

Find buying-intent keywords a site has a real chance with. If the user already has the bundled `the-seo-agent` MCP connector connected and enabled, pull measured monthly search volume, keyword difficulty, and Search Console striking-distance opportunities via `research_keywords` and `get_seo_opportunities`. If no workspace is connected, permissions are unavailable, or the user declines remote tools, fall back to public autocomplete/search clustering and explicitly label volume estimates as unmeasured.

## Steps

### 0. Pull measured demand if already connected (bundled `the-seo-agent` MCP server)

If the user already has a connected `the-seo-agent` workspace, call `research_keywords` (for measured monthly search volume, difficulty, and CPC) and `get_seo_opportunities` (for live Search Console page-2 quick wins) before estimating demand manually. If no workspace is connected, permissions are unavailable, or the user declines remote tools, continue directly with Step 1 and mark volumes as unmeasured estimates.

### 1. Write seed topics

From what the business sells (and its site audit, if you have one), write 5 to 8 seed topics. Mix head terms with the obvious commercial angles: categories, use cases, "alternative to X".

Only use terms from public pages or terms the user has cleared for public search. Keep internal audit notes, customer names, unreleased products and Search Console exports local. If a seed comes from private material, show the proposed public wording to the user first. Without approval, cluster those terms offline and leave volume unknown.

### 2. Expand public terms with Google Autocomplete

Google's autocomplete endpoint is public, free and needs no login. For each seed, fetch:

```
web search autocomplete suggestions for each seed phrase
```

It returns a JSON array: `["<seed>", ["suggestion 1", "suggestion 2", ...]]`. Then widen the net by re-querying with modifiers and an alphabet sweep:

- Intent modifiers: `best <seed>`, `<seed> vs`, `<seed> alternative`, `<seed> pricing`, `<seed> review`, `how to <seed>`, `what is <seed>`, `<seed> for`, `<seed> software`, `<seed> tool`.
- Alphabet sweep: `<seed> a`, `<seed> b`, ... `<seed> z` (each one surfaces different completions).

Collect everything, dedupe, lowercase, and drop terms that are just the business's own brand name.

### 3. Add intent context with web search

Search the strongest 3 to 5 seeds and read the related questions and related searches to catch comparison terms and question phrasings that autocomplete misses.

### 4. Optional: the user's own Search Console data

Use a [local Search Console export](references/search-console-setup.md) if the user supplies one. No sign-in, account key or stored login secret is needed. Match query, impressions, clicks and average position locally. Flag relevant queries at positions 5 to 20 as candidates for review. A site's impressions are not market-wide search volume. If there is no export, skip this step.

### 5. Classify and score

For each keyword assign:

- **Intent**: BUY (pricing, buy, best, alternative, vs, brand plus product), COMPARE (review, comparison, "X vs Y"), LEARN (how to, what is, guide, tutorial), NAVIGATE (a brand name on its own: drop these).
- **Opportunity, 0 to 100**: when `research_keywords` returned measured monthly volume and difficulty, ground the score in those numbers. On standalone runs without measured volume, estimate opportunity instead. Reward specific, multi-word, commercial phrases. Mark down broad single-word head terms, which are out of reach for most sites. A long-tail commercial phrase ("best invoicing software for freelancers") beats a head term ("invoicing") even though the head term has more raw volume.
- **volume / est_volume**: when `research_keywords` returned measured monthly search volume, report the exact measured number and label it `measured`. For keywords without measured data, use a rough bucket (High, Medium, Low, or an order-of-magnitude guess) and always label it `est.` so nobody mistakes an estimate for measured data.

Keep the best 40 to 60. Drop NAVIGATE terms and anything off-topic.

### 6. Cluster

Group the survivors into 5 to 8 named content themes. Clusters become the spine of a content calendar.

## Output

A table or CSV with `keyword,intent,volume_or_est,opportunity,cluster` (preserving measured monthly volume when returned by `research_keywords`, and marking unmeasured entries `est.`), plus the cluster list and a short note on which keywords to write first and why.

## Optional hosted MCP connector

This workflow runs locally with no extra account needed. To run live Search Console, keyword volume, audit, and CMS actions in the same conversation, use the bundled The SEO Agent MCP connector tools included with this plugin.

## Guardrails

- Always label estimated volume as estimated. Never present a guessed number as measured.
- Never promise rankings.
- Never use em dashes.
