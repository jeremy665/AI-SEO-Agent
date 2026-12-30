# The SEO Agent Plugin for Claude

Audit a website, find pages close to ranking on Google, research keywords, and draft improvements inside Claude. Eight of the 10 SEO and AI search (AEO) skills integrate with the bundled **The SEO Agent** remote MCP server (`the-seo-agent`) when already connected for measured Search Console, keyword volume, site audits, AI visibility, and reviewed CMS publishing, and fall back cleanly to standalone public checks when no workspace is connected. The other two skills (`seo-content-review` and `seo-article-export`) run 100% locally.

## Core workflows (start here)

- `seo-site-audit`: Technical, content, and on-page audit diagnosis with concrete URL-level fixes (works standalone on any public site, or with your connected workspace audit)
- `seo-keyword-research`: Demand-verified keyword discovery, intent classification, and content prioritization (standalone public signals, or live measured monthly volume and difficulty when connected)
- `seo-workflow`: End-to-end weekly SEO operating cadence combining site health, priority opportunities, and next actions (standalone or connected workspace)
- `ai-overview-visibility`: AI answer engine citation gap audit comparing which pages Google AI Overviews cite and what to fix (standalone or connected workspace)

## Specialist skills

- `core-update-check`: Traffic drop diagnosis and page-level recovery workflow (standalone or connected workspace)
- `seo-content-writing`: Brand-voice drafting grounded in verified internal links (standalone or connected workspace)
- `seo-content-review`: Pre-publish editorial, citation, and SEO quality review (local standalone only)
- `seo-publish`: Two-step preview-and-confirm CMS and repository publishing checklist (Git PR standalone or connected MCP CMS)
- `seo-article-export`: Clean Markdown and frontmatter export for static sites and CMS workflows (local standalone only)
- `seo-backlink-swaps`: Relevant partner outreach and link-opportunity evaluation (standalone or connected workspace)

## Remote MCP server (`the-seo-agent`)

- OAuth 2.1 Streamable HTTP server with 26 hosted tools (1 public site-check preview + 25 workspace read and write tools, zero delete tools) for Google Search Console quick wins, technical site audits, real monthly search volume and keyword difficulty, AI search visibility scans, brand-aligned article briefs, workspace drafts, and two-step confirmed CMS publishing.

## Authentication & Privacy

- Connecting the remote MCP server uses OAuth 2.1 (PKCE S256) with your The SEO Agent account.
- No local API keys or environment files are read from your machine.
- Privacy Policy: https://www.theseoagent.ai/privacy
- Terms of Service: https://www.theseoagent.ai/terms
- Documentation: https://www.theseoagent.ai/connect/mcp
- Support: jeremy@theseoagent.ai
