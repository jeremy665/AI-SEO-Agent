# The SEO Agent Plugin for Claude

Run complete SEO and AI search (AEO) workflows inside Claude using 10 structured workflow skills paired with **The SEO Agent** remote MCP server (`https://www.theseoagent.ai/mcp`).

## What is included

- **Remote MCP Server (`the-seo-agent`):** OAuth 2.1 Streamable HTTP server with 23 read and write tools (zero delete tools) for Google Search Console quick wins, technical site audits, real monthly search volume and keyword difficulty, AI search visibility scans, brand-aligned article briefs, workspace drafts, and two-step confirmed CMS publishing.
- **10 SEO & AEO Skills:**
  - `seo-site-audit`: Technical, content, and ranking audit diagnosis with ranked fixes
  - `ai-overview-visibility`: AI answer engine citation gap audit and rewrite plan
  - `core-update-check`: Traffic drop diagnosis and page-level recovery workflow
  - `seo-keyword-research`: Demand-verified keyword discovery and content calendar prioritization
  - `seo-content-writing`: Brand-voice drafting grounded in verified internal links
  - `seo-content-review`: Pre-publish editorial, citation, and SEO quality review
  - `seo-publish`: Two-step preview-and-confirm CMS publishing checklist
  - `seo-article-export`: Clean Markdown and frontmatter export for static sites and CMS workflows
  - `seo-backlink-swaps`: Relevant partner outreach and link-opportunity evaluation
  - `seo-workflow`: End-to-end weekly SEO operating cadence

## Authentication & Privacy

- Connecting the remote MCP server uses OAuth 2.1 (PKCE S256) with your The SEO Agent account.
- No local API keys or environment variables are read from your machine.
- Privacy Policy: https://www.theseoagent.ai/privacy
- Terms of Service: https://www.theseoagent.ai/terms
- Documentation: https://www.theseoagent.ai/connect/mcp
- Support: jeremy@theseoagent.ai

## Install in Claude Code

```text
/plugin install the-seo-agent --marketplace jeremy665/AI-SEO-Agent
```
