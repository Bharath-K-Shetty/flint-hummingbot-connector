# Notes on Flint's maker API

These are things I ran into while building the Hummingbot connector, with what I observed and the workaround I used. Observations come from Flint's public mainnet API on 2026-11-27, the maker docs, and `api.proto` as published that day.

## 1. The published proto bundle does not compile

`https://docs.flintlabs.dev/api.proto` declares three `MakerService` RPCs whose request and response messages are not in the bundle: `GetMakerSpec`, `PreviewMakerSpec` and `PreviewMakerTransfer`. `protoc` stops with `"GetMakerSpecRequest" is not defined` and five similar errors.

*Workaround:* `scripts/gen_proto.sh` removes those three RPCs before generating stubs.
*Suggestion:* add a CI step that runs `protoc` on the bundle.

## 2. Maker fills carry no order id

`MakerFillEvent` has a pair, side, price, size and signature, but no `client_order_id`. Any client that tracks individual orders (Hummingbot, or a CEX-style OMS) has to work out which order filled.

*Workaround:* call `GetDecodedTransaction(signature)` and match the decoded `order_id` for this maker. If that fails, fall back to a unique match on side and price, and refuse to guess when it is ambiguous. This costs one extra RPC per fill, and the format of `order_id` is only described as "formatted".
*Suggestion:* add `client_order_id` (and the filled order's remaining size) to `MakerFillEvent`.

## 3. A maker cannot see when an order stops resting

A maker has no stream or query for its own order state:

- An OrderList order that reaches `expire_slot` stops matching but keeps its slot, and no event says so.
- A post-only order that crosses is cancelled later by the permissionless `CrossOrCancelMaker`. It appears as `DECODED_EVENT_KIND_CROSS_CANCEL` in decoded transactions, but nothing pushes it to the maker.
- There is no `GetOpenOrders`. `SubscribeQuotes` returns `payload_json`, whose structure is not specified.

*Workaround:* expiry is tracked locally from the current slot. Cross-cancels are not detected: the connector will think such an order still rests until its own cancel or expiry.
*Suggestion:* a maker-scoped order event stream (placed, cancelled, expired, cross-cancelled, filled), or a `GetOpenOrders` RPC.

## 4. Thin books go fully empty for short periods

I recorded 2 minutes of the L2 stream for 6 USDC markets:

| Market | Time with an empty bid or ask side | Episodes |
|---|---|---|
| RENDER/USDC | 19.6% | 29 |
| WIF/USDC | 10.1% | 13 |
| EURC, GRASS, USDE, USDT /USDC | 0% | 0 |

On RENDER and WIF, every level on both sides is removed at once and comes back about 1 s later, which fits staleness expiry on a single maker's ladder. In those windows, Hummingbot's stock `pure_market_making` strategy and its paper exchange raise `decimal.InvalidOperation` (a NaN mid price) on that tick. Any maker reading Flint's book to price its quotes sees the same gaps.

*Workaround:* none in the connector. It reports the book truthfully, because hiding a real gap from a maker's pricing would be worse.
*Suggestion:* a flag or reason on deltas that remove a level because of staleness, so clients can tell "liquidity left" from "quote refreshing".

## 5. Thin taker flow limits which strategies can run

In a 150 s sample, `MarketDataService.SubscribeFills` reported 7 public trades across all Flint markets, the largest about $96. Two consequences for makers:

- Hummingbot's `avellaneda_market_making` never quotes. Its trading-intensity estimate is built from public trades and never fills its buffer.
- Stock `cross_exchange_market_making` raises `UnboundLocalError: price_above_bid` whenever the maker book has no bids (a Hummingbot bug that thin books expose; the strategy recovers next tick).

## 6. Smaller gaps

- **Price tick.** No minimum price increment is documented. Prices are lowered to "oracle units" by the SDK, and that scale is not published. The connector uses 1e-9 and lets the SDK round.
- **Side strings.** The Python examples use `"buy"` in `submit(...)` and `"bid"` in `cancel_by_id(...)`.
- **`expire_slot` in Python.** The docs say OrderList orders take an absolute `expire_slot`, but the keyword isn't shown in the Python SDK docs. The connector inspects the SDK signature before passing it.
- **`update_id` gaps.** L2 `metadata.update_id` strictly increases per pair, but it skips values (for example …188 → …190). It would help to document whether a gap means a missed delta.
- **Devnet.** `devnet.api.flint.trade:443` timed out from my network on 2026-11-27, while mainnet answered at once.
- **DNS from gRPC.** gRPC's bundled c-ares resolver intermittently failed to resolve `mainnet.api.flint.trade` on macOS while the OS resolver worked. The connector defaults `GRPC_DNS_RESOLVER=native`.
- **Cancel-on-disconnect.** There is no session-scoped dead-man switch. Per-order `expire_slot` covers part of the need, but an expired order still holds its slot until it is cancelled.

## What would let a third party finish this without Flint's help

A devnet `maker_id` with small caps, plus access to the SDK index. Everything except the SDK calls in `SdkQuotingBackend` is already tested.
