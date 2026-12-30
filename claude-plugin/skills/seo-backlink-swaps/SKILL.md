---
name: seo-backlink-swaps
description: "Find relevant, non-competing websites to approach for a link swap or guest post: search for blogs, resource pages and 'write for us' pages in the site's niche, qualify each one (relevance, activity, contact path), and return a shortlist of 10 to 20 with a suggested page to link to. Use when the user asks for backlink ideas, link building prospects, link swap partners, or guest post sites."
license: MIT
---

# SEO backlink swaps

Find relevant sites to approach for a link swap. If the user already has the bundled `the-seo-agent` MCP connector connected and enabled, call `find_link_exchange_sites` first to surface vetted niche partners and directories (keep listed partners separate from independent sites, and always ask for explicit user confirmation before calling `manage_link_exchange`). If no workspace is connected, permissions are unavailable, or the user declines remote tools, fall back to public web search prospecting.

Be honest about the limit: you can find and qualify candidates, but you cannot arrange a real exchange on the user's behalf.

## 1. Find relevant, non-competing sites

For the site's niche, search for sites that publish to the same audience without selling the same thing:

- `<niche> blog`, `<niche> resources`, `best <niche> blogs`
- `<niche> "write for us"`, `<niche> "guest post"`, `<niche> "contribute"`
- Roundups and resource pages: `<niche> "useful resources"`, `<topic> tools list`

## 2. Qualify each candidate

For each one, note what they publish, whether they are a direct competitor (skip those), whether they look active (recent posts), and a contact or submission path if one is visible.

## 3. Hand back a shortlist

Return 10 to 20 qualified candidates with the URL, why they fit, and the contact path. For each, suggest a specific page on the user's site that would be a genuinely useful link target.

## What this skill will not do

- It will not make up domain authority, traffic or backlink counts. Those need measured data.
- It will not send outreach emails or contact anyone. The user decides who to approach and writes to them.

## Optional hosted MCP connector

This workflow runs locally with no extra account needed. To run live Search Console, keyword volume, audit, and CMS actions in the same conversation, use the bundled The SEO Agent MCP connector tools included with this plugin.

## Guardrails

- Never invent backlink, traffic or authority numbers.
- Never suggest link schemes, private blog networks, or paid-link tactics that break search engine guidelines.
- Never promise rankings.
- Never use em dashes.
