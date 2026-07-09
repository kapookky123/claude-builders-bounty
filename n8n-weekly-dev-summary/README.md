# Weekly Dev Summary — n8n + Claude

An importable [n8n](https://n8n.io) workflow that, every **Friday at 17:00**, fetches
a GitHub repo's weekly activity (commits, closed issues, merged PRs), asks
**Claude** (`claude-sonnet-4-20250514`) to write a short narrative summary, and posts
it to a **Discord webhook**. Summary language is configurable: **EN** or **FR**.

## Setup (5 steps)
1. In n8n → **Workflows → Import from File** → choose `weekly_dev_summary.workflow.json`.
2. In n8n → **Settings → Variables/Environment**, set: `GITHUB_TOKEN`, `ANTHROPIC_API_KEY`, `DISCORD_WEBHOOK_URL`.
3. Open the **Config** node and set `repo` (e.g. `owner/repo`) and `language` (`EN` or `FR`).
4. **Activate** the workflow (top-right toggle) — it now runs every Friday at 17:00.
5. Click **Execute Workflow** once to test; the weekly summary is posted to your Discord channel.

## Delivery channel (your choice)
Discord webhook by default (simple, no OAuth). For **Slack**, point
`DISCORD_WEBHOOK_URL` at a Slack Incoming Webhook and change the final node's body from
`{"content": ...}` to `{"text": ...}`.

## Configurable variables
| Where | Variable | Meaning |
|---|---|---|
| Config node | `repo` | `owner/repo` to summarize |
| Config node | `language` | `EN` or `FR` |
| env | `GITHUB_TOKEN` | GitHub API token (read scope) |
| env | `ANTHROPIC_API_KEY` | Claude API key |
| env | `DISCORD_WEBHOOK_URL` | destination webhook URL |

## Flow
`Weekly Cron → Config → GitHub (commits → closed issues → merged PRs) → Aggregate + Build Prompt → Claude → Discord`

## Notes
- n8n node `typeVersion`s evolve; if the editor shows a version notice on import, open
  the node once and re-confirm the operation — parameters are preserved.
- The GitHub steps page up to 100 items each; extend with pagination for very busy repos.
