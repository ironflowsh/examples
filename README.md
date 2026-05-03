# Ironflow examples

Copy-paste-runnable scripts built on the [Ironflow](https://ironflow.sh) market data API for Hyperliquid (perps, HIP-3 builder markets, HIP-4 prediction markets, spot).

| Example | Language | What it does |
|---------|----------|--------------|
| [`whale-tracker/`](./whale-tracker) | TypeScript | Streams every fill above a USD threshold. Optional Slack webhook. |
| [`hip4-spread-watcher/`](./hip4-spread-watcher) | Python | Watches every HIP-4 binary for `\|YES + NO − 1.0\| ≥ Xbps` arbitrage drift. |
| [`mcp-claude-demo/`](./mcp-claude-demo) | Markdown | 60-second setup to give Claude live access to HL tick data via MCP. |

Each example is self-contained and runs in one command. None of them are longer than ~80 lines.

## Get an API key (free)

Free tier covers everything in this repo:

- 24h history
- 10 req/min
- 5 tracked addresses
- No credit card

Sign up at [ironflow.sh/dashboard/login](https://ironflow.sh/dashboard/login) — magic link, no password.

## SDKs

- **TypeScript** — [`@ironflowsh/sdk`](https://www.npmjs.com/package/@ironflowsh/sdk) (`npm install @ironflowsh/sdk`)
- **Python** — [`ironflow-sdk`](https://pypi.org/project/ironflow-sdk/) (`pip install ironflow-sdk`)
- **MCP** — [`@ironflowsh/mcp`](https://www.npmjs.com/package/@ironflowsh/mcp) for Claude Desktop / Claude Code / Cursor

## What's not in this repo (yet)

PRs welcome:

- Funding-rate dashboard (rust? go?)
- Liquidation heat-map renderer
- Cross-builder cohort analyzer
- Polymarket ↔ HIP-4 spread arbitrage scanner
- Vault leaderboard tracker

## Links

- API docs: https://docs.ironflow.sh (or read [`openapi.yaml`](https://api.ironflow.sh/openapi.yaml))
- Live dashboard: https://ironflow.sh/hip4 (HIP-4 prediction markets)
- Status: https://ironflow.sh/status
- Support: hello@ironflow.sh

## License

MIT.
