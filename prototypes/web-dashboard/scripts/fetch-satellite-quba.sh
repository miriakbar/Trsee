#!/usr/bin/env bash
# Stitch Esri World Imagery tiles (Quba, AZ) into img/satellite-quba.jpg for offline demos.
# Requires: curl, ImageMagick (convert + montage)
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

W=270 H=370 M=160 PX=4
WIDTH=$(( (W + 2 * M) * PX ))
HEIGHT=$(( (H + 2 * M) * PX ))
LAT=41.362 LON=48.514 Z=16
ESRI="https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/${Z}"

tile_xy() { python3 - "$1" "$2" "$3" <<'PY'
import math,sys
lon,lat,z=float(sys.argv[1]),float(sys.argv[2]),int(sys.argv[3])
r=math.radians(lat)
x=int((lon+180)/360*2**z)
y=int((1-math.log(math.tan(r)+1/math.cos(r))/math.pi)/2*2**z)
print(x,y)
PY
}

TW=256
COLS=$(( (WIDTH + TW - 1) / TW ))
ROWS=$(( (HEIGHT + TW - 1) / TW ))
read -r CX CY < <(tile_xy "$LON" "$LAT" "$Z")
X0=$(( CX - COLS / 2 ))
Y0=$(( CY - ROWS / 2 ))

n=0
for ((row=0;row<ROWS;row++)); do
  for ((col=0;col<COLS;col++)); do
    y=$((Y0+row)); x=$((X0+col))
    curl -fsSL "${ESRI}/${y}/${x}" -o "${TMP}/t_${n}.jpg"
    n=$((n+1))
  done
done

montage "${TMP}"/t_*.jpg -tile "${COLS}x${ROWS}" -geometry 256x256+0+0 "${TMP}/mosaic.jpg"
convert "${TMP}/mosaic.jpg" -resize "${WIDTH}x${HEIGHT}!" "${ROOT}/img/satellite-quba.jpg"
echo "Wrote ${ROOT}/img/satellite-quba.jpg"