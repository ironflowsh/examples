# hip4-spread-watcher

Watches every active HIP-4 binary on Hyperliquid and alerts when the
**YES + NO last-fill prices** sum drifts more than `--threshold-bps` from 1.0.

For binary outcome contracts the no-arbitrage invariant is `YES + NO = 1.0`. When it doesn't hold, *something is happening* — news arrived mid-thread, a sweep ate one side of the book, or a thin market is mid-resolution. This script is the dumbest possible detector for that.

~80 lines of Python. Hits the **public, unauthenticated** [`/v1/predictions/summary`](https://api.ironflow.sh/v1/predictions/summary?window=1d) endpoint, so it works on the free tier without a key.

## Run

```bash
pip install -r requirements.txt
python hip4_spread_watcher.py --threshold-bps 200
```

Polls every 30s. Prints the YES/NO marks + sum + drift for every active binary, flags the ones over your threshold.

## Sample output

```
2026-05-03 19:42:11 UTC  ·  checked 2 binary pair(s)
  binary-10                                 YES=0.6311 NO=0.3689  Σ=1.0000  drift=   0.0bps
  BTC-78213-20260503                        YES=0.0000 NO=1.0000  RESOLVED
```

## Why this matters

- **Arbitrage scan**: `Σ ≠ 1.0` on a liquid binary is a tradable inefficiency
- **Resolution monitoring**: as a market approaches resolution, drift widens, then snaps to {0, 1}
- **Liquidity health**: persistent drift on a market = thin book, mostly stale orders

## One-shot mode

```bash
python hip4_spread_watcher.py --once --threshold-bps 100
```

Useful for cron jobs or CI checks.

## Extending

- Swap the `print` for a Slack/Discord webhook for production alerting
- Pair with `/v1/fills?market_class=prediction` to drill into recent fills on flagged binaries
- Use `ironflow-sdk` (full-featured) instead of raw `httpx` if you want typed responses + streaming
