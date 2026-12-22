"""Negative controls for the same checks used by the simulation monitors."""
from types import SimpleNamespace

import pytest

from hw_verification.vip.aer import EventLedger
from hw_verification.vip.lif.lif_scoreboard import cycle_mismatch


def test_duplicate_and_missing_are_different_failures():
    events = EventLedger()
    events.expect(0x9040)
    events.expect(0x9080)
    events.receive(0x9040)
    with pytest.raises(AssertionError, match="duplicate"):
        events.receive(0x9040)
    with pytest.raises(AssertionError, match="missing"):
        events.check_drained()
    events.receive(0x9080)
    events.check_drained()


def test_multiplicity_and_reset():
    events = EventLedger()
    for _ in range(2):
        events.expect(0x9040)
    events.receive(0x9040)
    events.receive(0x9040)
    events.check_drained()
    events.expect(0x9840)
    events.reset()
    events.check_drained()
    with pytest.raises(AssertionError):
        events.receive(0x9840)


def test_offer_held_until_accepted():
    events = EventLedger()
    assert not events.handshake("east", True, False, 0x9040)
    with pytest.raises(AssertionError, match="stalled"):
        events.handshake("east", True, True, 0x9080)
    with pytest.raises(AssertionError, match="stalled"):
        events.handshake("east", False, False, 0)
    assert events.handshake("east", True, True, 0x9040)
    events.check_drained()


def test_bad_membrane_cannot_pass_a_matching_spike_count():
    model = SimpleNamespace(step=lambda **kwargs: ([1]+[0]*7, [10]+[0]*7, [1]+[0]*7))
    sample = SimpleNamespace(
        reset=False, inputs={}, threshold=100, rest=0, spike_mask=1,
        refractory_mask=1, membranes=[10]+[0]*7,
    )
    assert cycle_mismatch(model, sample) is None
    sample.membranes[0] += 1
    assert "membrane" in cycle_mismatch(model, sample)
