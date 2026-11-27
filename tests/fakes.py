"""In-memory stand-ins for Flint's SDK and gRPC services.

The fake backend behaves like Flint's OrderList model as documented: atomic
transactions, strictly increasing client_order_ids, cancelling an unknown id
reverts the transaction, and expired orders stop matching.
"""
import asyncio
from typing import Dict, List, Optional

from hummingbot.connector.exchange.flint.flint_quoting import OpKind, OpResult, OrderOp, Outcome, QuotingBackend
from hummingbot.connector.exchange.flint.proto import flint_api_pb2 as pb


def spot(spot_id, name, decimals, atoms_per_lot):
    return pb.SpotMetadata(id=pb.SpotId(id=spot_id), name=name, mint=f"mint{spot_id}",
                           program_id="FLiNTXPwppyoJabCoxc2uiiRygAHpmMXajiDXo2Ub1z",
                           decimals=decimals, atoms_per_lot=atoms_per_lot)


USDC = spot(0, "USDC", 6, 1)
USDT = spot(1, "USDT", 6, 1_000_000)
WIF = spot(7, "WIF", 6, 100_000)
BOME = spot(6, "BOME", 6, 100_000_000)


def listed(base, quote, fee_hbps=100, last=None):
    lp = pb.ListedPair(pair=pb.Pair(base_id=base.id.id, base=base.name, quote_id=quote.id.id, quote=quote.name,
                                    label=f"{base.name}/{quote.name}"),
                       base=base, quote=quote, fee_hbps=fee_hbps)
    if last:
        lp.last_price.value = last
    return lp


PAIRS = [listed(USDT, USDC, 1, "0.998823"), listed(WIF, USDC, 100, "0.13877"), listed(WIF, BOME, 100)]


class FakePublicClient:
    def __init__(self, pairs=PAIRS):
        self.pairs = pairs

    async def list_pairs(self):
        return list(self.pairs)

    async def get_l2_book(self, pair):
        return pb.L2SnapshotEvent(pair=pair, metadata=pb.PairMetadata(update_id=1))

    async def close(self):
        pass


class FakeMakerClient:
    def __init__(self):
        self.balances: List[pb.MakerBalanceEvent] = []
        self.decoded: Dict[str, List[pb.DecodedEvent]] = {}
        self.history: List[pb.MakerFillEvent] = []
        self.decode_calls = 0

    async def get_balances(self):
        return list(self.balances)

    async def get_fills(self, pairs, start_micros, limit=1000):
        return list(self.history)

    async def decode_transaction(self, signature):
        self.decode_calls += 1
        if signature not in self.decoded:
            raise RuntimeError("NOT_FOUND")
        return pb.GetDecodedTransactionResponse(signature=signature, events=self.decoded[signature])


class FakeBackend(QuotingBackend):
    def __init__(self, maker_id=42, slot=1_000):
        self.maker_id = maker_id
        self.slot = slot
        self.started = False
        self.transactions: List[List[OrderOp]] = []
        self.cancel_all_calls: List[str] = []
        self.resting: Dict[int, OrderOp] = {}
        self.last_client_order_id = 0
        self.next_outcome: Optional[OpResult] = None
        self.next_outcome_applies = False  # e.g. a timeout on a tx that actually landed
        self.commit_delay = 0.0

    async def start(self):
        self.started = True

    async def session_token(self):
        return "token"

    async def current_slot(self):
        return self.slot

    async def commit(self, market_label: str, ops: List[OrderOp]) -> OpResult:
        if self.commit_delay:
            await asyncio.sleep(self.commit_delay)
        self.transactions.append(list(ops))
        if self.next_outcome is not None:
            outcome, self.next_outcome = self.next_outcome, None
            if self.next_outcome_applies:
                self.next_outcome_applies = False
                for op in ops:
                    if op.kind is OpKind.PLACE:
                        self.resting[op.client_order_id] = op
                        self.last_client_order_id = op.client_order_id
            return outcome
        # Validate the whole tx first: it is atomic.
        for op in ops:
            if op.kind is OpKind.CANCEL and op.client_order_id not in self.resting:
                return OpResult(Outcome.FAILED, "OrderNotFound")
            if op.kind is OpKind.PLACE and op.client_order_id <= self.last_client_order_id:
                return OpResult(Outcome.FAILED, "OrderSequenceNotMonotonic")
        for op in ops:
            if op.kind is OpKind.CANCEL:
                self.resting.pop(op.client_order_id)
            else:
                self.resting[op.client_order_id] = op
                self.last_client_order_id = op.client_order_id
        return OpResult(Outcome.LANDED, signature=f"sig{len(self.transactions)}")

    async def cancel_all(self, market_label: str) -> OpResult:
        self.cancel_all_calls.append(market_label)
        for oid in [k for k, v in self.resting.items() if v.market_label == market_label]:
            self.resting.pop(oid)
        return OpResult(Outcome.LANDED)


def maker_fill(label, side, price, size, signature, base_id=7, quote_id=0, micros=1_800_000_000_000_000):
    b, q = label.split("/")
    return pb.MakerFillEvent(pair=pb.Pair(base_id=base_id, base=b, quote_id=quote_id, quote=q, label=label),
                             maker_id=pb.MakerId(id=42), side=side, price=pb.Decimal(value=str(price)),
                             size=pb.Decimal(value=str(size)), signature=signature, ts=pb.Timestamp(micros=micros))


def decoded_match(order_id, maker_id=42, price="0.139", size="10"):
    return pb.DecodedEvent(kind=pb.DECODED_EVENT_KIND_MATCH, maker_id=pb.MakerId(id=maker_id), order_id=str(order_id),
                           price=pb.Decimal(value=price), size=pb.Decimal(value=size))


def balance(spot_id, amount, soft_max=None):
    ev = pb.MakerBalanceEvent(maker_id=pb.MakerId(id=42), spot_id=pb.SpotId(id=spot_id),
                              balance=pb.Decimal(value=str(amount)))
    if soft_max is not None:
        ev.soft_max_balance.value = str(soft_max)
    return ev
