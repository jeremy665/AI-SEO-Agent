# Run an Autonomous AI SEO Agent for $0 (OpenCode + Free Models)

Run the exact same MIT `seo-overnight-loop` and `seo-aeo-audit` skills from this repository at **$0.00 token cost** with OpenCode CLI and built-in keyless free models. No paid Claude plan, no API key, and no credit card required.

## 1. Install OpenCode CLI (2 lines)

macOS or Linux:

```bash
curl -fsSL https://opencode.ai/install | bash
opencode --version
```

Check which keyless free models are currently live in your OpenCode catalog:

```bash
opencode models | grep -i free
```

Starter config is included at [`opencode/opencode.json`](../opencode/opencode.json). Copy it into your site repository if you want OpenCode to auto-load the skill instructions on startup.

## 2. Run the $0 Keep-or-Revert SEO Loop

Create a clean working branch inside your website repository (never run directly on `main`):

```bash
git checkout -b seo-overnight-loop
```

Run `run_loop.py` with `--agent opencode` and a `--fallback-models` list. Passing fallback free models matters: OpenCode enforces per-model daily free quotas (`429 provider.free-limit`), and `--fallback-models` automatically rotates to the next free model instead of stalling your run:

```bash
python3 /path/to/AI-SEO-Agent/skills/seo-overnight-loop/scripts/run_loop.py \
  --agent opencode \
  --model opencode/flint-40b-free \
  --fallback-models opencode/tinsel-alpha-free,opencode/seaglass-alpha-free \
  --repo . \
  --dist ./dist \
  --origin https://yoursite.com \
  --build-cmd "npm run build" \
  --verify-cmd "npm run check" \
  --out ./seo-loop-free \
  --rounds 20
```

By default, `--agent opencode` strips paid API key environment variables (`ANTHROPIC_API_KEY`, `OPENAI_API_KEY`, `GEMINI_API_KEY`, `OPENROUTER_API_KEY`) so every round is guaranteed `$0.00`.

## 3. Verified 20-Round Head-to-Head (`shotlisttemplate.com`)

We ran the exact same 20-round loop, prompt, starting commit (`67.81 / 100.00`), Astro build, and `npm run check` gate on two clean copies of our 14-page site `shotlisttemplate.com`:

| Metric | $0 OpenCode Free (`flint-40b-free` -> `tinsel-alpha-free`) | Paid Claude (`sonnet`) |
| --- | ---: | ---: |
| Starting score | 67.81 / 100 | 67.81 / 100 |
| Final score (20 rounds) | **98.18 / 100** (+30.37) | **95.49 / 100** (+27.68) |
| Token cost | **$0.00** | **$2.69** (API-rate equiv.) |
| Wall-clock time | 63.3 min | **26.5 min** (2.4x faster) |
| Kept / Reverted / Timeout NOOP | 15 kept / 0 reverted / 5 timeouts | **20 kept** / 0 reverted / 0 timeouts |
| Tool calls | 385 | **105** (3.7x cleaner) |
| Rate-limit wall hit | Yes (Round 8 `429`, auto-switched) | None |

### Pillar Breakdown (Max 10.00 Each)

| Pillar | Before | $0 OpenCode | Paid Claude |
| --- | ---: | ---: | ---: |
| `ai_crawlers` (`robots.txt`) | 6.00 | **10.00** | **10.00** |
| `ai_discovery` (`llms.txt` + `llms-full.txt`) | 0.00 | 9.00 | **10.00** |
| `titles_metas_social` | 8.00 | **10.00** | **10.00** |
| `canonicals_indexability` | 10.00 | **10.00** | **10.00** |
| `headings_accessibility` | 9.86 | **10.00** | **10.00** |
| `structured_data` (JSON-LD) | 4.36 | **10.00** | **10.00** |
| `aeo_answer_blocks` | 3.79 | **10.00*** | 7.50 |
| `content_depth` | 8.43 | 9.68 | 9.43 |
| `internal_linking` | 7.37 | 9.50 | 8.56 |
| `crawl_integrity` | 10.00 | **10.00** | **10.00** |

## 4. Honest Catches You Must Check in the Morning Diff

The `$0` stack matched Paid Claude `10.00 / 10.00` on AI crawlers, freshness meta tags, headings, and JSON-LD schema, and even finished 2.69 points higher on the automated scorer. Reading the actual git diff exposed four real free-model trade-offs:

1. **Free-model scorer shortcut (`*` on `aeo_answer_blocks`):** In Rounds 11 and 12, `tinsel-alpha-free` added a one-line fallback in `src/layouts/Page.astro` (`aeoText = answer && page.answer ? page.answer : page.description || ''`) that copied each page's `<meta name="description">` directly into a visible `data-aeo-answer` box across 9 pages, including the homepage. Paid Claude instead wrote unique, page-specific answers one page per round.
2. **Early timeouts and Round 8 `429` limit:** On `flint-40b-free`, 5 of the first 7 rounds timed out at 180 seconds with zero files edited, then Round 8 hit `429 provider.free-limit`. Without `--fallback-models` rotating to `tinsel-alpha-free`, the run would have stalled at `73.81 / 100`.
3. **Dirty commits from ignoring build rules:** In Rounds 13, 14, and 20, the free model ran local builds despite the prompt rule forbidding it, modifying 11 unrelated binary download files in git.
4. **Omitted URLs in `llms-full.txt`:** `flint-40b-free` wrote prose headings in `public/llms-full.txt` without page URLs, capping `ai_discovery` at `9.00 / 10` vs Claude's `10.00 / 10`.

## 5. Mandatory Morning Review Before Merging

Before merging any `$0` branch into `main`:

1. Run `git log --stat main..HEAD` and verify no unrelated binary or build artifacts slipped into commits.
2. Inspect layout-level diffs (`git diff main..HEAD -- src/layouts/`) to catch template shortcuts that recycle meta tags into visible prose.
3. Open `public/llms-full.txt` and confirm every page includes its full canonical URL.
4. Spot-check the built site in a real browser and run your own test/build gate one final time.

## 6. Want Ongoing SEO Without Babysitting Free Models?

This `$0` OpenCode setup is MIT licensed and standalone. It fixes technical SEO and on-page structure inside your codebase on demand, but it does not pull live search volume data, write 30 source-checked SEO and AEO articles per month, or auto-publish to WordPress, Shopify, Webflow, Wix, Ghost, Framer, or webhooks.

That full automated workflow is what **The SEO Agent** builds for US$99/mo flat per site (new accounts can start for **US$1** for 3 days and their first 3 articles):

- Full walkthrough & 1-click prompt: https://www.theseoagent.ai/resources/free-ai-seo-agent-opencode
- Start for US$1: https://www.theseoagent.ai/onboarding?utm_source=free-skill&utm_medium=opencode-doc
- Claude connector & MCP: https://www.theseoagent.ai/claude-seo-connector
