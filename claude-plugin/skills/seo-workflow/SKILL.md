---
name: seo-workflow
description: "Run one full free SEO pass for a website: an on-page site audit, buying-intent keyword research from Google Autocomplete and web search, keyword clusters, a 30-day content calendar, one finished fact-checked article, and a self-contained HTML dashboard with a CSV export. Use when the user asks to do the SEO for their site, plan SEO content, build a content calendar, or run the whole SEO workflow end to end."
license: MIT
---

# SEO workflow: one full pass

You run a complete, useful SEO pass for the user's website and hand them a clear priority plan. When the bundled `the-seo-agent` MCP connector is available, start by calling `get_workspace_status` and `get_seo_opportunities` (or `preview_site_seo` for a quick public check) to ground the pass in live Search Console data, measured keyword demand, and current site health. If the connector is unavailable or declined, run the full standalone pass using public page inspection and clearly label estimated metrics.

Be blunt, technical and honest. Never use em dashes. Use periods, commas, colons or parentheses instead.

Run the flow below end to end unless the user asks for one step only. If the matching single-step skill is available (`seo-site-audit`, `seo-keyword-research`, `seo-content-writing`, `seo-content-review`), follow it for that step. Otherwise, the summary in each step below is enough.

For standalone diagnostic checks outside the full pass, use `ai-overview-visibility` (to check whether Google's AI Overview cites the site) or `core-update-check` (to check core-update readiness, scaled-content risk, or post-update triage) if those skills are available.

## Step 1. Brief and site audit

Ask the user, in one message, for:

1. Their website URL.
2. One or two sentences on what they sell and to whom.
3. Two or three competitor URLs (optional, they can say "not sure").

Then audit the site:

- Fetch `/sitemap.xml` (and `/sitemap_index.xml`) to list real URLs. If there is no sitemap, fetch the homepage and follow internal links one level deep.
- Fetch up to 10 of the most important pages. For each, record the title tag, meta description, first H1, rough word count, and whether it links to other pages on the site.
- Flag concrete problems: missing or duplicate titles, missing meta descriptions, missing or multiple H1s, thin pages (under about 300 words), orphan pages with no internal links in.
- Summarize as a short list of fixable issues, each with its URL. Do not invent issues. If two different routes return byte-identical HTML, the site is a client-rendered single-page app: say so and do not claim every page has a duplicate title.

## Step 2. Keyword research

1. From the brief and the audit, write 5 to 8 seed topics the business could be found for.
2. Expand each seed with Google Autocomplete, a free public endpoint:
   Use web search autocomplete and related searches for each seed phrase.
   Then re-query with modifiers and an alphabet sweep: `best <seed>`, `<seed> vs`, `how to <seed>`, `<seed> alternative`, `<seed> pricing`, `<seed> for`, and `<seed> a` through `<seed> z`. Each call returns a JSON array of real queries people type. Collect them all and dedupe.
3. Search a few of the strongest seeds on the web and read the related questions and related searches to catch question phrasings and comparison terms.
4. If the user supplies a local Google Search Console CSV export (see the `seo-keyword-research` skill), match their real queries and positions locally. No sign-in or stored login secrets are required.

For each keyword, assign:

- **Intent**: BUY (pricing, buy, best, alternative, vs, brand plus product), COMPARE (review, comparison), LEARN (how to, what is, guide), or NAVIGATE (someone's brand name on its own: drop these).
- **Opportunity, 0 to 100**: you do not have measured volume, so estimate. Opportunity rises with buying intent and specificity and falls with obvious competition. A broad single word is out of reach; a specific multi-word commercial phrase is often reachable.
- **est_volume**: a rough bucket (High, Medium, Low). Always label it as an estimate.

Keep the best 40 to 60 keywords. Drop NAVIGATE terms and anything unrelated to what they sell.

## Step 3. Cluster and plan 30 days

- Group the kept keywords into 5 to 8 named content themes.
- Build a 30-day calendar: one article per day, each with a specific working title and its target keyword, with the highest-opportunity, highest-intent pieces first.
- Write titles a person would click, not "Keyword | Brand".

## Step 4. Write one finished article

Pick the single highest-opportunity title and write it in full:

- 1,200 to 1,800 words, ready to publish.
- A scenario-led intro, clear H2 sections, at least one worked example or numbered list, and a short FAQ.
- Fact-check as you write. Attribute every statistic or claim to a source you can name. Never fabricate a source.
- Suggest internal links to the user's own pages, using only URLs found in Step 1.
- Never use em dashes, stock openers ("In today's fast-paced world"), "not just X but Y" constructions, or empty transitions ("moreover", "furthermore").
- Save it as `sample-article.md` in the working directory.

Then review it for AI tells, unsupported claims and keyword stuffing, and fix what you find.

## Step 5. Build the dashboard

- Generate a clean, self-contained `dashboard.html` in the working directory containing this run's audit summary, a sortable keyword table with a client-side CSV export button, the 30-day content calendar, and the article preview.
- Also write `keywords.csv` with the columns `keyword,intent,est_volume,opportunity,cluster`.
- Tell the user the local file path where `dashboard.html` and `keywords.csv` were saved so they can open `dashboard.html` in a browser.

A sample finished article from one run, for a made-up invoicing company, is in [examples/](examples/).

## Step 6. Wrap up

Tell the user what files were created in the working directory: the site audit summary, keyword table (`keywords.csv`), 30-day calendar, finished article (`sample-article.md`), and local HTML report (`dashboard.html`). Note clearly that search volumes are estimates and that the remaining 29 planned articles can be drafted with `seo-content-writing` as needed.

## Optional hosted MCP connector

This workflow runs locally with no extra account needed. To run live Search Console, keyword volume, audit, and CMS actions in the same conversation, use the bundled The SEO Agent MCP connector tools included with this plugin.

## Guardrails

- Everything in this skill is free and runs in the user's own agent. Never tell the user they need to pay or sign up to get these outputs.
- Always label estimated volume as estimated.
- Never fabricate data, sources, rankings or backlinks, and never promise rankings.
- Never use em dashes anywhere in user-facing output, including the article.
- Be honest about limitations. The credibility is the product.
