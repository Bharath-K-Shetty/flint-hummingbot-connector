"""Market catalog: Flint ListPairs -> Hummingbot trading pairs and trading rules."""
from dataclasses import dataclass
from decimal import Decimal
from typing import Dict, Iterable, List, Optional

from hummingbot.connector.exchange.flint import flint_constants as CONSTANTS
from hummingbot.connector.exchange.flint.proto import flint_api_pb2 as pb
from hummingbot.connector.trading_rule import TradingRule
from hummingbot.connector.utils import combine_to_hb_trading_pair


def to_decimal(value: Optional[pb.Decimal]) -> Optional[Decimal]:
    if value is None or value.value == "":
        return None
    return Decimal(value.value)


@dataclass(frozen=True)
class SpotInfo:
    spot_id: int
    name: str
    mint: str
    decimals: int
    atoms_per_lot: int

    @property
    def lot_size(self) -> Decimal:
        """Smallest tradable size, in token units."""
        return Decimal(self.atoms_per_lot).scaleb(-self.decimals)


@dataclass(frozen=True)
class FlintMarket:
    label: str               # Flint name, e.g. "WSOL/USDC"
    trading_pair: str        # Hummingbot name, e.g. "WSOL-USDC"
    base: SpotInfo
    quote: SpotInfo
    fee_hbps: int
    last_price: Optional[Decimal]
    pair_proto: pb.Pair

    @property
    def taker_fee(self) -> Decimal:
        return Decimal(self.fee_hbps) / Decimal(CONSTANTS.FEE_HBPS_DENOMINATOR)

    @property
    def is_quoteable(self) -> bool:
        """Makers quote spots against the global quote (spot 0, USDC). Cross pairs
        such as SOL/ETH are virtual joins of two USDC books and cannot be quoted
        directly."""
        return self.quote.spot_id == 0

    def trading_rule(self) -> TradingRule:
        lot = self.base.lot_size
        return TradingRule(
            trading_pair=self.trading_pair,
            min_order_size=lot,
            min_base_amount_increment=lot,
            # Flint documents no price tick. Prices are lowered to on-chain
            # "oracle units" by the SDK, whose scale is not published. We use
            # a fine increment and let the SDK round; see NOTES.md.
            min_price_increment=Decimal("1e-9"),
            min_quote_amount_increment=self.quote.lot_size,
            min_notional_size=Decimal("0"),
        )


def _spot(meta: pb.SpotMetadata) -> SpotInfo:
    return SpotInfo(
        spot_id=meta.id.id,
        name=meta.name,
        mint=meta.mint,
        decimals=meta.decimals,
        atoms_per_lot=meta.atoms_per_lot,
    )


def hb_symbol(name: str) -> str:
    # Hummingbot splits pairs on "-", so a token name containing one would break
    # split_hb_trading_pair. Replace defensively.
    return name.replace("-", "_").upper()


def parse_markets(pairs: Iterable[pb.ListedPair]) -> List[FlintMarket]:
    markets = []
    for listed in pairs:
        base, quote = _spot(listed.base), _spot(listed.quote)
        label = listed.pair.label or f"{listed.pair.base}/{listed.pair.quote}"
        markets.append(FlintMarket(
            label=label,
            trading_pair=combine_to_hb_trading_pair(hb_symbol(base.name), hb_symbol(quote.name)),
            base=base,
            quote=quote,
            fee_hbps=listed.fee_hbps,
            last_price=to_decimal(listed.last_price) if listed.HasField("last_price") else None,
            pair_proto=listed.pair,
        ))
    return markets


class MarketCatalog:
    def __init__(self, markets: Iterable[FlintMarket] = ()):
        self.replace(markets)

    def replace(self, markets: Iterable[FlintMarket]):
        markets = list(markets)
        self.by_pair: Dict[str, FlintMarket] = {m.trading_pair: m for m in markets}
        self.by_label: Dict[str, FlintMarket] = {m.label: m for m in markets}
        self.spot_names: Dict[int, str] = {}
        for m in markets:
            self.spot_names[m.base.spot_id] = hb_symbol(m.base.name)
            self.spot_names[m.quote.spot_id] = hb_symbol(m.quote.name)

    def __len__(self):
        return len(self.by_pair)

    def market(self, trading_pair: str) -> FlintMarket:
        try:
            return self.by_pair[trading_pair]
        except KeyError:
            raise ValueError(f"{trading_pair} is not a Flint market") from None

    def market_for_pair_proto(self, pair: pb.Pair) -> Optional[FlintMarket]:
        if pair.label in self.by_label:
            return self.by_label[pair.label]
        for m in self.by_pair.values():
            if m.base.spot_id == pair.base_id and m.quote.spot_id == pair.quote_id:
                return m
        return None
