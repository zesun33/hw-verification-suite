"""Conservation at a packet boundary. Equal payloads retain their multiplicity."""
from collections import Counter


class EventLedger:
    def __init__(self):
        self.reset()

    def reset(self):
        self.pending = Counter()
        self.held = {}
        self.sent = 0
        self.received = 0

    def expect(self, packet):
        self.pending[packet] += 1
        self.sent += 1

    def receive(self, packet):
        if self.pending[packet] <= 0:
            raise AssertionError(f"unexpected or duplicate event 0x{packet:04x}")
        self.pending[packet] -= 1
        self.received += 1
        if not self.pending[packet]:
            del self.pending[packet]

    def handshake(self, port, valid, ready, payload):
        """Sample immediately before the active edge. Count only accepted offers."""
        if port in self.held and (not valid or self.held[port] != payload):
            raise AssertionError(f"{port} changed a stalled offer")
        if valid and not ready:
            self.held[port] = payload
        else:
            self.held.pop(port, None)
        return bool(valid and ready)

    def check_drained(self):
        if self.pending:
            raise AssertionError(f"missing events at drain {dict(self.pending)}")
        if self.held:
            raise AssertionError(f"offers still stalled at drain {self.held}")
