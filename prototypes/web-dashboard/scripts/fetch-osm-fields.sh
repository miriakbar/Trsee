#!/usr/bin/env bash
# Fetch orchard/farmland polygons from OSM (Quba pilot area) into shared GeoJSON.
# Requires: curl, python3
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
OUT="$ROOT/shared/quba-orchard-fields.geojson"
TMP="$(mktemp)"
trap 'rm -f "$TMP"' EXIT

S=41.358 W=48.506 N=41.364 E=48.517
Q="[out:json][timeout:60];(way[\"landuse\"=\"orchard\"](${S},${W},${N},${E});way[\"landuse\"=\"farmland\"](${S},${W},${N},${E}););out geom;"
curl -fsSL -X POST 'https://overpass-api.de/api/interpreter' --data-urlencode "data=${Q}" -o "$TMP"

python3 << PY
import json, math
data=json.load(open("$TMP"))
origin={"lat":41.35954,"lon":48.51049}
mlat=111320
mlon=mlat*math.cos(math.radians(origin["lat"]))
def ll2m(lat,lon):
    return ((lon-origin["lon"])*mlon,(lat-origin["lat"])*mlat)
ways=[]
for w in data.get("elements",[]):
    g=w.get("geometry") or []
    if len(g)<4: continue
    ring=[[n["lon"],n["lat"]] for n in g]
    if ring[0]!=ring[-1]: ring.append(ring[0])
    m=[ll2m(lat,lon) for lon,lat in ring]
    area=abs(sum(m[i][0]*m[i+1][1]-m[i+1][0]*m[i][1] for i in range(len(m)-1)))/2
    if area<2500 or area>120000: continue
    cx=sum(p[0] for p in m)/len(m); cy=sum(p[1] for p in m)/len(m)
    ways.append({"id":w["id"],"tags":w.get("tags",{}),"ring":ring,"area":area,"cx":cx,"cy":cy})
ways.sort(key=lambda w:(w["cy"],w["cx"]))
if len(ways)<4:
    raise SystemExit(f"Only {len(ways)} parcels found — widen bbox or check Overpass")
pick=ways[:6]
features=[]
for i,p in enumerate(pick,1):
    features.append({"type":"Feature","properties":{"block":i,"osm_id":p["id"],"landuse":p["tags"].get("landuse","orchard")},"geometry":{"type":"Polygon","coordinates":[p["ring"]]}})
fc={"type":"FeatureCollection","properties":{"name":"Quba Orchard OSM fields","farm_origin":origin,"source":"OpenStreetMap"},"features":features}
json.dump(fc,open("$OUT","w"),indent=2)
print(f"Wrote {len(features)} fields to $OUT")
PY