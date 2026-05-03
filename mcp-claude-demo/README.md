# mcp-claude-demo

How to give Claude (Desktop or Code) live access to Hyperliquid market data via the [`@ironflowsh/mcp`](https://www.npmjs.com/package/@ironflowsh/mcp) server. After ~60 seconds of setup you can ask Claude things like *"what's the largest BTC-PERP fill in the last hour?"* and get a real answer pulled from tick-level data.

## Setup (Claude Desktop)

1. Get a free Ironflow API key at [ironflow.sh/dashboard/login](https://ironflow.sh/dashboard/login).

2. Open your Claude Desktop config file:
   - **macOS**: `~/Library/Application Support/Claude/claude_desktop_config.json`
   - **Windows**: `%APPDATA%\Claude\claude_desktop_config.json`

3. Add the Ironflow MCP server:

```json
{
  "mcpServers": {
    "ironflow": {
      "command": "npx",
      "args": ["-y", "@ironflowsh/mcp"],
      "env": {
        "IRONFLOW_API_KEY": "if_your_key_here"
      }
    }
  }
}
```

4. Restart Claude Desktop. You should see a 🔌 icon in the input area; click it to confirm `ironflow` is listed.

## Setup (Claude Code)

```bash
claude mcp add ironflow --env IRONFLOW_API_KEY=if_xxx -- npx -y @ironflowsh/mcp
```

Then in any Claude Code session you can ask data questions and Claude will call the right tool.

## Sample prompts

Once installed, try these:

> *What's the current price and 24h volume of BTC-PERP on Hyperliquid?*

> *Show me the largest 5 fills on ETH-PERP in the last hour, with the wallet addresses.*

> *Pull recent liquidations on SOL-PERP and tell me whether longs or shorts are getting wrecked harder right now.*

> *List all active HIP-3 builder markets and rank them by 24h volume.*

> *On the active HIP-4 binary, what's the current YES price and how has it moved over the last 4 hours?*

> *For wallet 0xabc...def, show the last 20 trades grouped by market.*

Claude will pick the right MCP tool (e.g. `get_recent_trades`, `get_liquidations`, `list_markets`) and assemble a real answer from tick-level data — not a guess.

## Available tools

The MCP server exposes 22 tools covering:

| Category | Tools |
|----------|-------|
| Markets | `list_markets`, `get_price`, `get_mark_prices` |
| Trades & fills | `get_recent_trades`, `get_fills` |
| Order book | `get_orderbook` |
| OHLCV | `get_candles` |
| Liquidations | `get_liquidations`, `get_liquidation_levels` |
| Funding | `get_funding_rates`, `get_funding_stats` |
| Open interest | `get_open_interest` |
| Wallet activity | `get_deposits`, `get_withdrawals`, `get_order_statuses`, `get_vault_operations` |
| Analytics (Builder+) | `get_net_flows`, `get_order_flow`, `get_vault_leaderboard` |
| Status | `get_status_metrics`, `get_status_history` |
| Bulk export (Builder+) | `export_data` |

Each tool description tells Claude when to use it; you don't need to memorize them.

## Why this is useful

- **Trading research**: ask plain-English questions, get tick-level answers. No SQL, no docs to memorize.
- **Bot prototyping**: Claude can write you a Python or TypeScript script that uses the SDK, *informed by real data shapes it just observed*.
- **Cross-builder analytics**: questions like "which wallets traded both Ventuals and Felix this week?" become single prompts instead of multi-query SQL.

## Tier note

Free tier: 24h history, 10 req/min, no WebSocket. Most exploratory prompts work fine. Builder ($149/mo) unlocks the analytics tools and 1-year history.

## Related

- [`@ironflowsh/sdk`](https://www.npmjs.com/package/@ironflowsh/sdk) — full TypeScript SDK
- [`ironflow-sdk`](https://pypi.org/project/ironflow-sdk/) — Python SDK
- [/v1 OpenAPI spec](https://api.ironflow.sh/openapi.yaml) — the REST API the MCP wraps
- [Live HIP-4 dashboard](https://ironflow.sh/hip4) — example of what's possible on the data
