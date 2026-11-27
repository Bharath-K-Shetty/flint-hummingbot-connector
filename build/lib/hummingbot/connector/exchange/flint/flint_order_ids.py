"""Client order ids for Flint's OrderList model.

Flint requires client_order_id to strictly increase across every transaction
for a maker, including across process restarts (docs: /sdks/quoting,
"Sequence numbers"). Hummingbot's numeric id helper masks bits of a
host-hash-plus-nonce value, which does not guarantee that. We seed from wall
clock nanoseconds, like Flint's own SDKs, and never go backwards within a run.
"""
import threading
import time


class MonotonicOrderIdGenerator:
    U64_MAX = 2 ** 64 - 1

    def __init__(self, clock_ns=time.time_ns):
        self._clock_ns = clock_ns
        self._last = 0
        self._lock = threading.Lock()

    def next_id(self) -> int:
        with self._lock:
            candidate = max(self._clock_ns(), self._last + 1)
            if candidate > self.U64_MAX:
                raise OverflowError("client_order_id exceeded u64")
            self._last = candidate
            return candidate
