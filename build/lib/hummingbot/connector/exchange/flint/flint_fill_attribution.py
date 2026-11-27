"""Attributing Flint maker fills to Hummingbot orders.

Flint's MakerFillEvent has no order id. It does carry the settlement
transaction's signature, and MakerService.GetDecodedTransaction returns that
transaction's decoded program events, each with an optional `order_id` and the
`maker_id` whose liquidity it concerns. That is the exact path.

If decoding fails or yields no usable order id, we fall back to matching on
(pair, maker side, price) against our open orders, oldest first. The fallback
is only used when exactly one open order is at that price on that side; any
ambiguity is reported instead of guessed, because a wrong attribution corrupts
inventory accounting in every strategy downstream.
"""
from dataclasses import dataclass
from decimal import Decimal
from typing import Dict, Iterable, List, Optional, Sequence

from hummingbot.core.data_type.common import TradeType


@dataclass(frozen=True)
class OpenOrderView:
    client_order_id: str
    exchange_order_id: str
    trading_pair: str
    trade_type: TradeType
    price: Decimal
    remaining: Decimal
    creation_timestamp: float


@dataclass(frozen=True)
class DecodedMakerEvent:
    maker_id: Optional[int]
    order_id: Optional[str]
    price: Optional[Decimal]
    size: Optional[Decimal]


@dataclass(frozen=True)
class Attribution:
    client_order_id: Optional[str]
    method: str  # "decoded" | "price_match" | "unattributed"
    reason: str = ""


def normalize_order_id(raw: str) -> str:
    """The proto describes DecodedEvent.order_id as "formatted". We accept a
    plain integer, a 0x-hex integer, or "<anything>:<int>" / "<anything>#<int>"
    and reduce each to its decimal string, which is how we store ids."""
    raw = raw.strip()
    for sep in (":", "#", "/"):
        if sep in raw:
            raw = raw.rsplit(sep, 1)[1]
    try:
        return str(int(raw, 16)) if raw.lower().startswith("0x") else str(int(raw))
    except ValueError:
        return raw


def attribute_fill(
    *,
    trading_pair: str,
    maker_side: TradeType,
    price: Decimal,
    maker_id: int,
    decoded: Sequence[DecodedMakerEvent],
    open_orders: Iterable[OpenOrderView],
    price_tolerance: Decimal = Decimal("1e-9"),
) -> Attribution:
    candidates = [o for o in open_orders if o.trading_pair == trading_pair and o.trade_type == maker_side]
    by_exchange_id: Dict[str, OpenOrderView] = {o.exchange_order_id: o for o in candidates}

    decoded_ids = [normalize_order_id(e.order_id) for e in decoded
                   if e.order_id and (e.maker_id is None or e.maker_id == maker_id)]
    for oid in decoded_ids:
        if oid in by_exchange_id:
            return Attribution(by_exchange_id[oid].client_order_id, "decoded")

    at_price: List[OpenOrderView] = [o for o in candidates if abs(o.price - price) <= price_tolerance]
    if len(at_price) == 1:
        return Attribution(at_price[0].client_order_id, "price_match")
    if not at_price:
        reason = "no open order at this side/price"
    else:
        reason = f"{len(at_price)} open orders at this side/price"
    if decoded_ids:
        reason += f"; decoded order ids {decoded_ids} are not tracked"
    return Attribution(None, "unattributed", reason)
