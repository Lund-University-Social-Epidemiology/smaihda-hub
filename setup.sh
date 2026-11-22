#!/usr/bin/env bash
# setup.sh: prepares an environment for smaihda-hub and records the versions in use.
#   - checks that the engine submodule is present at the pinned commit
#   - installs R and lme4 if absent (Debian or Ubuntu, with apt-get; elsewhere it stops and says what is missing)
#   - installs the Python packages of requirements.txt if absent
#   - installs Chromium for Playwright, the Carlito font and pdftoppm (poppler-utils) if absent (the report sheet
#     is rendered to PDF with them, and pdftoppm writes its PNG previews)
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
if ! python3 -c 'import numpy, scipy, pandas, matplotlib, openpyxl, yaml, docx, playwright' >/dev/null 2>&1; then
  python3 -m pip install -q -r requirements.txt || python3 -m pip install -q --break-system-packages -r requirements.txt
fi

# 4. Chromium for Playwright, pdftoppm and the Carlito font (the report sheet PDF and its previews;
#    run_analysis.py --no-pdf works without them)
if ! python3 -c 'from playwright.sync_api import sync_playwright as s; p = s().start(); p.chromium.launch().close(); p.stop()' >/dev/null 2>&1; then
  python3 -m playwright install --with-deps chromium || python3 -m playwright install chromium
fi
if ! command -v pdftoppm >/dev/null 2>&1; then
  if command -v apt-get >/dev/null 2>&1; then
    DEBIAN_FRONTEND=noninteractive $SUDO apt-get install -y -qq poppler-utils
  else
    echo "setup.sh: pdftoppm (poppler-utils) is missing; install it, or run run_analysis.py with --no-pdf" >&2
  fi
fi
if ! fc-list 2>/dev/null | grep -qi carlito; then
  if command -v apt-get >/dev/null 2>&1; then
    DEBIAN_FRONTEND=noninteractive $SUDO apt-get install -y -qq fonts-crosextra-carlito
  else
    echo "setup.sh: the Carlito font is missing; the report sheet falls back to Liberation Sans" >&2
  fi
fi

# 5. Versions
{
  echo "date: $(date -u +%Y-%m-%dT%H:%M:%SZ)"
  echo "engine_commit: $ENGINE_COMMIT"
  echo "python: $(python3 -c 'import sys; print(sys.version.split()[0])')"
  python3 - <<'EOF'
import importlib
import importlib.metadata as md
for m, dist in (("numpy", "numpy"), ("scipy", "scipy"), ("pandas", "pandas"), ("matplotlib", "matplotlib"),
                ("openpyxl", "openpyxl"), ("yaml", "PyYAML"), ("docx", "python-docx"), ("playwright", "playwright")):
    try:
        print(f"{m}: {md.version(dist)}")
    except md.PackageNotFoundError:
        print(f"{m}: not installed")
EOF
  echo "R: $(Rscript -e 'cat(R.version$major, R.version$minor, sep = ".")')"
  echo "lme4: $(Rscript -e 'cat(as.character(packageVersion("lme4")))')"
} > environment_versions.txt
cat environment_versions.txt
