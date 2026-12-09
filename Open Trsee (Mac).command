#!/bin/bash
cd "$(dirname "$0")" || exit 1
if command -v python3 >/dev/null 2>&1 && python3 --version >/dev/null 2>&1; then
  python3 serve.py
else
  echo
  echo "  Python 3 is needed to open Trsee."
  echo "  Install it one of two ways, then double-click this file again:"
  echo "    - Open Terminal and run:  xcode-select --install"
  echo "    - Or download it from https://www.python.org/downloads/"
  echo
  read -r -p "  Press Return to close."
fi
