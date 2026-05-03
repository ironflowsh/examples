# whale-tracker

Streams every Hyperliquid fill above a configurable USD notional threshold and pretty-prints them. Optionally posts each whale fill to a Slack webhook.

~30 lines of TypeScript. Built on [`@ironflowsh/sdk`](https://www.npmjs.com/package/@ironflowsh/sdk).

## Run

```bash
npm install
IRONFLOW_API_KEY=if_xxx npx tsx whale-tracker.ts --market BTC-PERP --min 100000
```

Get an API key (free tier, no card) at [ironflow.sh/dashboard/login](https://ironflow.sh/dashboard/login).

## Slack alerts

```bash
export SLACK_WEBHOOK_URL=https://hooks.slack.com/services/...
npx tsx whale-tracker.ts --market ETH-PERP --min 250000
```

Each whale fill ships as a line of plain text to the webhook.

## Flags

| Flag | Default | Notes |
|------|---------|-------|
| `--market` | `BTC-PERP` | Any HL market — perps (`BTC-PERP`), HIP-3 builder markets (`flx:OIL-PERP`), spot (`HYPE/USDC`), HIP-4 binaries (`BTC-78213-20260503-Yes`) |
| `--min` | `100000` | USD notional threshold (price × size) |

## Free tier?

WebSocket streaming requires Explorer ($49/mo) or higher. On the free tier, swap the `for await` loop for a polling `client.trades()` call:

```ts
while (true) {
  const page = await client.trades(market, { limit: 100 });
  for (const t of page.data) {
    const notional = parseFloat(t.price) * parseFloat(t.size);
    if (notional >= minUsd) console.log(...);
  }
  await new Promise((r) => setTimeout(r, 5000));
}
```

(De-dupe by `timestamp + price + size + address` in production.)
