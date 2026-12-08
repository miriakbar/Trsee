#!/usr/bin/env bash
# Serve the product journey HTML + screenshots. Run from repo root.
set -e
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT/prototypes/web-dashboard"
PORT="${PORT:-8081}"
echo "Product journey: http://localhost:${PORT}/trsee-product-journey.html"
echo "Web dashboard:     http://localhost:${PORT}/"
exec python3 -m http.server "$PORT"