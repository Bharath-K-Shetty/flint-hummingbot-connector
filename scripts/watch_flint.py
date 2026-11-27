"""Run the Flint connector read-only inside Hummingbot's order book tracker and
print live top-of-book for a few markets. Needs no Flint credentials.

    .venv/bin/python scripts/watch_flint.py --pairs USDT-USDC WIF-USDC --seconds 30
"""
import os

os.environ.setdefault("GRPC_DNS_RESOLVER", "native")  # see connector/flint/__init__.py

import argparse
import asyncio
import time

from hummingbot.connector.exchange.flint.flint_exchange import FlintExchange


async def main(pairs, seconds):
    exchange = FlintExchange(trading_pairs=pairs, trading_required=False)
    await exchange.start_network()
    start = time.time()
    try:
        while not exchange.order_book_tracker.ready:
            if time.time() - start > 30:
                raise SystemExit("order books did not initialise within 30s")
            await asyncio.sleep(0.2)
        print(f"order books ready in {time.time() - start:.1f}s: {', '.join(pairs)}\n")
        print(f"{'time':>6}  {'pair':<11} {'bid':>12} {'bid size':>11}  "
              f"{'ask':>12} {'ask size':>11}  {'spread bps':>10}")
        while time.time() - start < seconds:
            for tp in pairs:
                book = exchange.order_books[tp]
                bids, asks = list(book.bid_entries()), list(book.ask_entries())
                if bids and asks:
                    bid, ask = bids[0], asks[0]
                    spread = (ask.price - bid.price) / ((ask.price + bid.price) / 2) * 1e4
                    print(f"{time.time() - start:6.1f}  {tp:<11} {bid.price:>12.6f} {bid.amount:>11.2f}  "
                          f"{ask.price:>12.6f} {ask.amount:>11.2f}  {spread:>10.2f}")
                else:
                    print(f"{time.time() - start:6.1f}  {tp:<11} {'(one side empty: quotes stale or absent)':>60}")
            await asyncio.sleep(2)
    finally:
        await exchange.stop_network()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--pairs", nargs="+", default=["USDT-USDC", "WIF-USDC", "EURC-USDC"])
    parser.add_argument("--seconds", type=float, default=20)
    args = parser.parse_args()
    asyncio.run(main(args.pairs, args.seconds))
