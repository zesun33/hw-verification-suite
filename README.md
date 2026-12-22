# hw-verification-suite

<!-- BEGIN GENERATED PROJECT GUIDE -->

## Purpose and first steps

Reuse Python testbench components for LIF neuron tiles and AER routing.

**Who it is for:** Verification engineers building LIF neuron or AER router testbenches.

**First task:** Inspect the LIF scoreboard and compare its expected membrane state with your design.

**What to expect:** Reusable Python drivers, monitors, scoreboards, and stimulus/coverage utilities.

**Current scope:** The PyUVM scoreboard checks spikes, refractory state and membrane values. Packet ledgers cover missing, duplicated and stalled events.

**Start here:** [LIF scoreboard](hw_verification/vip/lif/lif_scoreboard.py).

**Related projects:** [lif-spiking-core](https://github.com/zesun33/lif-spiking-core), [mcp-cocotb](https://github.com/zesun33/mcp-cocotb).

[Choose another project](https://github.com/zesun33/personal-projects/blob/main/GETTING_STARTED.md).
<!-- END GENERATED PROJECT GUIDE -->

## Verification IP

The [tile monitor](hw_verification/vip/lif/lif_monitor.py) samples actual configuration writes, axons and timestep requests at the rising edge. After the simulator settles, it reads the spike mask, refractory mask and signed membrane potential of each neuron. The [scoreboard](hw_verification/vip/lif/lif_scoreboard.py) advances an independent model for each sample, records differences and rejects a run with mismatches or no transactions. The test environment sets `scoreboard.reference` during connection. The model must implement `reset()`, `step(**inputs)` and writable threshold and rest settings. The [LIF tile model](https://github.com/zesun33/lif-spiking-core/blob/main/tests/golden_lif_model.py) supplies this interface.

The [AER ledger](hw_verification/vip/aer/ledger.py) accepts an expected packet for each modeled event. It counts equal payloads separately, checks that stalled offers retain valid and data, and rejects unexpected or undelivered packets. The routing predictor independently checks which port is correct for X-then-Y routing. The ledger alone cannot distinguish the order of identical payloads. Use a queue per source when order matters.

Poisson traffic generation, temporal assertions and cross coverage are in `hw_verification/vip`. Raw coverage includes structurally unreachable pairs for some parameter settings. Report configurations and reachable bins separately.

## Run the checks

Use Python 3.12 to match the container tests. The Python package requires Python 3.11+ because it depends on cocotb-coverage 2.0.

On Linux x86-64 with Podman, the full script uses a disposable copy of the shared package, tests and hash-pinned wheels. The image supplies Python 3.12, cocotb and pytest. Network access is needed only to acquire the image and wheels. Point `HW_VERIFY_WHEELS` at an existing wheel directory for offline verification.

```bash
podman pull ghcr.io/zesun33/verilog:v0.2.0
./scripts/verify.sh
```

Eight Python checks include four [negative and reset controls](tests/test_checkers.py). The export check verifies the public VIP symbols. Run the matching [lif-spiking-core](https://github.com/zesun33/lif-spiking-core) verification script for HDL integration. Keep the two checkouts beside each other or set `HW_VERIFICATION_ROOT` in the LIF checkout to this repository. It now requires the shared implementation. There is no silent fallback to a second scoreboard.

For a local Python environment with compatible dependencies installed, `python3 -m pytest -v tests/` runs the Python checks alone. The quick script checks syntax, package files and documentation.
