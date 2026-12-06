#!/usr/bin/env bash
# tests/run_tests.sh: runs the tests of smaihda-hub and writes TEST_REPORT.md at the root of the repository.
# Usage: bash tests/run_tests.sh [fast|golden|all] [--no-stress]   (default all; run bash setup.sh first)
# The golden ESS tests read the ESS stratum table from SMAIHDA_ESS_TABLE; without it they are skipped and say why.
set -uo pipefail
cd "$(dirname "$0")/.."
exec python3 tests/run_tests.py "${1:-all}" "${@:2}"
