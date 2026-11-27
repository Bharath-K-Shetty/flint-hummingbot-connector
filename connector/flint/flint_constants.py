"""Constants for the Flint connector.

Endpoints, limits and protocol rules come from Flint's maker docs
(https://flint-maker-docs-mainnet.pages.dev) and the published proto
(https://docs.flintlabs.dev/api.proto).
"""
from hummingbot.core.api_throttler.data_types import LinkedLimitWeightPair, RateLimit

DEFAULT_DOMAIN = "flint"
DEVNET_DOMAIN = "flint_devnet"

# gRPC targets (TLS on 443). The public listener serves market data; the authed
# listener serves MakerService / TxService and needs a bearer session token.
PUBLIC_GRPC_TARGET = {
    DEFAULT_DOMAIN: "mainnet.api.flint.trade:443",
    DEVNET_DOMAIN: "devnet.api.flint.trade:443",
}
AUTHED_GRPC_TARGET = {
    DEFAULT_DOMAIN: "mainnet.makerapi.flint.trade:443",
    DEVNET_DOMAIN: "devnet.makerapi.flint.trade:443",
}
SDK_NETWORK = {DEFAULT_DOMAIN: "mainnet", DEVNET_DOMAIN: "devnet"}

# Hummingbot uses BASE-QUOTE; Flint labels pairs BASE/QUOTE.
FLINT_PAIR_SEPARATOR = "/"

# --- Rate limits (docs: /overview/errors, "Rate limits") -------------------
# Unary reads: 50 req/s. Transactions: 10 tx/s AND 300 tx/min. Streams: 100
# concurrent (streams hold a slot, they are not charged per message).
UNARY_LIMIT_ID = "flint_unary"
TX_LIMIT_ID = "flint_tx"
TX_MINUTE_LIMIT_ID = "flint_tx_minute"

RATE_LIMITS = [
    RateLimit(limit_id=UNARY_LIMIT_ID, limit=50, time_interval=1),
    RateLimit(limit_id=TX_MINUTE_LIMIT_ID, limit=300, time_interval=60),
    RateLimit(
        limit_id=TX_LIMIT_ID,
        limit=10,
        time_interval=1,
        linked_limits=[LinkedLimitWeightPair(TX_MINUTE_LIMIT_ID)],
    ),
]

# --- Quoting -----------------------------------------------------------------
# Flint's OrderList model is the one that matches Hummingbot's discrete limit
# orders. Ops queued within this window are coalesced into one transaction,
# because each transaction costs a TX_LIMIT slot and Hummingbot strategies tend
# to cancel and place several orders in the same tick.
BATCH_WINDOW_SECONDS = 0.025
MAX_OPS_PER_TX = 12

# How long to wait for a committed transaction to land before treating the
# outcome as unknown.
LANDED_TIMEOUT_SECONDS = 20.0

# Orders carry an absolute expire_slot so that a crashed bot's quotes stop
# matching on their own (Flint documents no dead-man switch). ~400ms slots, so
# 9000 slots is roughly one hour. The connector refreshes nothing on its own;
# strategies that keep orders longer than this will see them expire and should
# re-quote, which every Hummingbot market-making strategy already does.
DEFAULT_ORDER_TTL_SLOTS = 9_000

# Fees: ListPairs reports the taker fee as fee_hbps (hundredths of a basis
# point, 1_000_000 == 100%). The docs do not state a maker fee; we assume zero.
FEE_HBPS_DENOMINATOR = 1_000_000

# Side strings used by the Python SDK's OrderList builder.
SDK_BUY = "buy"
SDK_SELL = "sell"

# Health states from MarketDataService.Subscribe StatusEvent.
HEALTH_HALTED = "HEALTH_STATE_HALTED"

# Reconnect backoff for gRPC streams.
STREAM_RECONNECT_MIN_SECONDS = 0.5
STREAM_RECONNECT_MAX_SECONDS = 15.0

ORDER_NOT_FOUND_MESSAGE = "Flint order not found"
