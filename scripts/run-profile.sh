#!/usr/bin/env bash
# Stage only selected sources. Never mount/relabel the whole portfolio.
set -euo pipefail
root=$(cd "$(dirname "$0")/.." && pwd)
image=ghcr.io/zesun33/verilog:v0.2.0
work=$(mktemp -d "${TMPDIR:-/tmp}/lif-regression.XXXXXXXX")
trap 'rm -rf -- "$work"' EXIT
stage_sources() {
    local source=$1
    shift
    tar -C "$source" --exclude=__pycache__ --exclude='*.pyc' -cf - "$@" |
        tar -C "$work" -xf -
}
stage_sources "$root" hw_verification requirements-verification.txt
case "${1:-}" in
    lif)
        stage_sources "$2" rtl tests scripts/regress.py
        command=(python3 scripts/regress.py "$3")
        ;;
    vip)
        stage_sources "$root" tests
        command=(python3 -m pytest -v tests/)
        ;;
    exports)
        command=(python3 -c 'from hw_verification.vip.common import PoissonSpikeGenerator, TemporalAssertionChecker
from hw_verification.vip.aer import AerPacketSeqItem, AerRouterScoreboard, EventLedger
from hw_verification.vip.lif import (LifTileDriver, LifTileMonitor, LifTileScoreboard,
 sample_stimulus_coverage, sample_egress_coverage, get_coverage_summary,
 TileConfigSequence, PoissonCRVSequence, DirectedCornerCoverageSequence)')
        ;;
    *) echo 'Expected lif <repo> <gate>, vip or exports' >&2; exit 2 ;;
esac

# Image ships Python 3.12, cocotb and pytest. Provision just the three wheels
# into this run's disposable directory, then take the simulator offline.
runtime=(podman run --rm --pull=never -v "$work:/verify:Z" -w /verify)
if [[ -n "${HW_VERIFY_WHEELS:-}" ]]; then
    cp -R "$HW_VERIFY_WHEELS" "$work/wheels"
else
    "${runtime[@]}" "$image" python3 -m pip download --disable-pip-version-check \
        --only-binary=:all: --require-hashes --no-deps -r requirements-verification.txt -d wheels
fi
"${runtime[@]}" --network=none "$image" bash -ec '
    python3 -m pip install --disable-pip-version-check --no-index --find-links=wheels \
        --only-binary=:all: --require-hashes --no-deps -r requirements-verification.txt --target deps
    export PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/verify/deps:/verify
    exec "$@"
' verification "${command[@]}"
