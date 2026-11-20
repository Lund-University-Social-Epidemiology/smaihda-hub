#!/usr/bin/env bash
# setup.sh: prepares an environment for smaihda-hub and records the versions in use.
#   - checks that the engine submodule is present at the pinned commit
#   - installs R and lme4 if absent (Debian or Ubuntu, with apt-get; elsewhere it stops and says what is missing)
#   - installs the Python packages of requirements.txt if absent
#   - writes the versions of Python, the Python packages, R and lme4 to environment_versions.txt
# Usage: bash setup.sh            (from the root of a clone made with --recurse-submodules)
set -euo pipefail
cd "$(dirname "$0")"

PINNED_ENGINE=1ec2dc474f74bae9e6f8060f2b075ee85328a6a8   # smaihda v1.10.0

# 1. Engine submodule
if [ ! -f engine/python/S2_File_smaihda_python.py ]; then
  git submodule update --init engine
fi
ENGINE_COMMIT=$(git -C engine rev-parse HEAD)
if [ "$ENGINE_COMMIT" != "$PINNED_ENGINE" ]; then
  echo "setup.sh: engine/ is at $ENGINE_COMMIT, not at the pinned commit $PINNED_ENGINE" >&2
  exit 1
fi

# 2. R and lme4
SUDO=""; [ "$(id -u)" -ne 0 ] && SUDO="sudo"
if ! command -v Rscript >/dev/null 2>&1 || ! Rscript -e 'quit(status = !requireNamespace("lme4", quietly = TRUE))' >/dev/null 2>&1; then
  if command -v apt-get >/dev/null 2>&1; then
    $SUDO apt-get update -qq
    DEBIAN_FRONTEND=noninteractive $SUDO apt-get install -y -qq r-base-core r-cran-lme4
  else
    echo "setup.sh: R with lme4 is required; install R and the package lme4, then run setup.sh again" >&2
    exit 1
  fi
fi

# 3. Python packages
if ! python3 -c 'import numpy, scipy, pandas, matplotlib, openpyxl, yaml, docx' >/dev/null 2>&1; then
  python3 -m pip install -q -r requirements.txt || python3 -m pip install -q --break-system-packages -r requirements.txt
fi

# 4. Versions
{
  echo "date: $(date -u +%Y-%m-%dT%H:%M:%SZ)"
  echo "engine_commit: $ENGINE_COMMIT"
  echo "python: $(python3 -c 'import sys; print(sys.version.split()[0])')"
  python3 - <<'EOF'
import importlib
for m in ("numpy", "scipy", "pandas", "matplotlib", "openpyxl", "yaml", "docx"):
    mod = importlib.import_module(m)
    print(f"{m}: {getattr(mod, '__version__', 'unknown')}")
EOF
  echo "R: $(Rscript -e 'cat(R.version$major, R.version$minor, sep = ".")')"
  echo "lme4: $(Rscript -e 'cat(as.character(packageVersion("lme4")))')"
} > environment_versions.txt
cat environment_versions.txt
