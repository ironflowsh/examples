"""hip4_spread_watcher.py

Watches every active HIP-4 binary on Hyperliquid and alerts when the
sum of YES + NO last-fill prices drifts more than `--threshold-bps` from
1.0 — that's the no-arbitrage invariant for binary outcome contracts.

Real, common reasons it drifts:
  * news arrives mid-thread, one leg re-prices before the other
  * a sweeping market order eats one side of the book
  * thin liquidity right after market open / right before resolution

Run:
    pip install ironflow-sdk
    IRONFLOW_API_KEY=if_xxx python hip4_spread_watcher.py --threshold-bps 200

Hits the public /v1/predictions/summary endpoint (no auth) every 30s,
so this works on the free tier — no key needed for the data itself.
The IRONFLOW_API_KEY is only used if you want to enrich with /v1/markets.
"""

from __future__ import annotations

import argparse
import asyncio
import os
import time
from collections import defaultdict
from typing import Any

import httpx

API_URL = os.environ.get("IRONFLOW_API_URL", "https://api.ironflow.sh")
POLL_SECONDS = 30


def pair_binaries(active: list[dict[str, Any]]) -> dict[str, dict[str, dict[str, Any]]]:
    """Group YES/NO sibling markets by underlying-and-strike.

    Strategy: if display_symbol ends in '-Yes' or '-No', strip the suffix.
    Otherwise (when the resolver hasn't fetched outcomeMeta yet), pair by
    even/odd hl_coin index — HL convention is even = YES, odd = NO.
    """
    groups: dict[str, dict[str, dict[str, Any]]] = defaultdict(dict)
    for m in active:
        ds = m["display_symbol"]
        if ds.endswith("-Yes"):
            key, side = ds[:-4], "yes"
        elif ds.endswith("-No"):
            key, side = ds[:-3], "no"
        else:
            # Synthetic '#N-OUTCOME' fallback. Pair by hl_coin parity.
            coin = m.get("hl_coin", "")
            if not coin.startswith("#"):
                continue
            try:
                idx = int(coin[1:])
            except ValueError:
                continue
            base = idx - (idx % 2)
            key = f"binary-{base}"
            side = "yes" if idx % 2 == 0 else "no"
        groups[key][side] = m
    return groups


async def poll_once(client: httpx.AsyncClient, threshold_bps: float) -> None:
    r = await client.get(f"{API_URL}/v1/predictions/summary", params={"window": "1d"})
    r.raise_for_status()
    summary = r.json()
    binaries = pair_binaries(summary.get("active_markets", []))

    when = time.strftime("%Y-%m-%d %H:%M:%S UTC", time.gmtime())
    print(f"\n{when}  ·  checked {len(binaries)} binary pair(s)")

    for underlying, sides in sorted(binaries.items()):
        yes = sides.get("yes")
        no = sides.get("no")
        if not yes or not no:
            print(f"  {underlying:40s}  incomplete pair, skipping")
            continue
        yes_px = float(yes["last_price"])
        no_px = float(no["last_price"])
        s = yes_px + no_px
        # bps drift from 1.0 — symmetric, so abs.
        bps = abs(s - 1.0) * 10_000

        # Skip resolved markets (one leg at 1.0, the other at 0.0; sum still ≈ 1.0
        # but the drift is conceptually different).
        if (yes_px <= 0.001 or yes_px >= 0.999) and (no_px <= 0.001 or no_px >= 0.999):
            print(f"  {underlying:40s}  YES={yes_px:.4f} NO={no_px:.4f}  RESOLVED")
            continue

        flag = "  ⚠ ARB" if bps >= threshold_bps else ""
        print(f"  {underlying:40s}  YES={yes_px:.4f} NO={no_px:.4f}  Σ={s:.4f}  drift={bps:6.1f}bps{flag}")


async def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--threshold-bps", type=float, default=200, help="alert when |YES+NO − 1.0| ≥ this many bps")
    p.add_argument("--once", action="store_true", help="run a single check and exit")
    args = p.parse_args()

    print(f"polling {API_URL}/v1/predictions/summary every {POLL_SECONDS}s")
    print(f"alerting on |YES+NO − 1.0| ≥ {args.threshold_bps}bps")

    async with httpx.AsyncClient(timeout=10.0) as client:
        while True:
            try:
                await poll_once(client, args.threshold_bps)
            except httpx.HTTPError as e:
                print(f"  ! poll failed: {e}")
            if args.once:
                return
            await asyncio.sleep(POLL_SECONDS)


if __name__ == "__main__":
    asyncio.run(main())
