#!/usr/bin/env bash
# setup.sh: prepares an environment for smaihda-hub and records the versions in use.
#   - checks that the engine submodule is present at the pinned commit
#   - installs R and lme4 if absent (Debian or Ubuntu, with apt-get; elsewhere it stops and says what is missing)
#   - installs the Python packages of requirements.txt if absent
#   - installs Chromium for Playwright, the Carlito font and pdftoppm (poppler-utils) if absent (the report sheet
#     is rendered to PDF with them, and pdftoppm writes its PNG previews)
#   - writes the versions of Python, the Python packages, R and lme4 to environment_versions.txt
# Usage: bash setup.sh            (from the root of a clone made with --recurse-submodules)
#        bash setup.sh --check    (v1.3.0, V4: reports what is present and what is missing and writes
#                                  environment_versions.txt, but installs nothing; exit status 1 if anything is missing.
#                                  A review chat runs it first: an install needs Johan's explicit consent in the chat)
# R and lme4 are installed with --no-install-recommends (v1.3.0, V4; build chat 9: 50 packages in place of 784).
set -euo pipefail
cd "$(dirname "$0")"

CHECK=0
if [ "${1:-}" = "--check" ]; then
  CHECK=1
elif [ -n "${1:-}" ]; then
  echo "setup.sh: unknown option ${1}; use --check, or no option to install" >&2
  exit 2
fi
MISSING=()

PINNED_ENGINE=1ec2dc474f74bae9e6f8060f2b075ee85328a6a8   # smaihda v1.10.0

# 1. Engine submodule
if [ ! -f engine/python/S2_File_smaihda_python.py ]; then
  if [ $CHECK = 1 ]; then
    MISSING+=("the engine submodule (git submodule update --init engine)")
  else
    git submodule update --init engine
  fi
fi
ENGINE_COMMIT=$(git -C engine rev-parse HEAD 2>/dev/null || echo "none")
if [ "$ENGINE_COMMIT" != "$PINNED_ENGINE" ]; then
  echo "setup.sh: engine/ is at $ENGINE_COMMIT, not at the pinned commit $PINNED_ENGINE" >&2
  exit 1
fi

# 2. R and lme4
SUDO=""; [ "$(id -u)" -ne 0 ] && SUDO="sudo"
if ! command -v Rscript >/dev/null 2>&1 || ! Rscript -e 'quit(status = !requireNamespace("lme4", quietly = TRUE))' >/dev/null 2>&1; then
  if [ $CHECK = 1 ]; then
    command -v Rscript >/dev/null 2>&1 && MISSING+=("the R package lme4") || MISSING+=("R (Rscript) with the package lme4")
  elif command -v apt-get >/dev/null 2>&1; then
    $SUDO apt-get update -qq
    DEBIAN_FRONTEND=noninteractive $SUDO apt-get install -y -qq --no-install-recommends r-base-core r-cran-lme4
  else
    echo "setup.sh: R with lme4 is required; install R and the package lme4, then run setup.sh again" >&2
    exit 1
  fi
fi

# 3. Python packages
if ! python3 -c 'import numpy, scipy, pandas, matplotlib, openpyxl, yaml, docx, playwright' >/dev/null 2>&1; then
  if [ $CHECK = 1 ]; then
    MISSING+=("Python packages of requirements.txt")
  else
    python3 -m pip install -q -r requirements.txt || python3 -m pip install -q --break-system-packages -r requirements.txt
  fi
fi

# 4. Chromium for Playwright, pdftoppm and the Carlito font (the report sheet PDF and its previews;
#    run_analysis.py --no-pdf works without them)
if ! python3 -c 'from playwright.sync_api import sync_playwright as s; p = s().start(); p.chromium.launch().close(); p.stop()' >/dev/null 2>&1; then
  if [ $CHECK = 1 ]; then
    MISSING+=("Chromium for Playwright (python3 -m playwright install chromium)")
  else
    python3 -m playwright install --with-deps chromium || python3 -m playwright install chromium
  fi
fi
if ! command -v pdftoppm >/dev/null 2>&1 || ! command -v pdftotext >/dev/null 2>&1; then   # v1.5.0: pdftotext reads a published table (hub/pdf_table.py)
  if [ $CHECK = 1 ]; then
    MISSING+=("pdftoppm and pdftotext (poppler-utils)")
  elif command -v apt-get >/dev/null 2>&1; then
    DEBIAN_FRONTEND=noninteractive $SUDO apt-get install -y -qq --no-install-recommends poppler-utils
  else
    echo "setup.sh: pdftoppm (poppler-utils) is missing; install it, or run run_analysis.py with --no-pdf" >&2
  fi
fi
if ! fc-list 2>/dev/null | grep -i carlito >/dev/null; then   # grep -q would end the pipe early under pipefail
  if [ $CHECK = 1 ]; then
    echo "setup.sh --check: the Carlito font is missing; the report sheet falls back to Liberation Sans" >&2
  elif command -v apt-get >/dev/null 2>&1; then
    DEBIAN_FRONTEND=noninteractive $SUDO apt-get install -y -qq --no-install-recommends fonts-crosextra-carlito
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
  echo "R: $(Rscript -e 'cat(R.version$major, R.version$minor, sep = ".")' 2>/dev/null || echo "not installed")"
  echo "lme4: $(Rscript -e 'cat(as.character(packageVersion("lme4")))' 2>/dev/null || echo "not installed")"
} > environment_versions.txt
cat environment_versions.txt
if [ $CHECK = 1 ]; then
  if [ ${#MISSING[@]} -gt 0 ]; then
    echo "setup.sh --check: missing:" >&2
    for m in "${MISSING[@]}"; do echo "  - $m" >&2; done
    echo "setup.sh --check: nothing was installed; bash setup.sh installs it (with the user's consent)" >&2
    exit 1
  fi
  echo "setup.sh --check: everything is present; nothing was installed"
fi
