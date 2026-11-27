from google.protobuf.internal import containers as _containers
from google.protobuf.internal import enum_type_wrapper as _enum_type_wrapper
from google.protobuf import descriptor as _descriptor
from google.protobuf import message as _message
from typing import ClassVar as _ClassVar, Iterable as _Iterable, Mapping as _Mapping, Optional as _Optional, Union as _Union

DESCRIPTOR: _descriptor.FileDescriptor

class FeedLevel(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    FEED_LEVEL_UNSPECIFIED: _ClassVar[FeedLevel]
    FEED_LEVEL_L1: _ClassVar[FeedLevel]
    FEED_LEVEL_L2: _ClassVar[FeedLevel]
    FEED_LEVEL_L3: _ClassVar[FeedLevel]

class Side(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    SIDE_UNSPECIFIED: _ClassVar[Side]
    SIDE_BUY: _ClassVar[Side]
    SIDE_SELL: _ClassVar[Side]

class HealthState(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    HEALTH_STATE_UNSPECIFIED: _ClassVar[HealthState]
    HEALTH_STATE_HEALTHY: _ClassVar[HealthState]
    HEALTH_STATE_DEGRADED: _ClassVar[HealthState]
    HEALTH_STATE_HALTED: _ClassVar[HealthState]

class MakerActivityType(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    MAKER_ACTIVITY_TYPE_UNSPECIFIED: _ClassVar[MakerActivityType]
    MAKER_ACTIVITY_TYPE_DEPOSIT_WITHDRAW: _ClassVar[MakerActivityType]
    MAKER_ACTIVITY_TYPE_ADD_MARKET: _ClassVar[MakerActivityType]
    MAKER_ACTIVITY_TYPE_MANAGE_MAKER: _ClassVar[MakerActivityType]
    MAKER_ACTIVITY_TYPE_SET_CROSS_SPREAD: _ClassVar[MakerActivityType]
    MAKER_ACTIVITY_TYPE_SET_QUOTING_PARAMS: _ClassVar[MakerActivityType]

class StatsWindow(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    STATS_WINDOW_UNSPECIFIED: _ClassVar[StatsWindow]
    STATS_WINDOW_1H: _ClassVar[StatsWindow]
    STATS_WINDOW_24H: _ClassVar[StatsWindow]
    STATS_WINDOW_30D: _ClassVar[StatsWindow]

class MarkoutHorizon(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    MARKOUT_HORIZON_UNSPECIFIED: _ClassVar[MarkoutHorizon]
    MARKOUT_HORIZON_SEC_0: _ClassVar[MarkoutHorizon]
    MARKOUT_HORIZON_SEC_1: _ClassVar[MarkoutHorizon]
    MARKOUT_HORIZON_SEC_5: _ClassVar[MarkoutHorizon]
    MARKOUT_HORIZON_SEC_15: _ClassVar[MarkoutHorizon]
    MARKOUT_HORIZON_SEC_30: _ClassVar[MarkoutHorizon]

class MakerFillOrder(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    MAKER_FILL_ORDER_UNSPECIFIED: _ClassVar[MakerFillOrder]
    MAKER_FILL_ORDER_TIME_DESC: _ClassVar[MakerFillOrder]
    MAKER_FILL_ORDER_ABS_MARKOUT_DESC: _ClassVar[MakerFillOrder]

class TransactionStatus(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    TRANSACTION_STATUS_UNSPECIFIED: _ClassVar[TransactionStatus]
    TRANSACTION_STATUS_CONFIRMED: _ClassVar[TransactionStatus]
    TRANSACTION_STATUS_FAILED: _ClassVar[TransactionStatus]

class DecodedEventKind(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    DECODED_EVENT_KIND_UNSPECIFIED: _ClassVar[DecodedEventKind]
    DECODED_EVENT_KIND_MATCH: _ClassVar[DecodedEventKind]
    DECODED_EVENT_KIND_TRADE_SETTLEMENT: _ClassVar[DecodedEventKind]
    DECODED_EVENT_KIND_CREATE_SPOT: _ClassVar[DecodedEventKind]
    DECODED_EVENT_KIND_CREATE_MAKER: _ClassVar[DecodedEventKind]
    DECODED_EVENT_KIND_ADD_MICRO_BOOK: _ClassVar[DecodedEventKind]
    DECODED_EVENT_KIND_DEPOSIT_WITHDRAW: _ClassVar[DecodedEventKind]
    DECODED_EVENT_KIND_CREATE_GLOBAL_ADMIN: _ClassVar[DecodedEventKind]
    DECODED_EVENT_KIND_SWAP: _ClassVar[DecodedEventKind]
    DECODED_EVENT_KIND_CROSS_CANCEL: _ClassVar[DecodedEventKind]
    DECODED_EVENT_KIND_CROSS_FILL: _ClassVar[DecodedEventKind]
    DECODED_EVENT_KIND_WITHDRAW_FEES: _ClassVar[DecodedEventKind]
    DECODED_EVENT_KIND_SET_GLOBAL_ADMIN: _ClassVar[DecodedEventKind]
    DECODED_EVENT_KIND_MANAGE_MAKER: _ClassVar[DecodedEventKind]
    DECODED_EVENT_KIND_CROSS_SPREAD_UPDATE: _ClassVar[DecodedEventKind]
    DECODED_EVENT_KIND_QUOTING_PARAMS_UPDATE: _ClassVar[DecodedEventKind]

class CandleInterval(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    CANDLE_INTERVAL_UNSPECIFIED: _ClassVar[CandleInterval]
    CANDLE_INTERVAL_1M: _ClassVar[CandleInterval]
    CANDLE_INTERVAL_5M: _ClassVar[CandleInterval]
    CANDLE_INTERVAL_15M: _ClassVar[CandleInterval]
    CANDLE_INTERVAL_30M: _ClassVar[CandleInterval]
    CANDLE_INTERVAL_1H: _ClassVar[CandleInterval]
    CANDLE_INTERVAL_4H: _ClassVar[CandleInterval]
    CANDLE_INTERVAL_1D: _ClassVar[CandleInterval]

class QuoteUpdateKind(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    QUOTE_UPDATE_KIND_UNSPECIFIED: _ClassVar[QuoteUpdateKind]
    QUOTE_UPDATE_KIND_ORDERLIST: _ClassVar[QuoteUpdateKind]
    QUOTE_UPDATE_KIND_ORACLE_OFFSET: _ClassVar[QuoteUpdateKind]
    QUOTE_UPDATE_KIND_LINEAR_DISTRIBUTION: _ClassVar[QuoteUpdateKind]
    QUOTE_UPDATE_KIND_ORACLE_FAIR: _ClassVar[QuoteUpdateKind]
    QUOTE_UPDATE_KIND_LINEAR_FAIR: _ClassVar[QuoteUpdateKind]
FEED_LEVEL_UNSPECIFIED: FeedLevel
FEED_LEVEL_L1: FeedLevel
FEED_LEVEL_L2: FeedLevel
FEED_LEVEL_L3: FeedLevel
SIDE_UNSPECIFIED: Side
SIDE_BUY: Side
SIDE_SELL: Side
HEALTH_STATE_UNSPECIFIED: HealthState
HEALTH_STATE_HEALTHY: HealthState
HEALTH_STATE_DEGRADED: HealthState
HEALTH_STATE_HALTED: HealthState
MAKER_ACTIVITY_TYPE_UNSPECIFIED: MakerActivityType
MAKER_ACTIVITY_TYPE_DEPOSIT_WITHDRAW: MakerActivityType
MAKER_ACTIVITY_TYPE_ADD_MARKET: MakerActivityType
MAKER_ACTIVITY_TYPE_MANAGE_MAKER: MakerActivityType
MAKER_ACTIVITY_TYPE_SET_CROSS_SPREAD: MakerActivityType
MAKER_ACTIVITY_TYPE_SET_QUOTING_PARAMS: MakerActivityType
STATS_WINDOW_UNSPECIFIED: StatsWindow
STATS_WINDOW_1H: StatsWindow
STATS_WINDOW_24H: StatsWindow
STATS_WINDOW_30D: StatsWindow
MARKOUT_HORIZON_UNSPECIFIED: MarkoutHorizon
MARKOUT_HORIZON_SEC_0: MarkoutHorizon
MARKOUT_HORIZON_SEC_1: MarkoutHorizon
MARKOUT_HORIZON_SEC_5: MarkoutHorizon
MARKOUT_HORIZON_SEC_15: MarkoutHorizon
MARKOUT_HORIZON_SEC_30: MarkoutHorizon
MAKER_FILL_ORDER_UNSPECIFIED: MakerFillOrder
MAKER_FILL_ORDER_TIME_DESC: MakerFillOrder
MAKER_FILL_ORDER_ABS_MARKOUT_DESC: MakerFillOrder
TRANSACTION_STATUS_UNSPECIFIED: TransactionStatus
TRANSACTION_STATUS_CONFIRMED: TransactionStatus
TRANSACTION_STATUS_FAILED: TransactionStatus
DECODED_EVENT_KIND_UNSPECIFIED: DecodedEventKind
DECODED_EVENT_KIND_MATCH: DecodedEventKind
DECODED_EVENT_KIND_TRADE_SETTLEMENT: DecodedEventKind
DECODED_EVENT_KIND_CREATE_SPOT: DecodedEventKind
DECODED_EVENT_KIND_CREATE_MAKER: DecodedEventKind
DECODED_EVENT_KIND_ADD_MICRO_BOOK: DecodedEventKind
DECODED_EVENT_KIND_DEPOSIT_WITHDRAW: DecodedEventKind
DECODED_EVENT_KIND_CREATE_GLOBAL_ADMIN: DecodedEventKind
DECODED_EVENT_KIND_SWAP: DecodedEventKind
DECODED_EVENT_KIND_CROSS_CANCEL: DecodedEventKind
DECODED_EVENT_KIND_CROSS_FILL: DecodedEventKind
DECODED_EVENT_KIND_WITHDRAW_FEES: DecodedEventKind
DECODED_EVENT_KIND_SET_GLOBAL_ADMIN: DecodedEventKind
DECODED_EVENT_KIND_MANAGE_MAKER: DecodedEventKind
DECODED_EVENT_KIND_CROSS_SPREAD_UPDATE: DecodedEventKind
DECODED_EVENT_KIND_QUOTING_PARAMS_UPDATE: DecodedEventKind
CANDLE_INTERVAL_UNSPECIFIED: CandleInterval
CANDLE_INTERVAL_1M: CandleInterval
CANDLE_INTERVAL_5M: CandleInterval
CANDLE_INTERVAL_15M: CandleInterval
CANDLE_INTERVAL_30M: CandleInterval
CANDLE_INTERVAL_1H: CandleInterval
CANDLE_INTERVAL_4H: CandleInterval
CANDLE_INTERVAL_1D: CandleInterval
QUOTE_UPDATE_KIND_UNSPECIFIED: QuoteUpdateKind
QUOTE_UPDATE_KIND_ORDERLIST: QuoteUpdateKind
QUOTE_UPDATE_KIND_ORACLE_OFFSET: QuoteUpdateKind
QUOTE_UPDATE_KIND_LINEAR_DISTRIBUTION: QuoteUpdateKind
QUOTE_UPDATE_KIND_ORACLE_FAIR: QuoteUpdateKind
QUOTE_UPDATE_KIND_LINEAR_FAIR: QuoteUpdateKind

class SpotId(_message.Message):
    __slots__ = ("id",)
    ID_FIELD_NUMBER: _ClassVar[int]
    id: int
    def __init__(self, id: _Optional[int] = ...) -> None: ...

class MakerId(_message.Message):
    __slots__ = ("id",)
    ID_FIELD_NUMBER: _ClassVar[int]
    id: int
    def __init__(self, id: _Optional[int] = ...) -> None: ...

class Pair(_message.Message):
    __slots__ = ("base_id", "base", "quote_id", "quote", "label")
    BASE_ID_FIELD_NUMBER: _ClassVar[int]
    BASE_FIELD_NUMBER: _ClassVar[int]
    QUOTE_ID_FIELD_NUMBER: _ClassVar[int]
    QUOTE_FIELD_NUMBER: _ClassVar[int]
    LABEL_FIELD_NUMBER: _ClassVar[int]
    base_id: int
    base: str
    quote_id: int
    quote: str
    label: str
    def __init__(self, base_id: _Optional[int] = ..., base: _Optional[str] = ..., quote_id: _Optional[int] = ..., quote: _Optional[str] = ..., label: _Optional[str] = ...) -> None: ...

class Blockhash(_message.Message):
    __slots__ = ("hash",)
    HASH_FIELD_NUMBER: _ClassVar[int]
    hash: bytes
    def __init__(self, hash: _Optional[bytes] = ...) -> None: ...

class Decimal(_message.Message):
    __slots__ = ("value",)
    VALUE_FIELD_NUMBER: _ClassVar[int]
    value: str
    def __init__(self, value: _Optional[str] = ...) -> None: ...

class Timestamp(_message.Message):
    __slots__ = ("micros",)
    MICROS_FIELD_NUMBER: _ClassVar[int]
    micros: int
    def __init__(self, micros: _Optional[int] = ...) -> None: ...

class L2Level(_message.Message):
    __slots__ = ("price", "size")
    PRICE_FIELD_NUMBER: _ClassVar[int]
    SIZE_FIELD_NUMBER: _ClassVar[int]
    price: Decimal
    size: Decimal
    def __init__(self, price: _Optional[_Union[Decimal, _Mapping]] = ..., size: _Optional[_Union[Decimal, _Mapping]] = ...) -> None: ...

class L3Entry(_message.Message):
    __slots__ = ("maker_id", "price", "size")
    MAKER_ID_FIELD_NUMBER: _ClassVar[int]
    PRICE_FIELD_NUMBER: _ClassVar[int]
    SIZE_FIELD_NUMBER: _ClassVar[int]
    maker_id: MakerId
    price: Decimal
    size: Decimal
    def __init__(self, maker_id: _Optional[_Union[MakerId, _Mapping]] = ..., price: _Optional[_Union[Decimal, _Mapping]] = ..., size: _Optional[_Union[Decimal, _Mapping]] = ...) -> None: ...

class PairSubscription(_message.Message):
    __slots__ = ("pair", "level", "snapshot_only")
    PAIR_FIELD_NUMBER: _ClassVar[int]
    LEVEL_FIELD_NUMBER: _ClassVar[int]
    SNAPSHOT_ONLY_FIELD_NUMBER: _ClassVar[int]
    pair: Pair
    level: FeedLevel
    snapshot_only: bool
    def __init__(self, pair: _Optional[_Union[Pair, _Mapping]] = ..., level: _Optional[_Union[FeedLevel, str]] = ..., snapshot_only: bool = ...) -> None: ...

class PairMetadata(_message.Message):
    __slots__ = ("slot", "ts", "update_id")
    SLOT_FIELD_NUMBER: _ClassVar[int]
    TS_FIELD_NUMBER: _ClassVar[int]
    UPDATE_ID_FIELD_NUMBER: _ClassVar[int]
    slot: int
    ts: Timestamp
    update_id: int
    def __init__(self, slot: _Optional[int] = ..., ts: _Optional[_Union[Timestamp, _Mapping]] = ..., update_id: _Optional[int] = ...) -> None: ...

class SpotMetadata(_message.Message):
    __slots__ = ("id", "name", "mint", "program_id", "decimals", "atoms_per_lot", "token_program", "icon")
    ID_FIELD_NUMBER: _ClassVar[int]
    NAME_FIELD_NUMBER: _ClassVar[int]
    MINT_FIELD_NUMBER: _ClassVar[int]
    PROGRAM_ID_FIELD_NUMBER: _ClassVar[int]
    DECIMALS_FIELD_NUMBER: _ClassVar[int]
    ATOMS_PER_LOT_FIELD_NUMBER: _ClassVar[int]
    TOKEN_PROGRAM_FIELD_NUMBER: _ClassVar[int]
    ICON_FIELD_NUMBER: _ClassVar[int]
    id: SpotId
    name: str
    mint: str
    program_id: str
    decimals: int
    atoms_per_lot: int
    token_program: str
    icon: str
    def __init__(self, id: _Optional[_Union[SpotId, _Mapping]] = ..., name: _Optional[str] = ..., mint: _Optional[str] = ..., program_id: _Optional[str] = ..., decimals: _Optional[int] = ..., atoms_per_lot: _Optional[int] = ..., token_program: _Optional[str] = ..., icon: _Optional[str] = ...) -> None: ...

class LatLng(_message.Message):
    __slots__ = ("lat", "lng")
    LAT_FIELD_NUMBER: _ClassVar[int]
    LNG_FIELD_NUMBER: _ClassVar[int]
    lat: float
    lng: float
    def __init__(self, lat: _Optional[float] = ..., lng: _Optional[float] = ...) -> None: ...

class StatusEvent(_message.Message):
    __slots__ = ("state", "pair", "reason", "ts")
    STATE_FIELD_NUMBER: _ClassVar[int]
    PAIR_FIELD_NUMBER: _ClassVar[int]
    REASON_FIELD_NUMBER: _ClassVar[int]
    TS_FIELD_NUMBER: _ClassVar[int]
    state: HealthState
    pair: Pair
    reason: str
    ts: Timestamp
    def __init__(self, state: _Optional[_Union[HealthState, str]] = ..., pair: _Optional[_Union[Pair, _Mapping]] = ..., reason: _Optional[str] = ..., ts: _Optional[_Union[Timestamp, _Mapping]] = ...) -> None: ...

class ChallengeRequest(_message.Message):
    __slots__ = ("pubkey",)
    PUBKEY_FIELD_NUMBER: _ClassVar[int]
    pubkey: str
    def __init__(self, pubkey: _Optional[str] = ...) -> None: ...

class ChallengeResponse(_message.Message):
    __slots__ = ("nonce", "expires_at")
    NONCE_FIELD_NUMBER: _ClassVar[int]
    EXPIRES_AT_FIELD_NUMBER: _ClassVar[int]
    nonce: bytes
    expires_at: Timestamp
    def __init__(self, nonce: _Optional[bytes] = ..., expires_at: _Optional[_Union[Timestamp, _Mapping]] = ...) -> None: ...

class AuthenticateRequest(_message.Message):
    __slots__ = ("pubkey", "signature", "maker_id")
    PUBKEY_FIELD_NUMBER: _ClassVar[int]
    SIGNATURE_FIELD_NUMBER: _ClassVar[int]
    MAKER_ID_FIELD_NUMBER: _ClassVar[int]
    pubkey: str
    signature: str
    maker_id: MakerId
    def __init__(self, pubkey: _Optional[str] = ..., signature: _Optional[str] = ..., maker_id: _Optional[_Union[MakerId, _Mapping]] = ...) -> None: ...

class AuthenticateResponse(_message.Message):
    __slots__ = ("session_token", "maker_id", "expires_at")
    SESSION_TOKEN_FIELD_NUMBER: _ClassVar[int]
    MAKER_ID_FIELD_NUMBER: _ClassVar[int]
    EXPIRES_AT_FIELD_NUMBER: _ClassVar[int]
    session_token: str
    maker_id: MakerId
    expires_at: Timestamp
    def __init__(self, session_token: _Optional[str] = ..., maker_id: _Optional[_Union[MakerId, _Mapping]] = ..., expires_at: _Optional[_Union[Timestamp, _Mapping]] = ...) -> None: ...

class RevokeRequest(_message.Message):
    __slots__ = ("session_token",)
    SESSION_TOKEN_FIELD_NUMBER: _ClassVar[int]
    session_token: str
    def __init__(self, session_token: _Optional[str] = ...) -> None: ...

class RevokeResponse(_message.Message):
    __slots__ = ()
    def __init__(self) -> None: ...

class RequestLoginCodeRequest(_message.Message):
    __slots__ = ("email",)
    EMAIL_FIELD_NUMBER: _ClassVar[int]
    email: str
    def __init__(self, email: _Optional[str] = ...) -> None: ...

class RequestLoginCodeResponse(_message.Message):
    __slots__ = ()
    def __init__(self) -> None: ...

class VerifyLoginCodeRequest(_message.Message):
    __slots__ = ("email", "code")
    EMAIL_FIELD_NUMBER: _ClassVar[int]
    CODE_FIELD_NUMBER: _ClassVar[int]
    email: str
    code: str
    def __init__(self, email: _Optional[str] = ..., code: _Optional[str] = ...) -> None: ...

class VerifyLoginCodeResponse(_message.Message):
    __slots__ = ("session_token", "maker_id", "expires_at", "organization_name", "perp_maker_id")
    SESSION_TOKEN_FIELD_NUMBER: _ClassVar[int]
    MAKER_ID_FIELD_NUMBER: _ClassVar[int]
    EXPIRES_AT_FIELD_NUMBER: _ClassVar[int]
    ORGANIZATION_NAME_FIELD_NUMBER: _ClassVar[int]
    PERP_MAKER_ID_FIELD_NUMBER: _ClassVar[int]
    session_token: str
    maker_id: MakerId
    expires_at: Timestamp
    organization_name: str
    perp_maker_id: MakerId
    def __init__(self, session_token: _Optional[str] = ..., maker_id: _Optional[_Union[MakerId, _Mapping]] = ..., expires_at: _Optional[_Union[Timestamp, _Mapping]] = ..., organization_name: _Optional[str] = ..., perp_maker_id: _Optional[_Union[MakerId, _Mapping]] = ...) -> None: ...

class L1Event(_message.Message):
    __slots__ = ("pair", "metadata", "bid", "ask")
    PAIR_FIELD_NUMBER: _ClassVar[int]
    METADATA_FIELD_NUMBER: _ClassVar[int]
    BID_FIELD_NUMBER: _ClassVar[int]
    ASK_FIELD_NUMBER: _ClassVar[int]
    pair: Pair
    metadata: PairMetadata
    bid: L2Level
    ask: L2Level
    def __init__(self, pair: _Optional[_Union[Pair, _Mapping]] = ..., metadata: _Optional[_Union[PairMetadata, _Mapping]] = ..., bid: _Optional[_Union[L2Level, _Mapping]] = ..., ask: _Optional[_Union[L2Level, _Mapping]] = ...) -> None: ...

class L2SnapshotEvent(_message.Message):
    __slots__ = ("pair", "metadata", "bids", "asks")
    PAIR_FIELD_NUMBER: _ClassVar[int]
    METADATA_FIELD_NUMBER: _ClassVar[int]
    BIDS_FIELD_NUMBER: _ClassVar[int]
    ASKS_FIELD_NUMBER: _ClassVar[int]
    pair: Pair
    metadata: PairMetadata
    bids: _containers.RepeatedCompositeFieldContainer[L2Level]
    asks: _containers.RepeatedCompositeFieldContainer[L2Level]
    def __init__(self, pair: _Optional[_Union[Pair, _Mapping]] = ..., metadata: _Optional[_Union[PairMetadata, _Mapping]] = ..., bids: _Optional[_Iterable[_Union[L2Level, _Mapping]]] = ..., asks: _Optional[_Iterable[_Union[L2Level, _Mapping]]] = ...) -> None: ...

class L2UpdateEvent(_message.Message):
    __slots__ = ("pair", "metadata", "bids", "asks")
    PAIR_FIELD_NUMBER: _ClassVar[int]
    METADATA_FIELD_NUMBER: _ClassVar[int]
    BIDS_FIELD_NUMBER: _ClassVar[int]
    ASKS_FIELD_NUMBER: _ClassVar[int]
    pair: Pair
    metadata: PairMetadata
    bids: _containers.RepeatedCompositeFieldContainer[L2Level]
    asks: _containers.RepeatedCompositeFieldContainer[L2Level]
    def __init__(self, pair: _Optional[_Union[Pair, _Mapping]] = ..., metadata: _Optional[_Union[PairMetadata, _Mapping]] = ..., bids: _Optional[_Iterable[_Union[L2Level, _Mapping]]] = ..., asks: _Optional[_Iterable[_Union[L2Level, _Mapping]]] = ...) -> None: ...

class L3SnapshotEvent(_message.Message):
    __slots__ = ("pair", "metadata", "bids", "asks")
    PAIR_FIELD_NUMBER: _ClassVar[int]
    METADATA_FIELD_NUMBER: _ClassVar[int]
    BIDS_FIELD_NUMBER: _ClassVar[int]
    ASKS_FIELD_NUMBER: _ClassVar[int]
    pair: Pair
    metadata: PairMetadata
    bids: _containers.RepeatedCompositeFieldContainer[L3Entry]
    asks: _containers.RepeatedCompositeFieldContainer[L3Entry]
    def __init__(self, pair: _Optional[_Union[Pair, _Mapping]] = ..., metadata: _Optional[_Union[PairMetadata, _Mapping]] = ..., bids: _Optional[_Iterable[_Union[L3Entry, _Mapping]]] = ..., asks: _Optional[_Iterable[_Union[L3Entry, _Mapping]]] = ...) -> None: ...

class L3UpdateEvent(_message.Message):
    __slots__ = ("pair", "metadata", "bids", "asks")
    PAIR_FIELD_NUMBER: _ClassVar[int]
    METADATA_FIELD_NUMBER: _ClassVar[int]
    BIDS_FIELD_NUMBER: _ClassVar[int]
    ASKS_FIELD_NUMBER: _ClassVar[int]
    pair: Pair
    metadata: PairMetadata
    bids: _containers.RepeatedCompositeFieldContainer[L3Entry]
    asks: _containers.RepeatedCompositeFieldContainer[L3Entry]
    def __init__(self, pair: _Optional[_Union[Pair, _Mapping]] = ..., metadata: _Optional[_Union[PairMetadata, _Mapping]] = ..., bids: _Optional[_Iterable[_Union[L3Entry, _Mapping]]] = ..., asks: _Optional[_Iterable[_Union[L3Entry, _Mapping]]] = ...) -> None: ...

class MarketSnapshot(_message.Message):
    __slots__ = ("pair", "slot", "best_bid", "best_ask", "bid_depth_levels", "ask_depth_levels", "last_price")
    PAIR_FIELD_NUMBER: _ClassVar[int]
    SLOT_FIELD_NUMBER: _ClassVar[int]
    BEST_BID_FIELD_NUMBER: _ClassVar[int]
    BEST_ASK_FIELD_NUMBER: _ClassVar[int]
    BID_DEPTH_LEVELS_FIELD_NUMBER: _ClassVar[int]
    ASK_DEPTH_LEVELS_FIELD_NUMBER: _ClassVar[int]
    LAST_PRICE_FIELD_NUMBER: _ClassVar[int]
    pair: Pair
    slot: int
    best_bid: L2Level
    best_ask: L2Level
    bid_depth_levels: _containers.RepeatedCompositeFieldContainer[L2Level]
    ask_depth_levels: _containers.RepeatedCompositeFieldContainer[L2Level]
    last_price: Decimal
    def __init__(self, pair: _Optional[_Union[Pair, _Mapping]] = ..., slot: _Optional[int] = ..., best_bid: _Optional[_Union[L2Level, _Mapping]] = ..., best_ask: _Optional[_Union[L2Level, _Mapping]] = ..., bid_depth_levels: _Optional[_Iterable[_Union[L2Level, _Mapping]]] = ..., ask_depth_levels: _Optional[_Iterable[_Union[L2Level, _Mapping]]] = ..., last_price: _Optional[_Union[Decimal, _Mapping]] = ...) -> None: ...

class MarketsSnapshotEvent(_message.Message):
    __slots__ = ("slot", "ts", "markets")
    SLOT_FIELD_NUMBER: _ClassVar[int]
    TS_FIELD_NUMBER: _ClassVar[int]
    MARKETS_FIELD_NUMBER: _ClassVar[int]
    slot: int
    ts: Timestamp
    markets: _containers.RepeatedCompositeFieldContainer[MarketSnapshot]
    def __init__(self, slot: _Optional[int] = ..., ts: _Optional[_Union[Timestamp, _Mapping]] = ..., markets: _Optional[_Iterable[_Union[MarketSnapshot, _Mapping]]] = ...) -> None: ...

class FillEvent(_message.Message):
    __slots__ = ("pair", "side", "price", "size", "slot", "ts", "signature")
    PAIR_FIELD_NUMBER: _ClassVar[int]
    SIDE_FIELD_NUMBER: _ClassVar[int]
    PRICE_FIELD_NUMBER: _ClassVar[int]
    SIZE_FIELD_NUMBER: _ClassVar[int]
    SLOT_FIELD_NUMBER: _ClassVar[int]
    TS_FIELD_NUMBER: _ClassVar[int]
    SIGNATURE_FIELD_NUMBER: _ClassVar[int]
    pair: Pair
    side: Side
    price: Decimal
    size: Decimal
    slot: int
    ts: Timestamp
    signature: str
    def __init__(self, pair: _Optional[_Union[Pair, _Mapping]] = ..., side: _Optional[_Union[Side, str]] = ..., price: _Optional[_Union[Decimal, _Mapping]] = ..., size: _Optional[_Union[Decimal, _Mapping]] = ..., slot: _Optional[int] = ..., ts: _Optional[_Union[Timestamp, _Mapping]] = ..., signature: _Optional[str] = ...) -> None: ...

class ExternalFillEvent(_message.Message):
    __slots__ = ("pair", "side", "price", "size", "slot", "ts", "signature", "source")
    PAIR_FIELD_NUMBER: _ClassVar[int]
    SIDE_FIELD_NUMBER: _ClassVar[int]
    PRICE_FIELD_NUMBER: _ClassVar[int]
    SIZE_FIELD_NUMBER: _ClassVar[int]
    SLOT_FIELD_NUMBER: _ClassVar[int]
    TS_FIELD_NUMBER: _ClassVar[int]
    SIGNATURE_FIELD_NUMBER: _ClassVar[int]
    SOURCE_FIELD_NUMBER: _ClassVar[int]
    pair: Pair
    side: Side
    price: Decimal
    size: Decimal
    slot: int
    ts: Timestamp
    signature: str
    source: str
    def __init__(self, pair: _Optional[_Union[Pair, _Mapping]] = ..., side: _Optional[_Union[Side, str]] = ..., price: _Optional[_Union[Decimal, _Mapping]] = ..., size: _Optional[_Union[Decimal, _Mapping]] = ..., slot: _Optional[int] = ..., ts: _Optional[_Union[Timestamp, _Mapping]] = ..., signature: _Optional[str] = ..., source: _Optional[str] = ...) -> None: ...

class ExternalVenueQuoteEvent(_message.Message):
    __slots__ = ("pair", "venue", "bid", "ask", "received_ts", "ask_route", "bid_route")
    PAIR_FIELD_NUMBER: _ClassVar[int]
    VENUE_FIELD_NUMBER: _ClassVar[int]
    BID_FIELD_NUMBER: _ClassVar[int]
    ASK_FIELD_NUMBER: _ClassVar[int]
    RECEIVED_TS_FIELD_NUMBER: _ClassVar[int]
    ASK_ROUTE_FIELD_NUMBER: _ClassVar[int]
    BID_ROUTE_FIELD_NUMBER: _ClassVar[int]
    pair: Pair
    venue: str
    bid: L2Level
    ask: L2Level
    received_ts: Timestamp
    ask_route: _containers.RepeatedScalarFieldContainer[str]
    bid_route: _containers.RepeatedScalarFieldContainer[str]
    def __init__(self, pair: _Optional[_Union[Pair, _Mapping]] = ..., venue: _Optional[str] = ..., bid: _Optional[_Union[L2Level, _Mapping]] = ..., ask: _Optional[_Union[L2Level, _Mapping]] = ..., received_ts: _Optional[_Union[Timestamp, _Mapping]] = ..., ask_route: _Optional[_Iterable[str]] = ..., bid_route: _Optional[_Iterable[str]] = ...) -> None: ...

class MarketDataEvent(_message.Message):
    __slots__ = ("l1", "l2_snapshot", "l2_update", "l3_snapshot", "l3_update", "status")
    L1_FIELD_NUMBER: _ClassVar[int]
    L2_SNAPSHOT_FIELD_NUMBER: _ClassVar[int]
    L2_UPDATE_FIELD_NUMBER: _ClassVar[int]
    L3_SNAPSHOT_FIELD_NUMBER: _ClassVar[int]
    L3_UPDATE_FIELD_NUMBER: _ClassVar[int]
    STATUS_FIELD_NUMBER: _ClassVar[int]
    l1: L1Event
    l2_snapshot: L2SnapshotEvent
    l2_update: L2UpdateEvent
    l3_snapshot: L3SnapshotEvent
    l3_update: L3UpdateEvent
    status: StatusEvent
    def __init__(self, l1: _Optional[_Union[L1Event, _Mapping]] = ..., l2_snapshot: _Optional[_Union[L2SnapshotEvent, _Mapping]] = ..., l2_update: _Optional[_Union[L2UpdateEvent, _Mapping]] = ..., l3_snapshot: _Optional[_Union[L3SnapshotEvent, _Mapping]] = ..., l3_update: _Optional[_Union[L3UpdateEvent, _Mapping]] = ..., status: _Optional[_Union[StatusEvent, _Mapping]] = ...) -> None: ...

class SubscribeRequest(_message.Message):
    __slots__ = ("pairs",)
    PAIRS_FIELD_NUMBER: _ClassVar[int]
    pairs: _containers.RepeatedCompositeFieldContainer[PairSubscription]
    def __init__(self, pairs: _Optional[_Iterable[_Union[PairSubscription, _Mapping]]] = ...) -> None: ...

class SubscribeFillsRequest(_message.Message):
    __slots__ = ("pairs",)
    PAIRS_FIELD_NUMBER: _ClassVar[int]
    pairs: _containers.RepeatedCompositeFieldContainer[Pair]
    def __init__(self, pairs: _Optional[_Iterable[_Union[Pair, _Mapping]]] = ...) -> None: ...

class SubscribeExternalFillsRequest(_message.Message):
    __slots__ = ("pair",)
    PAIR_FIELD_NUMBER: _ClassVar[int]
    pair: Pair
    def __init__(self, pair: _Optional[_Union[Pair, _Mapping]] = ...) -> None: ...

class SubscribeExternalQuotesRequest(_message.Message):
    __slots__ = ("pair",)
    PAIR_FIELD_NUMBER: _ClassVar[int]
    pair: Pair
    def __init__(self, pair: _Optional[_Union[Pair, _Mapping]] = ...) -> None: ...

class GetBookRequest(_message.Message):
    __slots__ = ("pair", "level")
    PAIR_FIELD_NUMBER: _ClassVar[int]
    LEVEL_FIELD_NUMBER: _ClassVar[int]
    pair: Pair
    level: FeedLevel
    def __init__(self, pair: _Optional[_Union[Pair, _Mapping]] = ..., level: _Optional[_Union[FeedLevel, str]] = ...) -> None: ...

class GetBookResponse(_message.Message):
    __slots__ = ("l2", "l3", "l1")
    L2_FIELD_NUMBER: _ClassVar[int]
    L3_FIELD_NUMBER: _ClassVar[int]
    L1_FIELD_NUMBER: _ClassVar[int]
    l2: L2SnapshotEvent
    l3: L3SnapshotEvent
    l1: L1Event
    def __init__(self, l2: _Optional[_Union[L2SnapshotEvent, _Mapping]] = ..., l3: _Optional[_Union[L3SnapshotEvent, _Mapping]] = ..., l1: _Optional[_Union[L1Event, _Mapping]] = ...) -> None: ...

class ListPairsRequest(_message.Message):
    __slots__ = ()
    def __init__(self) -> None: ...

class SubscribeMarketSnapshotsRequest(_message.Message):
    __slots__ = ()
    def __init__(self) -> None: ...

class ListedPair(_message.Message):
    __slots__ = ("pair", "base", "last_price", "quote", "fee_hbps")
    PAIR_FIELD_NUMBER: _ClassVar[int]
    BASE_FIELD_NUMBER: _ClassVar[int]
    LAST_PRICE_FIELD_NUMBER: _ClassVar[int]
    QUOTE_FIELD_NUMBER: _ClassVar[int]
    FEE_HBPS_FIELD_NUMBER: _ClassVar[int]
    pair: Pair
    base: SpotMetadata
    last_price: Decimal
    quote: SpotMetadata
    fee_hbps: int
    def __init__(self, pair: _Optional[_Union[Pair, _Mapping]] = ..., base: _Optional[_Union[SpotMetadata, _Mapping]] = ..., last_price: _Optional[_Union[Decimal, _Mapping]] = ..., quote: _Optional[_Union[SpotMetadata, _Mapping]] = ..., fee_hbps: _Optional[int] = ...) -> None: ...

class ListPairsResponse(_message.Message):
    __slots__ = ("pairs",)
    PAIRS_FIELD_NUMBER: _ClassVar[int]
    pairs: _containers.RepeatedCompositeFieldContainer[ListedPair]
    def __init__(self, pairs: _Optional[_Iterable[_Union[ListedPair, _Mapping]]] = ...) -> None: ...

class MakerBalanceEvent(_message.Message):
    __slots__ = ("maker_id", "spot_id", "balance", "slot", "ts", "notional", "soft_max_balance")
    MAKER_ID_FIELD_NUMBER: _ClassVar[int]
    SPOT_ID_FIELD_NUMBER: _ClassVar[int]
    BALANCE_FIELD_NUMBER: _ClassVar[int]
    SLOT_FIELD_NUMBER: _ClassVar[int]
    TS_FIELD_NUMBER: _ClassVar[int]
    NOTIONAL_FIELD_NUMBER: _ClassVar[int]
    SOFT_MAX_BALANCE_FIELD_NUMBER: _ClassVar[int]
    maker_id: MakerId
    spot_id: SpotId
    balance: Decimal
    slot: int
    ts: Timestamp
    notional: Decimal
    soft_max_balance: Decimal
    def __init__(self, maker_id: _Optional[_Union[MakerId, _Mapping]] = ..., spot_id: _Optional[_Union[SpotId, _Mapping]] = ..., balance: _Optional[_Union[Decimal, _Mapping]] = ..., slot: _Optional[int] = ..., ts: _Optional[_Union[Timestamp, _Mapping]] = ..., notional: _Optional[_Union[Decimal, _Mapping]] = ..., soft_max_balance: _Optional[_Union[Decimal, _Mapping]] = ...) -> None: ...

class MakerQuote(_message.Message):
    __slots__ = ("price", "size", "level")
    PRICE_FIELD_NUMBER: _ClassVar[int]
    SIZE_FIELD_NUMBER: _ClassVar[int]
    LEVEL_FIELD_NUMBER: _ClassVar[int]
    price: Decimal
    size: Decimal
    level: int
    def __init__(self, price: _Optional[_Union[Decimal, _Mapping]] = ..., size: _Optional[_Union[Decimal, _Mapping]] = ..., level: _Optional[int] = ...) -> None: ...

class MakerMarketSnapshot(_message.Message):
    __slots__ = ("pair", "slot", "best_bid", "best_ask", "bid_depth_levels", "ask_depth_levels", "last_price", "maker_bid", "maker_ask")
    PAIR_FIELD_NUMBER: _ClassVar[int]
    SLOT_FIELD_NUMBER: _ClassVar[int]
    BEST_BID_FIELD_NUMBER: _ClassVar[int]
    BEST_ASK_FIELD_NUMBER: _ClassVar[int]
    BID_DEPTH_LEVELS_FIELD_NUMBER: _ClassVar[int]
    ASK_DEPTH_LEVELS_FIELD_NUMBER: _ClassVar[int]
    LAST_PRICE_FIELD_NUMBER: _ClassVar[int]
    MAKER_BID_FIELD_NUMBER: _ClassVar[int]
    MAKER_ASK_FIELD_NUMBER: _ClassVar[int]
    pair: Pair
    slot: int
    best_bid: L2Level
    best_ask: L2Level
    bid_depth_levels: _containers.RepeatedCompositeFieldContainer[L2Level]
    ask_depth_levels: _containers.RepeatedCompositeFieldContainer[L2Level]
    last_price: Decimal
    maker_bid: MakerQuote
    maker_ask: MakerQuote
    def __init__(self, pair: _Optional[_Union[Pair, _Mapping]] = ..., slot: _Optional[int] = ..., best_bid: _Optional[_Union[L2Level, _Mapping]] = ..., best_ask: _Optional[_Union[L2Level, _Mapping]] = ..., bid_depth_levels: _Optional[_Iterable[_Union[L2Level, _Mapping]]] = ..., ask_depth_levels: _Optional[_Iterable[_Union[L2Level, _Mapping]]] = ..., last_price: _Optional[_Union[Decimal, _Mapping]] = ..., maker_bid: _Optional[_Union[MakerQuote, _Mapping]] = ..., maker_ask: _Optional[_Union[MakerQuote, _Mapping]] = ...) -> None: ...

class MakerMarketsSnapshotEvent(_message.Message):
    __slots__ = ("slot", "ts", "markets")
    SLOT_FIELD_NUMBER: _ClassVar[int]
    TS_FIELD_NUMBER: _ClassVar[int]
    MARKETS_FIELD_NUMBER: _ClassVar[int]
    slot: int
    ts: Timestamp
    markets: _containers.RepeatedCompositeFieldContainer[MakerMarketSnapshot]
    def __init__(self, slot: _Optional[int] = ..., ts: _Optional[_Union[Timestamp, _Mapping]] = ..., markets: _Optional[_Iterable[_Union[MakerMarketSnapshot, _Mapping]]] = ...) -> None: ...

class MakerFillEvent(_message.Message):
    __slots__ = ("pair", "maker_id", "side", "price", "size", "slot", "ts", "signature", "ref_price_0s", "ref_price_1s", "ref_price_5s", "ref_price_15s", "ref_price_30s", "notional_usd")
    PAIR_FIELD_NUMBER: _ClassVar[int]
    MAKER_ID_FIELD_NUMBER: _ClassVar[int]
    SIDE_FIELD_NUMBER: _ClassVar[int]
    PRICE_FIELD_NUMBER: _ClassVar[int]
    SIZE_FIELD_NUMBER: _ClassVar[int]
    SLOT_FIELD_NUMBER: _ClassVar[int]
    TS_FIELD_NUMBER: _ClassVar[int]
    SIGNATURE_FIELD_NUMBER: _ClassVar[int]
    REF_PRICE_0S_FIELD_NUMBER: _ClassVar[int]
    REF_PRICE_1S_FIELD_NUMBER: _ClassVar[int]
    REF_PRICE_5S_FIELD_NUMBER: _ClassVar[int]
    REF_PRICE_15S_FIELD_NUMBER: _ClassVar[int]
    REF_PRICE_30S_FIELD_NUMBER: _ClassVar[int]
    NOTIONAL_USD_FIELD_NUMBER: _ClassVar[int]
    pair: Pair
    maker_id: MakerId
    side: Side
    price: Decimal
    size: Decimal
    slot: int
    ts: Timestamp
    signature: str
    ref_price_0s: Decimal
    ref_price_1s: Decimal
    ref_price_5s: Decimal
    ref_price_15s: Decimal
    ref_price_30s: Decimal
    notional_usd: Decimal
    def __init__(self, pair: _Optional[_Union[Pair, _Mapping]] = ..., maker_id: _Optional[_Union[MakerId, _Mapping]] = ..., side: _Optional[_Union[Side, str]] = ..., price: _Optional[_Union[Decimal, _Mapping]] = ..., size: _Optional[_Union[Decimal, _Mapping]] = ..., slot: _Optional[int] = ..., ts: _Optional[_Union[Timestamp, _Mapping]] = ..., signature: _Optional[str] = ..., ref_price_0s: _Optional[_Union[Decimal, _Mapping]] = ..., ref_price_1s: _Optional[_Union[Decimal, _Mapping]] = ..., ref_price_5s: _Optional[_Union[Decimal, _Mapping]] = ..., ref_price_15s: _Optional[_Union[Decimal, _Mapping]] = ..., ref_price_30s: _Optional[_Union[Decimal, _Mapping]] = ..., notional_usd: _Optional[_Union[Decimal, _Mapping]] = ...) -> None: ...

class MakerActivity(_message.Message):
    __slots__ = ("slot", "ts", "signature", "deposit", "withdraw", "add_market", "manage_maker", "set_cross_spread", "set_quoting_params")
    SLOT_FIELD_NUMBER: _ClassVar[int]
    TS_FIELD_NUMBER: _ClassVar[int]
    SIGNATURE_FIELD_NUMBER: _ClassVar[int]
    DEPOSIT_FIELD_NUMBER: _ClassVar[int]
    WITHDRAW_FIELD_NUMBER: _ClassVar[int]
    ADD_MARKET_FIELD_NUMBER: _ClassVar[int]
    MANAGE_MAKER_FIELD_NUMBER: _ClassVar[int]
    SET_CROSS_SPREAD_FIELD_NUMBER: _ClassVar[int]
    SET_QUOTING_PARAMS_FIELD_NUMBER: _ClassVar[int]
    slot: int
    ts: Timestamp
    signature: str
    deposit: DepositAction
    withdraw: WithdrawAction
    add_market: AddMarketAction
    manage_maker: ManageMakerAction
    set_cross_spread: CrossSpreadAction
    set_quoting_params: QuotingParamsAction
    def __init__(self, slot: _Optional[int] = ..., ts: _Optional[_Union[Timestamp, _Mapping]] = ..., signature: _Optional[str] = ..., deposit: _Optional[_Union[DepositAction, _Mapping]] = ..., withdraw: _Optional[_Union[WithdrawAction, _Mapping]] = ..., add_market: _Optional[_Union[AddMarketAction, _Mapping]] = ..., manage_maker: _Optional[_Union[ManageMakerAction, _Mapping]] = ..., set_cross_spread: _Optional[_Union[CrossSpreadAction, _Mapping]] = ..., set_quoting_params: _Optional[_Union[QuotingParamsAction, _Mapping]] = ...) -> None: ...

class DepositAction(_message.Message):
    __slots__ = ("spot_id", "amount", "balance_after")
    SPOT_ID_FIELD_NUMBER: _ClassVar[int]
    AMOUNT_FIELD_NUMBER: _ClassVar[int]
    BALANCE_AFTER_FIELD_NUMBER: _ClassVar[int]
    spot_id: SpotId
    amount: Decimal
    balance_after: Decimal
    def __init__(self, spot_id: _Optional[_Union[SpotId, _Mapping]] = ..., amount: _Optional[_Union[Decimal, _Mapping]] = ..., balance_after: _Optional[_Union[Decimal, _Mapping]] = ...) -> None: ...

class WithdrawAction(_message.Message):
    __slots__ = ("spot_id", "amount", "balance_after")
    SPOT_ID_FIELD_NUMBER: _ClassVar[int]
    AMOUNT_FIELD_NUMBER: _ClassVar[int]
    BALANCE_AFTER_FIELD_NUMBER: _ClassVar[int]
    spot_id: SpotId
    amount: Decimal
    balance_after: Decimal
    def __init__(self, spot_id: _Optional[_Union[SpotId, _Mapping]] = ..., amount: _Optional[_Union[Decimal, _Mapping]] = ..., balance_after: _Optional[_Union[Decimal, _Mapping]] = ...) -> None: ...

class AddMarketAction(_message.Message):
    __slots__ = ("spot_id", "book_index", "soft_max_balance")
    SPOT_ID_FIELD_NUMBER: _ClassVar[int]
    BOOK_INDEX_FIELD_NUMBER: _ClassVar[int]
    SOFT_MAX_BALANCE_FIELD_NUMBER: _ClassVar[int]
    spot_id: SpotId
    book_index: int
    soft_max_balance: Decimal
    def __init__(self, spot_id: _Optional[_Union[SpotId, _Mapping]] = ..., book_index: _Optional[int] = ..., soft_max_balance: _Optional[_Union[Decimal, _Mapping]] = ...) -> None: ...

class ManageMakerAction(_message.Message):
    __slots__ = ("kind", "authority")
    class Kind(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
        __slots__ = ()
        KIND_UNSPECIFIED: _ClassVar[ManageMakerAction.Kind]
        ADD_QUOTER: _ClassVar[ManageMakerAction.Kind]
        REMOVE_QUOTER: _ClassVar[ManageMakerAction.Kind]
        SET_ADMIN: _ClassVar[ManageMakerAction.Kind]
        SET_WITHDRAW_AUTHORITY: _ClassVar[ManageMakerAction.Kind]
    KIND_UNSPECIFIED: ManageMakerAction.Kind
    ADD_QUOTER: ManageMakerAction.Kind
    REMOVE_QUOTER: ManageMakerAction.Kind
    SET_ADMIN: ManageMakerAction.Kind
    SET_WITHDRAW_AUTHORITY: ManageMakerAction.Kind
    KIND_FIELD_NUMBER: _ClassVar[int]
    AUTHORITY_FIELD_NUMBER: _ClassVar[int]
    kind: ManageMakerAction.Kind
    authority: str
    def __init__(self, kind: _Optional[_Union[ManageMakerAction.Kind, str]] = ..., authority: _Optional[str] = ...) -> None: ...

class CrossSpreadAction(_message.Message):
    __slots__ = ("market_spot", "cross_spot", "spread")
    MARKET_SPOT_FIELD_NUMBER: _ClassVar[int]
    CROSS_SPOT_FIELD_NUMBER: _ClassVar[int]
    SPREAD_FIELD_NUMBER: _ClassVar[int]
    market_spot: SpotId
    cross_spot: SpotId
    spread: int
    def __init__(self, market_spot: _Optional[_Union[SpotId, _Mapping]] = ..., cross_spot: _Optional[_Union[SpotId, _Mapping]] = ..., spread: _Optional[int] = ...) -> None: ...

class QuotingParamsAction(_message.Message):
    __slots__ = ("spot_id", "enabled", "soft_max_balance")
    SPOT_ID_FIELD_NUMBER: _ClassVar[int]
    ENABLED_FIELD_NUMBER: _ClassVar[int]
    SOFT_MAX_BALANCE_FIELD_NUMBER: _ClassVar[int]
    spot_id: SpotId
    enabled: bool
    soft_max_balance: Decimal
    def __init__(self, spot_id: _Optional[_Union[SpotId, _Mapping]] = ..., enabled: bool = ..., soft_max_balance: _Optional[_Union[Decimal, _Mapping]] = ...) -> None: ...

class WindowStats(_message.Message):
    __slots__ = ("window", "volume_base", "volume_quote", "fill_count", "volume_usd")
    WINDOW_FIELD_NUMBER: _ClassVar[int]
    VOLUME_BASE_FIELD_NUMBER: _ClassVar[int]
    VOLUME_QUOTE_FIELD_NUMBER: _ClassVar[int]
    FILL_COUNT_FIELD_NUMBER: _ClassVar[int]
    VOLUME_USD_FIELD_NUMBER: _ClassVar[int]
    window: StatsWindow
    volume_base: Decimal
    volume_quote: Decimal
    fill_count: int
    volume_usd: Decimal
    def __init__(self, window: _Optional[_Union[StatsWindow, str]] = ..., volume_base: _Optional[_Union[Decimal, _Mapping]] = ..., volume_quote: _Optional[_Union[Decimal, _Mapping]] = ..., fill_count: _Optional[int] = ..., volume_usd: _Optional[_Union[Decimal, _Mapping]] = ...) -> None: ...

class CrossVenueWindowStats(_message.Message):
    __slots__ = ("window", "fill_count", "volume_usd")
    WINDOW_FIELD_NUMBER: _ClassVar[int]
    FILL_COUNT_FIELD_NUMBER: _ClassVar[int]
    VOLUME_USD_FIELD_NUMBER: _ClassVar[int]
    window: StatsWindow
    fill_count: int
    volume_usd: Decimal
    def __init__(self, window: _Optional[_Union[StatsWindow, str]] = ..., fill_count: _Optional[int] = ..., volume_usd: _Optional[_Union[Decimal, _Mapping]] = ...) -> None: ...

class PairVolume(_message.Message):
    __slots__ = ("pair", "one_hour", "twenty_four_hour", "thirty_day", "last_price")
    PAIR_FIELD_NUMBER: _ClassVar[int]
    ONE_HOUR_FIELD_NUMBER: _ClassVar[int]
    TWENTY_FOUR_HOUR_FIELD_NUMBER: _ClassVar[int]
    THIRTY_DAY_FIELD_NUMBER: _ClassVar[int]
    LAST_PRICE_FIELD_NUMBER: _ClassVar[int]
    pair: Pair
    one_hour: WindowStats
    twenty_four_hour: WindowStats
    thirty_day: WindowStats
    last_price: Decimal
    def __init__(self, pair: _Optional[_Union[Pair, _Mapping]] = ..., one_hour: _Optional[_Union[WindowStats, _Mapping]] = ..., twenty_four_hour: _Optional[_Union[WindowStats, _Mapping]] = ..., thirty_day: _Optional[_Union[WindowStats, _Mapping]] = ..., last_price: _Optional[_Union[Decimal, _Mapping]] = ...) -> None: ...

class GetSummaryRequest(_message.Message):
    __slots__ = ()
    def __init__(self) -> None: ...

class GetSummaryResponse(_message.Message):
    __slots__ = ("active_pairs", "active_makers", "one_hour", "twenty_four_hour", "thirty_day", "fill_count_all_time", "volume_usd_all_time", "unique_traders_24h", "largest_trade_24h", "update_rate", "oracle_update_rate", "total_nav")
    ACTIVE_PAIRS_FIELD_NUMBER: _ClassVar[int]
    ACTIVE_MAKERS_FIELD_NUMBER: _ClassVar[int]
    ONE_HOUR_FIELD_NUMBER: _ClassVar[int]
    TWENTY_FOUR_HOUR_FIELD_NUMBER: _ClassVar[int]
    THIRTY_DAY_FIELD_NUMBER: _ClassVar[int]
    FILL_COUNT_ALL_TIME_FIELD_NUMBER: _ClassVar[int]
    VOLUME_USD_ALL_TIME_FIELD_NUMBER: _ClassVar[int]
    UNIQUE_TRADERS_24H_FIELD_NUMBER: _ClassVar[int]
    LARGEST_TRADE_24H_FIELD_NUMBER: _ClassVar[int]
    UPDATE_RATE_FIELD_NUMBER: _ClassVar[int]
    ORACLE_UPDATE_RATE_FIELD_NUMBER: _ClassVar[int]
    TOTAL_NAV_FIELD_NUMBER: _ClassVar[int]
    active_pairs: int
    active_makers: int
    one_hour: CrossVenueWindowStats
    twenty_four_hour: CrossVenueWindowStats
    thirty_day: CrossVenueWindowStats
    fill_count_all_time: int
    volume_usd_all_time: Decimal
    unique_traders_24h: int
    largest_trade_24h: LargestTrade
    update_rate: UpdateRate
    oracle_update_rate: UpdateRate
    total_nav: Decimal
    def __init__(self, active_pairs: _Optional[int] = ..., active_makers: _Optional[int] = ..., one_hour: _Optional[_Union[CrossVenueWindowStats, _Mapping]] = ..., twenty_four_hour: _Optional[_Union[CrossVenueWindowStats, _Mapping]] = ..., thirty_day: _Optional[_Union[CrossVenueWindowStats, _Mapping]] = ..., fill_count_all_time: _Optional[int] = ..., volume_usd_all_time: _Optional[_Union[Decimal, _Mapping]] = ..., unique_traders_24h: _Optional[int] = ..., largest_trade_24h: _Optional[_Union[LargestTrade, _Mapping]] = ..., update_rate: _Optional[_Union[UpdateRate, _Mapping]] = ..., oracle_update_rate: _Optional[_Union[UpdateRate, _Mapping]] = ..., total_nav: _Optional[_Union[Decimal, _Mapping]] = ...) -> None: ...

class LargestTrade(_message.Message):
    __slots__ = ("pair", "size", "price", "ts", "notional")
    PAIR_FIELD_NUMBER: _ClassVar[int]
    SIZE_FIELD_NUMBER: _ClassVar[int]
    PRICE_FIELD_NUMBER: _ClassVar[int]
    TS_FIELD_NUMBER: _ClassVar[int]
    NOTIONAL_FIELD_NUMBER: _ClassVar[int]
    pair: Pair
    size: Decimal
    price: Decimal
    ts: Timestamp
    notional: Decimal
    def __init__(self, pair: _Optional[_Union[Pair, _Mapping]] = ..., size: _Optional[_Union[Decimal, _Mapping]] = ..., price: _Optional[_Union[Decimal, _Mapping]] = ..., ts: _Optional[_Union[Timestamp, _Mapping]] = ..., notional: _Optional[_Union[Decimal, _Mapping]] = ...) -> None: ...

class GetVolumeBreakdownRequest(_message.Message):
    __slots__ = ("pairs",)
    PAIRS_FIELD_NUMBER: _ClassVar[int]
    pairs: _containers.RepeatedCompositeFieldContainer[Pair]
    def __init__(self, pairs: _Optional[_Iterable[_Union[Pair, _Mapping]]] = ...) -> None: ...

class GetVolumeBreakdownResponse(_message.Message):
    __slots__ = ("pairs",)
    PAIRS_FIELD_NUMBER: _ClassVar[int]
    pairs: _containers.RepeatedCompositeFieldContainer[PairVolume]
    def __init__(self, pairs: _Optional[_Iterable[_Union[PairVolume, _Mapping]]] = ...) -> None: ...

class GetVolumeSeriesRequest(_message.Message):
    __slots__ = ("pair", "window")
    PAIR_FIELD_NUMBER: _ClassVar[int]
    WINDOW_FIELD_NUMBER: _ClassVar[int]
    pair: Pair
    window: StatsWindow
    def __init__(self, pair: _Optional[_Union[Pair, _Mapping]] = ..., window: _Optional[_Union[StatsWindow, str]] = ...) -> None: ...

class VolumeBucket(_message.Message):
    __slots__ = ("ts", "volume_base", "volume_quote", "fill_count", "volume_usd")
    TS_FIELD_NUMBER: _ClassVar[int]
    VOLUME_BASE_FIELD_NUMBER: _ClassVar[int]
    VOLUME_QUOTE_FIELD_NUMBER: _ClassVar[int]
    FILL_COUNT_FIELD_NUMBER: _ClassVar[int]
    VOLUME_USD_FIELD_NUMBER: _ClassVar[int]
    ts: Timestamp
    volume_base: Decimal
    volume_quote: Decimal
    fill_count: int
    volume_usd: Decimal
    def __init__(self, ts: _Optional[_Union[Timestamp, _Mapping]] = ..., volume_base: _Optional[_Union[Decimal, _Mapping]] = ..., volume_quote: _Optional[_Union[Decimal, _Mapping]] = ..., fill_count: _Optional[int] = ..., volume_usd: _Optional[_Union[Decimal, _Mapping]] = ...) -> None: ...

class GetVolumeSeriesResponse(_message.Message):
    __slots__ = ("buckets", "bucket_seconds")
    BUCKETS_FIELD_NUMBER: _ClassVar[int]
    BUCKET_SECONDS_FIELD_NUMBER: _ClassVar[int]
    buckets: _containers.RepeatedCompositeFieldContainer[VolumeBucket]
    bucket_seconds: int
    def __init__(self, buckets: _Optional[_Iterable[_Union[VolumeBucket, _Mapping]]] = ..., bucket_seconds: _Optional[int] = ...) -> None: ...

class GetAssetTvlsRequest(_message.Message):
    __slots__ = ()
    def __init__(self) -> None: ...

class AssetTvl(_message.Message):
    __slots__ = ("asset", "total_balance", "maker_count")
    ASSET_FIELD_NUMBER: _ClassVar[int]
    TOTAL_BALANCE_FIELD_NUMBER: _ClassVar[int]
    MAKER_COUNT_FIELD_NUMBER: _ClassVar[int]
    asset: SpotMetadata
    total_balance: Decimal
    maker_count: int
    def __init__(self, asset: _Optional[_Union[SpotMetadata, _Mapping]] = ..., total_balance: _Optional[_Union[Decimal, _Mapping]] = ..., maker_count: _Optional[int] = ...) -> None: ...

class GetAssetTvlsResponse(_message.Message):
    __slots__ = ("assets",)
    ASSETS_FIELD_NUMBER: _ClassVar[int]
    assets: _containers.RepeatedCompositeFieldContainer[AssetTvl]
    def __init__(self, assets: _Optional[_Iterable[_Union[AssetTvl, _Mapping]]] = ...) -> None: ...

class UpdateRate(_message.Message):
    __slots__ = ("per_second_1s", "per_second_1m", "per_second_5m")
    PER_SECOND_1S_FIELD_NUMBER: _ClassVar[int]
    PER_SECOND_1M_FIELD_NUMBER: _ClassVar[int]
    PER_SECOND_5M_FIELD_NUMBER: _ClassVar[int]
    per_second_1s: float
    per_second_1m: float
    per_second_5m: float
    def __init__(self, per_second_1s: _Optional[float] = ..., per_second_1m: _Optional[float] = ..., per_second_5m: _Optional[float] = ...) -> None: ...

class GetNodeInfoRequest(_message.Message):
    __slots__ = ()
    def __init__(self) -> None: ...

class GetNodeInfoResponse(_message.Message):
    __slots__ = ("version", "git_commit", "proto_hash", "proto_rev", "cluster", "region", "program_id", "started_at", "leader_proximity", "server_instance", "region_lat_lng", "health", "health_reason")
    VERSION_FIELD_NUMBER: _ClassVar[int]
    GIT_COMMIT_FIELD_NUMBER: _ClassVar[int]
    PROTO_HASH_FIELD_NUMBER: _ClassVar[int]
    PROTO_REV_FIELD_NUMBER: _ClassVar[int]
    CLUSTER_FIELD_NUMBER: _ClassVar[int]
    REGION_FIELD_NUMBER: _ClassVar[int]
    PROGRAM_ID_FIELD_NUMBER: _ClassVar[int]
    STARTED_AT_FIELD_NUMBER: _ClassVar[int]
    LEADER_PROXIMITY_FIELD_NUMBER: _ClassVar[int]
    SERVER_INSTANCE_FIELD_NUMBER: _ClassVar[int]
    REGION_LAT_LNG_FIELD_NUMBER: _ClassVar[int]
    HEALTH_FIELD_NUMBER: _ClassVar[int]
    HEALTH_REASON_FIELD_NUMBER: _ClassVar[int]
    version: str
    git_commit: str
    proto_hash: str
    proto_rev: str
    cluster: str
    region: str
    program_id: str
    started_at: Timestamp
    leader_proximity: LeaderProximity
    server_instance: str
    region_lat_lng: LatLng
    health: HealthState
    health_reason: str
    def __init__(self, version: _Optional[str] = ..., git_commit: _Optional[str] = ..., proto_hash: _Optional[str] = ..., proto_rev: _Optional[str] = ..., cluster: _Optional[str] = ..., region: _Optional[str] = ..., program_id: _Optional[str] = ..., started_at: _Optional[_Union[Timestamp, _Mapping]] = ..., leader_proximity: _Optional[_Union[LeaderProximity, _Mapping]] = ..., server_instance: _Optional[str] = ..., region_lat_lng: _Optional[_Union[LatLng, _Mapping]] = ..., health: _Optional[_Union[HealthState, str]] = ..., health_reason: _Optional[str] = ...) -> None: ...

class LeaderProximity(_message.Message):
    __slots__ = ("measured", "mean_distance_micros", "median_distance_micros", "p90_distance_micros")
    MEASURED_FIELD_NUMBER: _ClassVar[int]
    MEAN_DISTANCE_MICROS_FIELD_NUMBER: _ClassVar[int]
    MEDIAN_DISTANCE_MICROS_FIELD_NUMBER: _ClassVar[int]
    P90_DISTANCE_MICROS_FIELD_NUMBER: _ClassVar[int]
    measured: int
    mean_distance_micros: int
    median_distance_micros: int
    p90_distance_micros: int
    def __init__(self, measured: _Optional[int] = ..., mean_distance_micros: _Optional[int] = ..., median_distance_micros: _Optional[int] = ..., p90_distance_micros: _Optional[int] = ...) -> None: ...

class ListNodesRequest(_message.Message):
    __slots__ = ("cluster",)
    CLUSTER_FIELD_NUMBER: _ClassVar[int]
    cluster: str
    def __init__(self, cluster: _Optional[str] = ...) -> None: ...

class NodeEndpoint(_message.Message):
    __slots__ = ("endpoint", "region", "region_lat_lng", "cluster", "current")
    ENDPOINT_FIELD_NUMBER: _ClassVar[int]
    REGION_FIELD_NUMBER: _ClassVar[int]
    REGION_LAT_LNG_FIELD_NUMBER: _ClassVar[int]
    CLUSTER_FIELD_NUMBER: _ClassVar[int]
    CURRENT_FIELD_NUMBER: _ClassVar[int]
    endpoint: str
    region: str
    region_lat_lng: LatLng
    cluster: str
    current: bool
    def __init__(self, endpoint: _Optional[str] = ..., region: _Optional[str] = ..., region_lat_lng: _Optional[_Union[LatLng, _Mapping]] = ..., cluster: _Optional[str] = ..., current: bool = ...) -> None: ...

class ListNodesResponse(_message.Message):
    __slots__ = ("nodes",)
    NODES_FIELD_NUMBER: _ClassVar[int]
    nodes: _containers.RepeatedCompositeFieldContainer[NodeEndpoint]
    def __init__(self, nodes: _Optional[_Iterable[_Union[NodeEndpoint, _Mapping]]] = ...) -> None: ...

class SubscribeBalanceRequest(_message.Message):
    __slots__ = ("spot_ids",)
    SPOT_IDS_FIELD_NUMBER: _ClassVar[int]
    spot_ids: _containers.RepeatedCompositeFieldContainer[SpotId]
    def __init__(self, spot_ids: _Optional[_Iterable[_Union[SpotId, _Mapping]]] = ...) -> None: ...

class GetBalanceRequest(_message.Message):
    __slots__ = ("spot_ids",)
    SPOT_IDS_FIELD_NUMBER: _ClassVar[int]
    spot_ids: _containers.RepeatedCompositeFieldContainer[SpotId]
    def __init__(self, spot_ids: _Optional[_Iterable[_Union[SpotId, _Mapping]]] = ...) -> None: ...

class GetBalanceResponse(_message.Message):
    __slots__ = ("balances",)
    BALANCES_FIELD_NUMBER: _ClassVar[int]
    balances: _containers.RepeatedCompositeFieldContainer[MakerBalanceEvent]
    def __init__(self, balances: _Optional[_Iterable[_Union[MakerBalanceEvent, _Mapping]]] = ...) -> None: ...

class SubscribeMakerMarketSnapshotsRequest(_message.Message):
    __slots__ = ()
    def __init__(self) -> None: ...

class GetMakerVolumeBreakdownRequest(_message.Message):
    __slots__ = ("pairs",)
    PAIRS_FIELD_NUMBER: _ClassVar[int]
    pairs: _containers.RepeatedCompositeFieldContainer[Pair]
    def __init__(self, pairs: _Optional[_Iterable[_Union[Pair, _Mapping]]] = ...) -> None: ...

class GetMakerVolumeBreakdownResponse(_message.Message):
    __slots__ = ("pairs",)
    PAIRS_FIELD_NUMBER: _ClassVar[int]
    pairs: _containers.RepeatedCompositeFieldContainer[PairVolume]
    def __init__(self, pairs: _Optional[_Iterable[_Union[PairVolume, _Mapping]]] = ...) -> None: ...

class SubscribeMakerFillsRequest(_message.Message):
    __slots__ = ("pairs",)
    PAIRS_FIELD_NUMBER: _ClassVar[int]
    pairs: _containers.RepeatedCompositeFieldContainer[Pair]
    def __init__(self, pairs: _Optional[_Iterable[_Union[Pair, _Mapping]]] = ...) -> None: ...

class GetMakerFillsRequest(_message.Message):
    __slots__ = ("pairs", "start", "end", "limit", "order_by", "markout_horizon")
    PAIRS_FIELD_NUMBER: _ClassVar[int]
    START_FIELD_NUMBER: _ClassVar[int]
    END_FIELD_NUMBER: _ClassVar[int]
    LIMIT_FIELD_NUMBER: _ClassVar[int]
    ORDER_BY_FIELD_NUMBER: _ClassVar[int]
    MARKOUT_HORIZON_FIELD_NUMBER: _ClassVar[int]
    pairs: _containers.RepeatedCompositeFieldContainer[Pair]
    start: Timestamp
    end: Timestamp
    limit: int
    order_by: MakerFillOrder
    markout_horizon: MarkoutHorizon
    def __init__(self, pairs: _Optional[_Iterable[_Union[Pair, _Mapping]]] = ..., start: _Optional[_Union[Timestamp, _Mapping]] = ..., end: _Optional[_Union[Timestamp, _Mapping]] = ..., limit: _Optional[int] = ..., order_by: _Optional[_Union[MakerFillOrder, str]] = ..., markout_horizon: _Optional[_Union[MarkoutHorizon, str]] = ...) -> None: ...

class GetMakerFillsResponse(_message.Message):
    __slots__ = ("fills",)
    FILLS_FIELD_NUMBER: _ClassVar[int]
    fills: _containers.RepeatedCompositeFieldContainer[MakerFillEvent]
    def __init__(self, fills: _Optional[_Iterable[_Union[MakerFillEvent, _Mapping]]] = ...) -> None: ...

class GetMakerMarkoutSummaryRequest(_message.Message):
    __slots__ = ("pairs", "start", "end", "horizon")
    PAIRS_FIELD_NUMBER: _ClassVar[int]
    START_FIELD_NUMBER: _ClassVar[int]
    END_FIELD_NUMBER: _ClassVar[int]
    HORIZON_FIELD_NUMBER: _ClassVar[int]
    pairs: _containers.RepeatedCompositeFieldContainer[Pair]
    start: Timestamp
    end: Timestamp
    horizon: MarkoutHorizon
    def __init__(self, pairs: _Optional[_Iterable[_Union[Pair, _Mapping]]] = ..., start: _Optional[_Union[Timestamp, _Mapping]] = ..., end: _Optional[_Union[Timestamp, _Mapping]] = ..., horizon: _Optional[_Union[MarkoutHorizon, str]] = ...) -> None: ...

class MarkoutBucket(_message.Message):
    __slots__ = ("index", "net", "adverse", "favorable")
    INDEX_FIELD_NUMBER: _ClassVar[int]
    NET_FIELD_NUMBER: _ClassVar[int]
    ADVERSE_FIELD_NUMBER: _ClassVar[int]
    FAVORABLE_FIELD_NUMBER: _ClassVar[int]
    index: int
    net: float
    adverse: float
    favorable: float
    def __init__(self, index: _Optional[int] = ..., net: _Optional[float] = ..., adverse: _Optional[float] = ..., favorable: _Optional[float] = ...) -> None: ...

class MarkoutMarketRow(_message.Message):
    __slots__ = ("pair", "net", "adverse", "favorable", "volume_usd", "fills", "fills_with_markout", "avg_bps")
    PAIR_FIELD_NUMBER: _ClassVar[int]
    NET_FIELD_NUMBER: _ClassVar[int]
    ADVERSE_FIELD_NUMBER: _ClassVar[int]
    FAVORABLE_FIELD_NUMBER: _ClassVar[int]
    VOLUME_USD_FIELD_NUMBER: _ClassVar[int]
    FILLS_FIELD_NUMBER: _ClassVar[int]
    FILLS_WITH_MARKOUT_FIELD_NUMBER: _ClassVar[int]
    AVG_BPS_FIELD_NUMBER: _ClassVar[int]
    pair: Pair
    net: float
    adverse: float
    favorable: float
    volume_usd: float
    fills: int
    fills_with_markout: int
    avg_bps: float
    def __init__(self, pair: _Optional[_Union[Pair, _Mapping]] = ..., net: _Optional[float] = ..., adverse: _Optional[float] = ..., favorable: _Optional[float] = ..., volume_usd: _Optional[float] = ..., fills: _Optional[int] = ..., fills_with_markout: _Optional[int] = ..., avg_bps: _Optional[float] = ...) -> None: ...

class MarkoutHistogramBin(_message.Message):
    __slots__ = ("min", "max", "count", "volume_usd", "net")
    MIN_FIELD_NUMBER: _ClassVar[int]
    MAX_FIELD_NUMBER: _ClassVar[int]
    COUNT_FIELD_NUMBER: _ClassVar[int]
    VOLUME_USD_FIELD_NUMBER: _ClassVar[int]
    NET_FIELD_NUMBER: _ClassVar[int]
    min: float
    max: float
    count: int
    volume_usd: float
    net: float
    def __init__(self, min: _Optional[float] = ..., max: _Optional[float] = ..., count: _Optional[int] = ..., volume_usd: _Optional[float] = ..., net: _Optional[float] = ...) -> None: ...

class GetMakerMarkoutSummaryResponse(_message.Message):
    __slots__ = ("net", "adverse", "favorable", "volume_usd", "fills", "fills_with_markout", "fills_unpriced", "fills_missing_ref", "avg_bps", "avg_per_fill", "buckets", "markets", "histogram", "effective_start", "effective_end")
    NET_FIELD_NUMBER: _ClassVar[int]
    ADVERSE_FIELD_NUMBER: _ClassVar[int]
    FAVORABLE_FIELD_NUMBER: _ClassVar[int]
    VOLUME_USD_FIELD_NUMBER: _ClassVar[int]
    FILLS_FIELD_NUMBER: _ClassVar[int]
    FILLS_WITH_MARKOUT_FIELD_NUMBER: _ClassVar[int]
    FILLS_UNPRICED_FIELD_NUMBER: _ClassVar[int]
    FILLS_MISSING_REF_FIELD_NUMBER: _ClassVar[int]
    AVG_BPS_FIELD_NUMBER: _ClassVar[int]
    AVG_PER_FILL_FIELD_NUMBER: _ClassVar[int]
    BUCKETS_FIELD_NUMBER: _ClassVar[int]
    MARKETS_FIELD_NUMBER: _ClassVar[int]
    HISTOGRAM_FIELD_NUMBER: _ClassVar[int]
    EFFECTIVE_START_FIELD_NUMBER: _ClassVar[int]
    EFFECTIVE_END_FIELD_NUMBER: _ClassVar[int]
    net: float
    adverse: float
    favorable: float
    volume_usd: float
    fills: int
    fills_with_markout: int
    fills_unpriced: int
    fills_missing_ref: int
    avg_bps: float
    avg_per_fill: float
    buckets: _containers.RepeatedCompositeFieldContainer[MarkoutBucket]
    markets: _containers.RepeatedCompositeFieldContainer[MarkoutMarketRow]
    histogram: _containers.RepeatedCompositeFieldContainer[MarkoutHistogramBin]
    effective_start: Timestamp
    effective_end: Timestamp
    def __init__(self, net: _Optional[float] = ..., adverse: _Optional[float] = ..., favorable: _Optional[float] = ..., volume_usd: _Optional[float] = ..., fills: _Optional[int] = ..., fills_with_markout: _Optional[int] = ..., fills_unpriced: _Optional[int] = ..., fills_missing_ref: _Optional[int] = ..., avg_bps: _Optional[float] = ..., avg_per_fill: _Optional[float] = ..., buckets: _Optional[_Iterable[_Union[MarkoutBucket, _Mapping]]] = ..., markets: _Optional[_Iterable[_Union[MarkoutMarketRow, _Mapping]]] = ..., histogram: _Optional[_Iterable[_Union[MarkoutHistogramBin, _Mapping]]] = ..., effective_start: _Optional[_Union[Timestamp, _Mapping]] = ..., effective_end: _Optional[_Union[Timestamp, _Mapping]] = ...) -> None: ...

class GetMakerVolumeSeriesRequest(_message.Message):
    __slots__ = ("pair", "window")
    PAIR_FIELD_NUMBER: _ClassVar[int]
    WINDOW_FIELD_NUMBER: _ClassVar[int]
    pair: Pair
    window: StatsWindow
    def __init__(self, pair: _Optional[_Union[Pair, _Mapping]] = ..., window: _Optional[_Union[StatsWindow, str]] = ...) -> None: ...

class GetMakerVolumeSeriesResponse(_message.Message):
    __slots__ = ("buckets", "bucket_seconds")
    BUCKETS_FIELD_NUMBER: _ClassVar[int]
    BUCKET_SECONDS_FIELD_NUMBER: _ClassVar[int]
    buckets: _containers.RepeatedCompositeFieldContainer[VolumeBucket]
    bucket_seconds: int
    def __init__(self, buckets: _Optional[_Iterable[_Union[VolumeBucket, _Mapping]]] = ..., bucket_seconds: _Optional[int] = ...) -> None: ...

class GetNavHistoryRequest(_message.Message):
    __slots__ = ("window",)
    WINDOW_FIELD_NUMBER: _ClassVar[int]
    window: StatsWindow
    def __init__(self, window: _Optional[_Union[StatsWindow, str]] = ...) -> None: ...

class NavPoint(_message.Message):
    __slots__ = ("ts", "nav_usd", "price_as_of", "priced_assets", "unpriced_assets")
    TS_FIELD_NUMBER: _ClassVar[int]
    NAV_USD_FIELD_NUMBER: _ClassVar[int]
    PRICE_AS_OF_FIELD_NUMBER: _ClassVar[int]
    PRICED_ASSETS_FIELD_NUMBER: _ClassVar[int]
    UNPRICED_ASSETS_FIELD_NUMBER: _ClassVar[int]
    ts: Timestamp
    nav_usd: Decimal
    price_as_of: Timestamp
    priced_assets: int
    unpriced_assets: int
    def __init__(self, ts: _Optional[_Union[Timestamp, _Mapping]] = ..., nav_usd: _Optional[_Union[Decimal, _Mapping]] = ..., price_as_of: _Optional[_Union[Timestamp, _Mapping]] = ..., priced_assets: _Optional[int] = ..., unpriced_assets: _Optional[int] = ...) -> None: ...

class GetNavHistoryResponse(_message.Message):
    __slots__ = ("points", "bucket_seconds")
    POINTS_FIELD_NUMBER: _ClassVar[int]
    BUCKET_SECONDS_FIELD_NUMBER: _ClassVar[int]
    points: _containers.RepeatedCompositeFieldContainer[NavPoint]
    bucket_seconds: int
    def __init__(self, points: _Optional[_Iterable[_Union[NavPoint, _Mapping]]] = ..., bucket_seconds: _Optional[int] = ...) -> None: ...

class GetMakerStatsRequest(_message.Message):
    __slots__ = ()
    def __init__(self) -> None: ...

class GetMakerStatsResponse(_message.Message):
    __slots__ = ("maker_id", "fills", "transactions_sent", "transactions_landed", "transactions_failed", "oracle_updates")
    MAKER_ID_FIELD_NUMBER: _ClassVar[int]
    FILLS_FIELD_NUMBER: _ClassVar[int]
    TRANSACTIONS_SENT_FIELD_NUMBER: _ClassVar[int]
    TRANSACTIONS_LANDED_FIELD_NUMBER: _ClassVar[int]
    TRANSACTIONS_FAILED_FIELD_NUMBER: _ClassVar[int]
    ORACLE_UPDATES_FIELD_NUMBER: _ClassVar[int]
    maker_id: MakerId
    fills: UpdateRate
    transactions_sent: UpdateRate
    transactions_landed: UpdateRate
    transactions_failed: UpdateRate
    oracle_updates: UpdateRate
    def __init__(self, maker_id: _Optional[_Union[MakerId, _Mapping]] = ..., fills: _Optional[_Union[UpdateRate, _Mapping]] = ..., transactions_sent: _Optional[_Union[UpdateRate, _Mapping]] = ..., transactions_landed: _Optional[_Union[UpdateRate, _Mapping]] = ..., transactions_failed: _Optional[_Union[UpdateRate, _Mapping]] = ..., oracle_updates: _Optional[_Union[UpdateRate, _Mapping]] = ...) -> None: ...

class GetMakerActivityRequest(_message.Message):
    __slots__ = ("start", "end", "limit", "types")
    START_FIELD_NUMBER: _ClassVar[int]
    END_FIELD_NUMBER: _ClassVar[int]
    LIMIT_FIELD_NUMBER: _ClassVar[int]
    TYPES_FIELD_NUMBER: _ClassVar[int]
    start: Timestamp
    end: Timestamp
    limit: int
    types: _containers.RepeatedScalarFieldContainer[MakerActivityType]
    def __init__(self, start: _Optional[_Union[Timestamp, _Mapping]] = ..., end: _Optional[_Union[Timestamp, _Mapping]] = ..., limit: _Optional[int] = ..., types: _Optional[_Iterable[_Union[MakerActivityType, str]]] = ...) -> None: ...

class GetMakerActivityResponse(_message.Message):
    __slots__ = ("activities",)
    ACTIVITIES_FIELD_NUMBER: _ClassVar[int]
    activities: _containers.RepeatedCompositeFieldContainer[MakerActivity]
    def __init__(self, activities: _Optional[_Iterable[_Union[MakerActivity, _Mapping]]] = ...) -> None: ...

class DecodedEvent(_message.Message):
    __slots__ = ("kind", "pair", "maker_id", "counterparty", "side", "price", "size", "order_id", "instruction_index", "event_index", "quoter", "payload_json")
    KIND_FIELD_NUMBER: _ClassVar[int]
    PAIR_FIELD_NUMBER: _ClassVar[int]
    MAKER_ID_FIELD_NUMBER: _ClassVar[int]
    COUNTERPARTY_FIELD_NUMBER: _ClassVar[int]
    SIDE_FIELD_NUMBER: _ClassVar[int]
    PRICE_FIELD_NUMBER: _ClassVar[int]
    SIZE_FIELD_NUMBER: _ClassVar[int]
    ORDER_ID_FIELD_NUMBER: _ClassVar[int]
    INSTRUCTION_INDEX_FIELD_NUMBER: _ClassVar[int]
    EVENT_INDEX_FIELD_NUMBER: _ClassVar[int]
    QUOTER_FIELD_NUMBER: _ClassVar[int]
    PAYLOAD_JSON_FIELD_NUMBER: _ClassVar[int]
    kind: DecodedEventKind
    pair: Pair
    maker_id: MakerId
    counterparty: str
    side: Side
    price: Decimal
    size: Decimal
    order_id: str
    instruction_index: int
    event_index: int
    quoter: str
    payload_json: str
    def __init__(self, kind: _Optional[_Union[DecodedEventKind, str]] = ..., pair: _Optional[_Union[Pair, _Mapping]] = ..., maker_id: _Optional[_Union[MakerId, _Mapping]] = ..., counterparty: _Optional[str] = ..., side: _Optional[_Union[Side, str]] = ..., price: _Optional[_Union[Decimal, _Mapping]] = ..., size: _Optional[_Union[Decimal, _Mapping]] = ..., order_id: _Optional[str] = ..., instruction_index: _Optional[int] = ..., event_index: _Optional[int] = ..., quoter: _Optional[str] = ..., payload_json: _Optional[str] = ...) -> None: ...

class GetDecodedTransactionRequest(_message.Message):
    __slots__ = ("signature",)
    SIGNATURE_FIELD_NUMBER: _ClassVar[int]
    signature: str
    def __init__(self, signature: _Optional[str] = ...) -> None: ...

class GetDecodedTransactionResponse(_message.Message):
    __slots__ = ("signature", "slot", "block_time", "status", "fee_lamports", "events")
    SIGNATURE_FIELD_NUMBER: _ClassVar[int]
    SLOT_FIELD_NUMBER: _ClassVar[int]
    BLOCK_TIME_FIELD_NUMBER: _ClassVar[int]
    STATUS_FIELD_NUMBER: _ClassVar[int]
    FEE_LAMPORTS_FIELD_NUMBER: _ClassVar[int]
    EVENTS_FIELD_NUMBER: _ClassVar[int]
    signature: str
    slot: int
    block_time: Timestamp
    status: TransactionStatus
    fee_lamports: int
    events: _containers.RepeatedCompositeFieldContainer[DecodedEvent]
    def __init__(self, signature: _Optional[str] = ..., slot: _Optional[int] = ..., block_time: _Optional[_Union[Timestamp, _Mapping]] = ..., status: _Optional[_Union[TransactionStatus, str]] = ..., fee_lamports: _Optional[int] = ..., events: _Optional[_Iterable[_Union[DecodedEvent, _Mapping]]] = ...) -> None: ...

class GetSdkCredentialsRequest(_message.Message):
    __slots__ = ()
    def __init__(self) -> None: ...

class GetSdkCredentialsResponse(_message.Message):
    __slots__ = ("token", "token_name", "index_url", "registry_name", "created_at")
    TOKEN_FIELD_NUMBER: _ClassVar[int]
    TOKEN_NAME_FIELD_NUMBER: _ClassVar[int]
    INDEX_URL_FIELD_NUMBER: _ClassVar[int]
    REGISTRY_NAME_FIELD_NUMBER: _ClassVar[int]
    CREATED_AT_FIELD_NUMBER: _ClassVar[int]
    token: str
    token_name: str
    index_url: str
    registry_name: str
    created_at: Timestamp
    def __init__(self, token: _Optional[str] = ..., token_name: _Optional[str] = ..., index_url: _Optional[str] = ..., registry_name: _Optional[str] = ..., created_at: _Optional[_Union[Timestamp, _Mapping]] = ...) -> None: ...

class QuotingAuthority(_message.Message):
    __slots__ = ("quoter", "open_sessions", "last_seen", "min_rtt_micros", "regions", "sdks", "last_submitted_at", "last_landed_at", "sol_lamports", "sol_balance_as_of", "p50_rtt_micros", "p99_rtt_micros", "rtt_samples", "series")
    QUOTER_FIELD_NUMBER: _ClassVar[int]
    OPEN_SESSIONS_FIELD_NUMBER: _ClassVar[int]
    LAST_SEEN_FIELD_NUMBER: _ClassVar[int]
    MIN_RTT_MICROS_FIELD_NUMBER: _ClassVar[int]
    REGIONS_FIELD_NUMBER: _ClassVar[int]
    SDKS_FIELD_NUMBER: _ClassVar[int]
    LAST_SUBMITTED_AT_FIELD_NUMBER: _ClassVar[int]
    LAST_LANDED_AT_FIELD_NUMBER: _ClassVar[int]
    SOL_LAMPORTS_FIELD_NUMBER: _ClassVar[int]
    SOL_BALANCE_AS_OF_FIELD_NUMBER: _ClassVar[int]
    P50_RTT_MICROS_FIELD_NUMBER: _ClassVar[int]
    P99_RTT_MICROS_FIELD_NUMBER: _ClassVar[int]
    RTT_SAMPLES_FIELD_NUMBER: _ClassVar[int]
    SERIES_FIELD_NUMBER: _ClassVar[int]
    quoter: str
    open_sessions: int
    last_seen: Timestamp
    min_rtt_micros: int
    regions: _containers.RepeatedScalarFieldContainer[str]
    sdks: _containers.RepeatedScalarFieldContainer[str]
    last_submitted_at: Timestamp
    last_landed_at: Timestamp
    sol_lamports: int
    sol_balance_as_of: Timestamp
    p50_rtt_micros: int
    p99_rtt_micros: int
    rtt_samples: int
    series: _containers.RepeatedCompositeFieldContainer[QuoterSeriesBucket]
    def __init__(self, quoter: _Optional[str] = ..., open_sessions: _Optional[int] = ..., last_seen: _Optional[_Union[Timestamp, _Mapping]] = ..., min_rtt_micros: _Optional[int] = ..., regions: _Optional[_Iterable[str]] = ..., sdks: _Optional[_Iterable[str]] = ..., last_submitted_at: _Optional[_Union[Timestamp, _Mapping]] = ..., last_landed_at: _Optional[_Union[Timestamp, _Mapping]] = ..., sol_lamports: _Optional[int] = ..., sol_balance_as_of: _Optional[_Union[Timestamp, _Mapping]] = ..., p50_rtt_micros: _Optional[int] = ..., p99_rtt_micros: _Optional[int] = ..., rtt_samples: _Optional[int] = ..., series: _Optional[_Iterable[_Union[QuoterSeriesBucket, _Mapping]]] = ...) -> None: ...

class QuoterSession(_message.Message):
    __slots__ = ("session_id", "quoter", "connected_at", "last_seen", "ip", "sdk", "proto_rev", "rtt_micros", "drift_micros", "region", "server_instance", "session_lat_lng", "server_lat_lng", "last_submitted_at", "last_landed_at")
    SESSION_ID_FIELD_NUMBER: _ClassVar[int]
    QUOTER_FIELD_NUMBER: _ClassVar[int]
    CONNECTED_AT_FIELD_NUMBER: _ClassVar[int]
    LAST_SEEN_FIELD_NUMBER: _ClassVar[int]
    IP_FIELD_NUMBER: _ClassVar[int]
    SDK_FIELD_NUMBER: _ClassVar[int]
    PROTO_REV_FIELD_NUMBER: _ClassVar[int]
    RTT_MICROS_FIELD_NUMBER: _ClassVar[int]
    DRIFT_MICROS_FIELD_NUMBER: _ClassVar[int]
    REGION_FIELD_NUMBER: _ClassVar[int]
    SERVER_INSTANCE_FIELD_NUMBER: _ClassVar[int]
    SESSION_LAT_LNG_FIELD_NUMBER: _ClassVar[int]
    SERVER_LAT_LNG_FIELD_NUMBER: _ClassVar[int]
    LAST_SUBMITTED_AT_FIELD_NUMBER: _ClassVar[int]
    LAST_LANDED_AT_FIELD_NUMBER: _ClassVar[int]
    session_id: str
    quoter: str
    connected_at: Timestamp
    last_seen: Timestamp
    ip: str
    sdk: str
    proto_rev: str
    rtt_micros: int
    drift_micros: int
    region: str
    server_instance: str
    session_lat_lng: LatLng
    server_lat_lng: LatLng
    last_submitted_at: Timestamp
    last_landed_at: Timestamp
    def __init__(self, session_id: _Optional[str] = ..., quoter: _Optional[str] = ..., connected_at: _Optional[_Union[Timestamp, _Mapping]] = ..., last_seen: _Optional[_Union[Timestamp, _Mapping]] = ..., ip: _Optional[str] = ..., sdk: _Optional[str] = ..., proto_rev: _Optional[str] = ..., rtt_micros: _Optional[int] = ..., drift_micros: _Optional[int] = ..., region: _Optional[str] = ..., server_instance: _Optional[str] = ..., session_lat_lng: _Optional[_Union[LatLng, _Mapping]] = ..., server_lat_lng: _Optional[_Union[LatLng, _Mapping]] = ..., last_submitted_at: _Optional[_Union[Timestamp, _Mapping]] = ..., last_landed_at: _Optional[_Union[Timestamp, _Mapping]] = ...) -> None: ...

class ListQuotingAuthoritiesRequest(_message.Message):
    __slots__ = ("quoter",)
    QUOTER_FIELD_NUMBER: _ClassVar[int]
    quoter: str
    def __init__(self, quoter: _Optional[str] = ...) -> None: ...

class ListQuotingAuthoritiesResponse(_message.Message):
    __slots__ = ("authorities", "bucket_seconds", "series_start", "series_end")
    AUTHORITIES_FIELD_NUMBER: _ClassVar[int]
    BUCKET_SECONDS_FIELD_NUMBER: _ClassVar[int]
    SERIES_START_FIELD_NUMBER: _ClassVar[int]
    SERIES_END_FIELD_NUMBER: _ClassVar[int]
    authorities: _containers.RepeatedCompositeFieldContainer[QuotingAuthority]
    bucket_seconds: int
    series_start: Timestamp
    series_end: Timestamp
    def __init__(self, authorities: _Optional[_Iterable[_Union[QuotingAuthority, _Mapping]]] = ..., bucket_seconds: _Optional[int] = ..., series_start: _Optional[_Union[Timestamp, _Mapping]] = ..., series_end: _Optional[_Union[Timestamp, _Mapping]] = ...) -> None: ...

class ListQuoterSessionsRequest(_message.Message):
    __slots__ = ("quoter",)
    QUOTER_FIELD_NUMBER: _ClassVar[int]
    quoter: str
    def __init__(self, quoter: _Optional[str] = ...) -> None: ...

class ListQuoterSessionsResponse(_message.Message):
    __slots__ = ("sessions",)
    SESSIONS_FIELD_NUMBER: _ClassVar[int]
    sessions: _containers.RepeatedCompositeFieldContainer[QuoterSession]
    def __init__(self, sessions: _Optional[_Iterable[_Union[QuoterSession, _Mapping]]] = ...) -> None: ...

class QuoterSeriesBucket(_message.Message):
    __slots__ = ("ts", "rtt_samples", "p50_rtt_micros", "p99_rtt_micros", "quotes", "transactions_sent", "transactions_landed", "transactions_failed", "land_samples", "p50_land_micros", "p99_land_micros")
    TS_FIELD_NUMBER: _ClassVar[int]
    RTT_SAMPLES_FIELD_NUMBER: _ClassVar[int]
    P50_RTT_MICROS_FIELD_NUMBER: _ClassVar[int]
    P99_RTT_MICROS_FIELD_NUMBER: _ClassVar[int]
    QUOTES_FIELD_NUMBER: _ClassVar[int]
    TRANSACTIONS_SENT_FIELD_NUMBER: _ClassVar[int]
    TRANSACTIONS_LANDED_FIELD_NUMBER: _ClassVar[int]
    TRANSACTIONS_FAILED_FIELD_NUMBER: _ClassVar[int]
    LAND_SAMPLES_FIELD_NUMBER: _ClassVar[int]
    P50_LAND_MICROS_FIELD_NUMBER: _ClassVar[int]
    P99_LAND_MICROS_FIELD_NUMBER: _ClassVar[int]
    ts: Timestamp
    rtt_samples: int
    p50_rtt_micros: int
    p99_rtt_micros: int
    quotes: int
    transactions_sent: int
    transactions_landed: int
    transactions_failed: int
    land_samples: int
    p50_land_micros: int
    p99_land_micros: int
    def __init__(self, ts: _Optional[_Union[Timestamp, _Mapping]] = ..., rtt_samples: _Optional[int] = ..., p50_rtt_micros: _Optional[int] = ..., p99_rtt_micros: _Optional[int] = ..., quotes: _Optional[int] = ..., transactions_sent: _Optional[int] = ..., transactions_landed: _Optional[int] = ..., transactions_failed: _Optional[int] = ..., land_samples: _Optional[int] = ..., p50_land_micros: _Optional[int] = ..., p99_land_micros: _Optional[int] = ...) -> None: ...

class BlockhashEvent(_message.Message):
    __slots__ = ("blockhash", "recommended_cu_price", "ts", "last_valid_block_height")
    BLOCKHASH_FIELD_NUMBER: _ClassVar[int]
    RECOMMENDED_CU_PRICE_FIELD_NUMBER: _ClassVar[int]
    TS_FIELD_NUMBER: _ClassVar[int]
    LAST_VALID_BLOCK_HEIGHT_FIELD_NUMBER: _ClassVar[int]
    blockhash: Blockhash
    recommended_cu_price: int
    ts: Timestamp
    last_valid_block_height: int
    def __init__(self, blockhash: _Optional[_Union[Blockhash, _Mapping]] = ..., recommended_cu_price: _Optional[int] = ..., ts: _Optional[_Union[Timestamp, _Mapping]] = ..., last_valid_block_height: _Optional[int] = ...) -> None: ...

class SlotEvent(_message.Message):
    __slots__ = ("slot", "ts")
    SLOT_FIELD_NUMBER: _ClassVar[int]
    TS_FIELD_NUMBER: _ClassVar[int]
    slot: int
    ts: Timestamp
    def __init__(self, slot: _Optional[int] = ..., ts: _Optional[_Union[Timestamp, _Mapping]] = ...) -> None: ...

class LeaderEvent(_message.Message):
    __slots__ = ("start_slot", "end_slot", "tpu_ip", "tpu_quic_port", "ts")
    START_SLOT_FIELD_NUMBER: _ClassVar[int]
    END_SLOT_FIELD_NUMBER: _ClassVar[int]
    TPU_IP_FIELD_NUMBER: _ClassVar[int]
    TPU_QUIC_PORT_FIELD_NUMBER: _ClassVar[int]
    TS_FIELD_NUMBER: _ClassVar[int]
    start_slot: int
    end_slot: int
    tpu_ip: str
    tpu_quic_port: int
    ts: Timestamp
    def __init__(self, start_slot: _Optional[int] = ..., end_slot: _Optional[int] = ..., tpu_ip: _Optional[str] = ..., tpu_quic_port: _Optional[int] = ..., ts: _Optional[_Union[Timestamp, _Mapping]] = ...) -> None: ...

class TxAckEvent(_message.Message):
    __slots__ = ("signature", "ts")
    SIGNATURE_FIELD_NUMBER: _ClassVar[int]
    TS_FIELD_NUMBER: _ClassVar[int]
    signature: str
    ts: Timestamp
    def __init__(self, signature: _Optional[str] = ..., ts: _Optional[_Union[Timestamp, _Mapping]] = ...) -> None: ...

class TxLandedEvent(_message.Message):
    __slots__ = ("signature", "slot", "ts")
    SIGNATURE_FIELD_NUMBER: _ClassVar[int]
    SLOT_FIELD_NUMBER: _ClassVar[int]
    TS_FIELD_NUMBER: _ClassVar[int]
    signature: str
    slot: int
    ts: Timestamp
    def __init__(self, signature: _Optional[str] = ..., slot: _Optional[int] = ..., ts: _Optional[_Union[Timestamp, _Mapping]] = ...) -> None: ...

class TxFailedEvent(_message.Message):
    __slots__ = ("signature", "reason", "ts")
    SIGNATURE_FIELD_NUMBER: _ClassVar[int]
    REASON_FIELD_NUMBER: _ClassVar[int]
    TS_FIELD_NUMBER: _ClassVar[int]
    signature: str
    reason: str
    ts: Timestamp
    def __init__(self, signature: _Optional[str] = ..., reason: _Optional[str] = ..., ts: _Optional[_Union[Timestamp, _Mapping]] = ...) -> None: ...

class TxStatusEvent(_message.Message):
    __slots__ = ("ack", "landed", "failed")
    ACK_FIELD_NUMBER: _ClassVar[int]
    LANDED_FIELD_NUMBER: _ClassVar[int]
    FAILED_FIELD_NUMBER: _ClassVar[int]
    ack: TxAckEvent
    landed: TxLandedEvent
    failed: TxFailedEvent
    def __init__(self, ack: _Optional[_Union[TxAckEvent, _Mapping]] = ..., landed: _Optional[_Union[TxLandedEvent, _Mapping]] = ..., failed: _Optional[_Union[TxFailedEvent, _Mapping]] = ...) -> None: ...

class SubmitTxRequest(_message.Message):
    __slots__ = ("transaction", "client_sent_at")
    TRANSACTION_FIELD_NUMBER: _ClassVar[int]
    CLIENT_SENT_AT_FIELD_NUMBER: _ClassVar[int]
    transaction: bytes
    client_sent_at: Timestamp
    def __init__(self, transaction: _Optional[bytes] = ..., client_sent_at: _Optional[_Union[Timestamp, _Mapping]] = ...) -> None: ...

class SubmitTxResponse(_message.Message):
    __slots__ = ("signature", "ts", "server_replied_at")
    SIGNATURE_FIELD_NUMBER: _ClassVar[int]
    TS_FIELD_NUMBER: _ClassVar[int]
    SERVER_REPLIED_AT_FIELD_NUMBER: _ClassVar[int]
    signature: str
    ts: Timestamp
    server_replied_at: Timestamp
    def __init__(self, signature: _Optional[str] = ..., ts: _Optional[_Union[Timestamp, _Mapping]] = ..., server_replied_at: _Optional[_Union[Timestamp, _Mapping]] = ...) -> None: ...

class GetSponsoredPayersRequest(_message.Message):
    __slots__ = ()
    def __init__(self) -> None: ...

class GetSponsoredPayersResponse(_message.Message):
    __slots__ = ("payers",)
    PAYERS_FIELD_NUMBER: _ClassVar[int]
    payers: _containers.RepeatedScalarFieldContainer[str]
    def __init__(self, payers: _Optional[_Iterable[str]] = ...) -> None: ...

class SubscribeBlockhashRequest(_message.Message):
    __slots__ = ()
    def __init__(self) -> None: ...

class SubscribeSlotsRequest(_message.Message):
    __slots__ = ()
    def __init__(self) -> None: ...

class SubscribeLeadersRequest(_message.Message):
    __slots__ = ()
    def __init__(self) -> None: ...

class SubscribeTxStatusRequest(_message.Message):
    __slots__ = ()
    def __init__(self) -> None: ...

class SpreadProtectEvent(_message.Message):
    __slots__ = ("reset_state", "widen_window")
    RESET_STATE_FIELD_NUMBER: _ClassVar[int]
    WIDEN_WINDOW_FIELD_NUMBER: _ClassVar[int]
    reset_state: ResetState
    widen_window: WidenWindow
    def __init__(self, reset_state: _Optional[_Union[ResetState, _Mapping]] = ..., widen_window: _Optional[_Union[WidenWindow, _Mapping]] = ...) -> None: ...

class ResetState(_message.Message):
    __slots__ = ("default_spread_mult",)
    DEFAULT_SPREAD_MULT_FIELD_NUMBER: _ClassVar[int]
    default_spread_mult: Decimal
    def __init__(self, default_spread_mult: _Optional[_Union[Decimal, _Mapping]] = ...) -> None: ...

class WidenWindow(_message.Message):
    __slots__ = ("start_slot", "end_slot", "spread_mult", "ts")
    START_SLOT_FIELD_NUMBER: _ClassVar[int]
    END_SLOT_FIELD_NUMBER: _ClassVar[int]
    SPREAD_MULT_FIELD_NUMBER: _ClassVar[int]
    TS_FIELD_NUMBER: _ClassVar[int]
    start_slot: int
    end_slot: int
    spread_mult: Decimal
    ts: Timestamp
    def __init__(self, start_slot: _Optional[int] = ..., end_slot: _Optional[int] = ..., spread_mult: _Optional[_Union[Decimal, _Mapping]] = ..., ts: _Optional[_Union[Timestamp, _Mapping]] = ...) -> None: ...

class SubscribeSpreadProtectRequest(_message.Message):
    __slots__ = ()
    def __init__(self) -> None: ...

class Candle(_message.Message):
    __slots__ = ("ts", "open", "high", "low", "close", "volume")
    TS_FIELD_NUMBER: _ClassVar[int]
    OPEN_FIELD_NUMBER: _ClassVar[int]
    HIGH_FIELD_NUMBER: _ClassVar[int]
    LOW_FIELD_NUMBER: _ClassVar[int]
    CLOSE_FIELD_NUMBER: _ClassVar[int]
    VOLUME_FIELD_NUMBER: _ClassVar[int]
    ts: Timestamp
    open: Decimal
    high: Decimal
    low: Decimal
    close: Decimal
    volume: Decimal
    def __init__(self, ts: _Optional[_Union[Timestamp, _Mapping]] = ..., open: _Optional[_Union[Decimal, _Mapping]] = ..., high: _Optional[_Union[Decimal, _Mapping]] = ..., low: _Optional[_Union[Decimal, _Mapping]] = ..., close: _Optional[_Union[Decimal, _Mapping]] = ..., volume: _Optional[_Union[Decimal, _Mapping]] = ...) -> None: ...

class GetFillsRequest(_message.Message):
    __slots__ = ("pair", "start", "end", "limit")
    PAIR_FIELD_NUMBER: _ClassVar[int]
    START_FIELD_NUMBER: _ClassVar[int]
    END_FIELD_NUMBER: _ClassVar[int]
    LIMIT_FIELD_NUMBER: _ClassVar[int]
    pair: Pair
    start: Timestamp
    end: Timestamp
    limit: int
    def __init__(self, pair: _Optional[_Union[Pair, _Mapping]] = ..., start: _Optional[_Union[Timestamp, _Mapping]] = ..., end: _Optional[_Union[Timestamp, _Mapping]] = ..., limit: _Optional[int] = ...) -> None: ...

class GetFillsResponse(_message.Message):
    __slots__ = ("fills",)
    FILLS_FIELD_NUMBER: _ClassVar[int]
    fills: _containers.RepeatedCompositeFieldContainer[FillEvent]
    def __init__(self, fills: _Optional[_Iterable[_Union[FillEvent, _Mapping]]] = ...) -> None: ...

class GetCandlesRequest(_message.Message):
    __slots__ = ("pair", "interval", "start", "end")
    PAIR_FIELD_NUMBER: _ClassVar[int]
    INTERVAL_FIELD_NUMBER: _ClassVar[int]
    START_FIELD_NUMBER: _ClassVar[int]
    END_FIELD_NUMBER: _ClassVar[int]
    pair: Pair
    interval: CandleInterval
    start: Timestamp
    end: Timestamp
    def __init__(self, pair: _Optional[_Union[Pair, _Mapping]] = ..., interval: _Optional[_Union[CandleInterval, str]] = ..., start: _Optional[_Union[Timestamp, _Mapping]] = ..., end: _Optional[_Union[Timestamp, _Mapping]] = ...) -> None: ...

class GetCandlesResponse(_message.Message):
    __slots__ = ("candles",)
    CANDLES_FIELD_NUMBER: _ClassVar[int]
    candles: _containers.RepeatedCompositeFieldContainer[Candle]
    def __init__(self, candles: _Optional[_Iterable[_Union[Candle, _Mapping]]] = ...) -> None: ...

class PageTheTeamRequest(_message.Message):
    __slots__ = ("message",)
    MESSAGE_FIELD_NUMBER: _ClassVar[int]
    message: str
    def __init__(self, message: _Optional[str] = ...) -> None: ...

class PageTheTeamResponse(_message.Message):
    __slots__ = ("page_id", "received_at")
    PAGE_ID_FIELD_NUMBER: _ClassVar[int]
    RECEIVED_AT_FIELD_NUMBER: _ClassVar[int]
    page_id: str
    received_at: Timestamp
    def __init__(self, page_id: _Optional[str] = ..., received_at: _Optional[_Union[Timestamp, _Mapping]] = ...) -> None: ...

class QuoteUpdate(_message.Message):
    __slots__ = ("spot_id", "block_time", "slot", "signature", "instruction_index", "leg_index", "maker_id", "quoter", "strategy", "enabled", "soft_max_balance", "payload_json")
    SPOT_ID_FIELD_NUMBER: _ClassVar[int]
    BLOCK_TIME_FIELD_NUMBER: _ClassVar[int]
    SLOT_FIELD_NUMBER: _ClassVar[int]
    SIGNATURE_FIELD_NUMBER: _ClassVar[int]
    INSTRUCTION_INDEX_FIELD_NUMBER: _ClassVar[int]
    LEG_INDEX_FIELD_NUMBER: _ClassVar[int]
    MAKER_ID_FIELD_NUMBER: _ClassVar[int]
    QUOTER_FIELD_NUMBER: _ClassVar[int]
    STRATEGY_FIELD_NUMBER: _ClassVar[int]
    ENABLED_FIELD_NUMBER: _ClassVar[int]
    SOFT_MAX_BALANCE_FIELD_NUMBER: _ClassVar[int]
    PAYLOAD_JSON_FIELD_NUMBER: _ClassVar[int]
    spot_id: int
    block_time: Timestamp
    slot: int
    signature: str
    instruction_index: int
    leg_index: int
    maker_id: int
    quoter: str
    strategy: QuoteUpdateKind
    enabled: bool
    soft_max_balance: int
    payload_json: str
    def __init__(self, spot_id: _Optional[int] = ..., block_time: _Optional[_Union[Timestamp, _Mapping]] = ..., slot: _Optional[int] = ..., signature: _Optional[str] = ..., instruction_index: _Optional[int] = ..., leg_index: _Optional[int] = ..., maker_id: _Optional[int] = ..., quoter: _Optional[str] = ..., strategy: _Optional[_Union[QuoteUpdateKind, str]] = ..., enabled: bool = ..., soft_max_balance: _Optional[int] = ..., payload_json: _Optional[str] = ...) -> None: ...

class SubscribeQuotesRequest(_message.Message):
    __slots__ = ("spot_ids", "quoters")
    SPOT_IDS_FIELD_NUMBER: _ClassVar[int]
    QUOTERS_FIELD_NUMBER: _ClassVar[int]
    spot_ids: _containers.RepeatedScalarFieldContainer[int]
    quoters: _containers.RepeatedScalarFieldContainer[str]
    def __init__(self, spot_ids: _Optional[_Iterable[int]] = ..., quoters: _Optional[_Iterable[str]] = ...) -> None: ...

class ListRecentQuotesRequest(_message.Message):
    __slots__ = ("spot_ids", "quoters", "start", "end", "limit")
    SPOT_IDS_FIELD_NUMBER: _ClassVar[int]
    QUOTERS_FIELD_NUMBER: _ClassVar[int]
    START_FIELD_NUMBER: _ClassVar[int]
    END_FIELD_NUMBER: _ClassVar[int]
    LIMIT_FIELD_NUMBER: _ClassVar[int]
    spot_ids: _containers.RepeatedScalarFieldContainer[int]
    quoters: _containers.RepeatedScalarFieldContainer[str]
    start: Timestamp
    end: Timestamp
    limit: int
    def __init__(self, spot_ids: _Optional[_Iterable[int]] = ..., quoters: _Optional[_Iterable[str]] = ..., start: _Optional[_Union[Timestamp, _Mapping]] = ..., end: _Optional[_Union[Timestamp, _Mapping]] = ..., limit: _Optional[int] = ...) -> None: ...

class ListRecentQuotesResponse(_message.Message):
    __slots__ = ("quotes",)
    QUOTES_FIELD_NUMBER: _ClassVar[int]
    quotes: _containers.RepeatedCompositeFieldContainer[QuoteUpdate]
    def __init__(self, quotes: _Optional[_Iterable[_Union[QuoteUpdate, _Mapping]]] = ...) -> None: ...

class GetQuoteRequest(_message.Message):
    __slots__ = ("signature", "instruction_index", "leg_index")
    SIGNATURE_FIELD_NUMBER: _ClassVar[int]
    INSTRUCTION_INDEX_FIELD_NUMBER: _ClassVar[int]
    LEG_INDEX_FIELD_NUMBER: _ClassVar[int]
    signature: str
    instruction_index: int
    leg_index: int
    def __init__(self, signature: _Optional[str] = ..., instruction_index: _Optional[int] = ..., leg_index: _Optional[int] = ...) -> None: ...

class GetQuoteResponse(_message.Message):
    __slots__ = ("quote",)
    QUOTE_FIELD_NUMBER: _ClassVar[int]
    quote: QuoteUpdate
    def __init__(self, quote: _Optional[_Union[QuoteUpdate, _Mapping]] = ...) -> None: ...
