# Hummingbot connector for Flint

A [Hummingbot](https://hummingbot.org) spot connector for [Flint](https://flint.trade), the Solana DEX that merges private makers' quotes into one order book. **A maker can bring the Hummingbot strategy they already run and point it at Flint by changing two lines of its config.**

```diff
# demo/conf_pmm_binance.yml -> demo/conf_pmm_flint.yml
- exchange: binance
- market: USDC-USDT
+ exchange: flint
+ market: USDT-USDC
```

## Install

Python 3.12 on macOS or Linux. One command, then run it by name:

```bash
uv tool install git+https://github.com/Bharath-K-Shetty/flint-hummingbot-connector
flint-hummingbot
```

(`pipx install git+https://github.com/Bharath-K-Shetty/flint-hummingbot-connector` works too.) This installs Hummingbot with the Flint connector inside it, so Hummingbot's own app finds `flint` with no extra step. The demo needs no Flint account; trading for real does (see below).

![Demo](media/flint_hummingbot_demo.png)

Demo video: [`media/flint_hummingbot_demo.mp4`](media/flint_hummingbot_demo.mp4), one continuous terminal session rendered by `scripts/make_video.py` from the live views, running against Flint mainnet.

## Hummingbot's stock strategies on Flint

Each strategy ran unmodified on Flint's live mainnet book, through this connector's real code. Only Flint's SDK and the maker account were simulated (`scripts/flint_sim.py`), because Flint issues maker accounts itself. Real taker flow on Flint is thin (7 public trades across all markets in a 150 s sample), so the runs add a *synthetic* taker, labelled as such everywhere, to exercise the fill path.

| Strategy | Result | Run it |
|---|---|---|
| `pure_market_making` | Quotes one tick inside Flint's best bid and ask. Every fill was matched to the correct order through its decoded transaction, and the connector's streamed balances equalled the account's | `scripts/flint_tui.py --config demo/conf_pmm_flint.yml --synthetic-taker 15` |
| `cross_exchange_market_making` | Quotes WIF on Flint and hedges every Flint fill on Gate.io's live book (Hummingbot paper mode). Net position stays at 0 | `scripts/flint_tui.py --view xemm --pair WIF-USDC --synthetic-taker 15` |
| `avellaneda_market_making` | Runs, but never places an order: its trading-intensity estimate needs public trades, and Flint has too few | `scripts/verify_strategies.py --only avellaneda` |

Two things found along the way:

- Stock `cross_exchange_market_making` raises `UnboundLocalError: price_above_bid` whenever the maker book has no bids (`get_market_making_price`, `cross_exchange_market_making.py`). Flint's thin books trigger it. The strategy recovers on the next tick. The fix is one line: initialize `price_above_bid` to `s_decimal_nan`, as `top_bid_price` is.
- Stock strategies cannot price a tick when one side of Flint's book is empty, which on WIF and RENDER is 10–20% of the time (see `NOTES.md`).

## What works, and how it was checked

| Area | Status | Evidence |
|---|---|---|
| Market list, trading rules, taker fees (`ListPairs`) | Working on mainnet | `tests/test_live.py` |
| L2 book and public trades (gRPC streams) in Hummingbot's `OrderBookTracker` | Working on mainnet | After 40 s of applying deltas, the tracked book equals a fresh `GetBook` snapshot on 4 markets (`tests/test_live.py`) |
| Hummingbot discovery of `flint` and `flint_devnet` | Working | `scripts/install_into_hummingbot.sh` |
| Hummingbot's stock `pure_market_making`, unmodified, trading through this connector on live Flint books | Working, with only Flint's SDK and maker account simulated (`scripts/flint_sim.py`) | `scripts/flint_tui.py`. In a 100 s run, 6 of 6 fills were matched to the correct order through decoded transactions, and the connector's streamed balances equalled the simulated account's exactly |
| Order placement, cancels, fills, balances, expiry, recovery | Logic tested against an in-memory model of Flint's documented OrderList rules | 33 tests in `tests/test_units.py` and `tests/test_exchange.py` |
| Calls into Flint's Python SDK (`SdkQuotingBackend`) | **Not run.** Written to the documented API | The SDK is on Flint's private package index, and a `maker_id` must be issued by Flint |

The trading path has not placed a real order. That needs maker onboarding, which the next section covers.

## Design

**Orders map to Flint's OrderList model.** Hummingbot tracks individual orders. Flint's OracleOffset and LinearDistribution models have no per-order identity, so OrderList (`submit` / `cancel_by_id`) is the only model that fits. `LIMIT` and `LIMIT_MAKER` (sent as `post_only`) are supported. `MARKET` is not, because makers on Flint do not take liquidity.

**One transaction per tick.** A strategy usually cancels and replaces several orders at once. `OpBatcher` groups the operations that arrive within 25 ms into one Flint transaction per market, puts cancels first, splits batches above 12 operations, and stays under Flint's limits (10 transactions/s and 300 transactions/min). Solana transactions are atomic, so one bad operation would revert the whole batch. Cancelling an order that has just filled is the usual cause. When a batch fails, each operation is retried alone, so one stale cancel cannot take down a whole tick of quotes.

**Order ids strictly increase.** Flint rejects a `client_order_id` that is not higher than the last one for that maker, including across restarts. Hummingbot's numeric id helper masks bits and does not guarantee this. The connector seeds ids from nanoseconds since the epoch, as Flint's SDKs do, and never goes backwards.

**Unknown outcomes are not treated as failures.** If a transaction times out or the connection drops after signing, the order may be live. The connector keeps tracking it, so fills are not lost, and cancels it immediately, so it cannot rest on the book untracked.

**Fills are attributed to orders exactly where possible.** `MakerFillEvent` has no order id. The connector takes the fill's transaction signature, calls `GetDecodedTransaction`, and matches the decoded `order_id` for this maker. If decoding fails, it falls back to a unique match on side and price. If two orders share a side and price, the fill is logged and not guessed. A wrong guess would corrupt every strategy's inventory accounting.

**Stream gaps are reconciled.** After any maker-stream reconnect, recent fills are replayed from `GetFills`. Each fill is counted once by its key (`signature:side:price:size`), whether it arrives from the stream or from the replay.

**Orders expire if the bot dies.** Flint documents no dead-man switch. Every order carries `expire_slot` (about one hour ahead by default), so the quotes of a crashed bot stop matching on their own. An expired order still occupies its slot until cancelled, so the connector cancels it, and every start begins with `cancel_all` on the markets it trades.

**Available balance is computed locally.** Flint checks budgets at swap time and does not reserve funds for resting quotes. The connector reserves them itself, as a centralized exchange would, so strategies cannot over-commit inventory. It warns when `soft_max_balance` is 0, because Flint then never fills bids.

## Layout

```
connector/flint/
  flint_exchange.py                      ExchangePyBase subclass: the Hummingbot-facing connector
  flint_quoting.py                       OrderOp/OpBatcher, and SdkQuotingBackend (the only SDK-dependent code)
  flint_fill_attribution.py              fill -> order matching
  flint_api_order_book_data_source.py    L2 book and trades over gRPC
  flint_api_user_stream_data_source.py   maker fills and balances over gRPC
  flint_grpc.py, flint_markets.py, flint_order_ids.py, flint_constants.py, flint_utils.py
  proto/                                 stubs generated from https://docs.flintlabs.dev/api.proto
tests/                                   unit, connector-level, and opt-in live tests
scripts/                                 install, proto regeneration, live demos
NOTES.md                                 findings about Flint's API from building this
```

## Develop

```bash
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python -r requirements-dev.txt
scripts/install_into_hummingbot.sh .venv/bin/python

.venv/bin/python -m pytest tests -q                          # offline tests
FLINT_LIVE=1 .venv/bin/python -m pytest tests/test_live.py   # read-only mainnet checks
.venv/bin/python scripts/flint_tui.py                        # start screen: pick market making, make + hedge, or books
.venv/bin/python scripts/flint_tui.py --config demo/conf_pmm_flint.yml   # stock PMM -> this connector -> live Flint book
.venv/bin/python scripts/flint_tui.py --synthetic-taker 15   # same, plus a labelled synthetic taker to exercise fills
.venv/bin/python scripts/flint_tui.py --view books           # several Flint books, spreads, empty-book time, trades
.venv/bin/python scripts/watch_flint.py                      # live top of book, plain output
.venv/bin/python scripts/flint_tui.py --view xemm --synthetic-taker 15   # make on Flint, hedge on Gate.io
.venv/bin/python scripts/flint_tui.py --config demo/conf_pmm_binance.yml # shows the two lines to change
.venv/bin/python scripts/verify_strategies.py                # PMM, Avellaneda and XEMM, with a summary each
.venv/bin/python scripts/make_video.py                       # renders media/flint_hummingbot_demo.mp4
.venv/bin/python scripts/paper_pmm_flint.py --seconds 120    # stock PMM in Hummingbot's own paper mode
```

## Trading for real

1. Onboard with Flint to get a `maker_id`. Add a hot quoter key under your admin key, enable the markets, set caps on both sides, and deposit funds. Deposits and caps need the admin key and cannot be done by the bot.
2. Install the SDK from Flint's maker index, using the token in the dashboard's Developer tab:
   `pip install --index-url "https://__token__:${PYPI_MAKER_TOKEN}@pypi.xantasoft.com/simple/" "flint-api-client[quic]"`
3. In Hummingbot, run `connect flint` (or `connect flint_devnet`). Enter the quoter keypair path, the `maker_id` and the program id to pin.
4. Start with small sizes on devnet. The first run checks the parts marked UNVERIFIED in `flint_quoting.py`.
