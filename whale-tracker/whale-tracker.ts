// whale-tracker.ts
//
// Streams every Hyperliquid fill above a configurable USD notional threshold,
// pretty-prints to stdout and (optionally) ships a one-line alert to Slack.
//
// Run:
//   IRONFLOW_API_KEY=if_xxx npx tsx whale-tracker.ts --market BTC-PERP --min 100000
//
// Optional Slack:
//   SLACK_WEBHOOK_URL=https://hooks.slack.com/... npx tsx whale-tracker.ts ...
//
// Free-tier note: WS is paid (Explorer+). Free-tier users can swap the
// stream loop for a polling `client.trades()` call — see README.

import { Ironflow } from "@ironflowsh/sdk";

const API_KEY = process.env.IRONFLOW_API_KEY;
if (!API_KEY) {
  console.error("set IRONFLOW_API_KEY (get one at https://ironflow.sh/dashboard/login)");
  process.exit(1);
}

// Parse a couple of CLI flags. No yargs dep — it's 5 lines.
const args = process.argv.slice(2);
function flag(name: string, fallback: string): string {
  const i = args.indexOf(`--${name}`);
  return i >= 0 ? args[i + 1] ?? fallback : fallback;
}
const market = flag("market", "BTC-PERP");
const minUsd = parseFloat(flag("min", "100000"));
const slackUrl = process.env.SLACK_WEBHOOK_URL;

const client = new Ironflow({ apiKey: API_KEY });

console.log(`watching ${market} for fills ≥ $${minUsd.toLocaleString()}…`);
if (slackUrl) console.log("(slack alerts enabled)");

for await (const t of client.stream.trades(market)) {
  const px = parseFloat(t.price);
  const sz = parseFloat(t.size);
  const notional = px * sz;
  if (notional < minUsd) continue;

  const ts = new Date(t.timestamp).toISOString();
  const dir = t.side === "buy" ? "🟢 BUY " : "🔴 SELL";
  const line = `${ts}  ${dir}  ${market}  ${sz} @ $${px.toFixed(2)}  =  $${Math.round(notional).toLocaleString()}`;
  console.log(line);

  if (slackUrl) {
    fetch(slackUrl, {
      method: "POST",
      headers: { "content-type": "application/json" },
      body: JSON.stringify({ text: `🐋 ${line}` }),
    }).catch((e) => console.error("slack post failed:", e));
  }
}
