/* Trsee — georeferenced orchard field polygons (OSM / bundled GeoJSON) */
(function (global) {
  const MLAT = 111320;
  const OVERPASS = 'https://overpass-api.de/api/interpreter';
  const FIELD_URL = 'shared/quba-orchard-fields.geojson';
  const PILOT_FIELD_URL = 'shared/pilot-selected-fields.geojson';
  const OSM_BBOX = { south: 41.358, west: 48.506, north: 41.364, east: 48.517 };

  let FARM_ORIGIN = { lat: 41.35954, lon: 48.51049 };
  let mlon = MLAT * Math.cos((FARM_ORIGIN.lat * Math.PI) / 180);

  function setFarmOrigin(o) {
    FARM_ORIGIN = { lat: +o.lat, lon: +o.lon };
    mlon = MLAT * Math.cos((FARM_ORIGIN.lat * Math.PI) / 180);
  }

  function lonLatToMeters(lat, lon) {
    return {
      x: (lon - FARM_ORIGIN.lon) * mlon,
      y: (lat - FARM_ORIGIN.lat) * MLAT,
    };
  }

  function metersToLonLat(x, y) {
    return {
      lat: FARM_ORIGIN.lat + y / MLAT,
      lon: FARM_ORIGIN.lon + x / mlon,
    };
  }

  function ringAreaM2(ring) {
    const m = ring.map(([lon, lat]) => lonLatToMeters(lat, lon));
    let a = 0;
    for (let i = 0; i < m.length - 1; i++) a += m[i].x * m[i + 1].y - m[i + 1].x * m[i].y;
    return Math.abs(a) / 2;
  }

  function ringCentroid(ring) {
    const m = ring.map(([lon, lat]) => lonLatToMeters(lat, lon));
    const x = m.reduce((s, p) => s + p.x, 0) / m.length;
    const y = m.reduce((s, p) => s + p.y, 0) / m.length;
    return { x, y };
  }

  function wayToRing(way) {
    if (!way.geometry || way.geometry.length < 4) return null;
    const ring = way.geometry.map((n) => [n.lon, n.lat]);
    if (ring[0][0] !== ring[ring.length - 1][0] || ring[0][1] !== ring[ring.length - 1][1]) ring.push(ring[0]);
    return ring;
  }

  function selectSixParcels(ways) {
    const polys = ways
      .map((w) => ({ id: w.id, tags: w.tags || {}, ring: wayToRing(w) }))
      .filter((p) => p.ring && p.ring.length >= 4)
      .map((p) => ({ ...p, area: ringAreaM2(p.ring), c: ringCentroid(p.ring) }))
      .filter((p) => p.area > 2500 && p.area < 120000);
    if (polys.length < 3) return null;
    polys.sort((a, b) => a.c.y - b.c.y || a.c.x - b.c.x);
    if (polys.length === 6) return polys;
    // pick six whose centroids best cover a 2×3 grid (same order as sample blocks)
    const xs = polys.map((p) => p.c.x);
    const ys = polys.map((p) => p.c.y);
    const midX = (Math.min(...xs) + Math.max(...xs)) / 2;
    const yT = [...ys].sort((a, b) => a - b);
    const y1 = yT[Math.floor(yT.length / 3)];
    const y2 = yT[Math.floor((2 * yT.length) / 3)];
    const slots = [
      (p) => p.c.x < midX && p.c.y < y1,
      (p) => p.c.x >= midX && p.c.y < y1,
      (p) => p.c.x < midX && p.c.y >= y1 && p.c.y < y2,
      (p) => p.c.x >= midX && p.c.y >= y1 && p.c.y < y2,
      (p) => p.c.x < midX && p.c.y >= y2,
      (p) => p.c.x >= midX && p.c.y >= y2,
    ];
    const picked = [];
    const used = new Set();
    for (const test of slots) {
      const cand = polys.filter((p) => !used.has(p.id) && test(p)).sort((a, b) => b.area - a.area)[0];
      if (!cand) return polys.slice(0, 6);
      used.add(cand.id);
      picked.push(cand);
    }
    return picked;
  }

  async function fetchOsmParcels() {
    const q = `[out:json][timeout:25];(way["landuse"="orchard"](${OSM_BBOX.south},${OSM_BBOX.west},${OSM_BBOX.north},${OSM_BBOX.east});way["landuse"="farmland"](${OSM_BBOX.south},${OSM_BBOX.west},${OSM_BBOX.north},${OSM_BBOX.east}););out geom;`;
    const res = await fetch(OVERPASS, {
      method: 'POST',
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
      body: 'data=' + encodeURIComponent(q),
    });
    if (!res.ok) throw new Error('Overpass HTTP ' + res.status);
    const data = await res.json();
    const selected = selectSixParcels(data.elements || []);
    if (!selected || selected.length < 4) throw new Error('Not enough OSM field polygons in bbox');
    return selected.map((p, i) => ({
      block: i + 1,
      osm_id: p.id,
      landuse: (p.tags && p.tags.landuse) || 'orchard',
      ring: p.ring,
    }));
  }

  async function loadBundledFields() {
    const res = await fetch(FIELD_URL);
    if (!res.ok) throw new Error('GeoJSON missing');
    const gj = await res.json();
    if (gj.properties && gj.properties.farm_origin) setFarmOrigin(gj.properties.farm_origin);
    return (gj.features || []).map((f) => ({
      block: (f.properties && f.properties.block) || 0,
      osm_id: (f.properties && f.properties.osm_id) || 0,
      landuse: (f.properties && f.properties.landuse) || 'orchard',
      ring: f.geometry.coordinates[0],
    }));
  }

  function bboxOfRings(rings) {
    let minX = Infinity,
      minY = Infinity,
      maxX = -Infinity,
      maxY = -Infinity;
    for (const ring of rings) {
      for (const [lon, lat] of ring) {
        const { x, y } = lonLatToMeters(lat, lon);
        minX = Math.min(minX, x);
        minY = Math.min(minY, y);
        maxX = Math.max(maxX, x);
        maxY = Math.max(maxY, y);
      }
    }
    return { minX, minY, maxX, maxY };
  }

  function ringToFarmMeters(ring, coordSys, farmW, farmH) {
    if (coordSys === 'uv') {
      return ring.map(([u, v]) => ({ x: u * farmW, y: v * farmH }));
    }
    return ring.map(([lon, lat]) => lonLatToMeters(lat, lon));
  }

  function pointInPoly(x, y, poly) {
    if (!poly || poly.length < 3) return true;
    let inside = false;
    for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) {
      const xi = poly[i].x,
        yi = poly[i].y,
        xj = poly[j].x,
        yj = poly[j].y;
      if (yi > y !== yj > y && x < ((xj - xi) * (y - yi)) / (yj - yi) + xi) inside = !inside;
    }
    return inside;
  }

  function applyFieldsToFarm(BL, trees, parcels, coordSys, farmW, farmH) {
    parcels.sort((a, b) => a.block - b.block);
    const olds = BL.map((b) => ({ x: b.x, y: b.y, w: b.w, len: b.len }));
    parcels.forEach((p, i) => {
      const b = BL[i];
      if (!b) return;
      const cs = p.coord_sys || coordSys || 'lonlat';
      const poly = ringToFarmMeters(p.ring, cs, farmW, farmH);
      b.poly = poly;
      b.osmId = p.osm_id;
      let minX = Infinity,
        minY = Infinity,
        maxX = -Infinity,
        maxY = -Infinity;
      poly.forEach((pt) => {
        minX = Math.min(minX, pt.x);
        minY = Math.min(minY, pt.y);
        maxX = Math.max(maxX, pt.x);
        maxY = Math.max(maxY, pt.y);
      });
      b.x = minX;
      b.y = minY;
      b.w = maxX - minX - 2;
      b.len = maxY - minY - 6;
    });
    trees.forEach((t) => {
      const b = BL[t.b - 1];
      const o = olds[t.b - 1];
      if (!b || !o) return;
      const nx = (t.x - o.x) / (o.w + 2);
      const ny = (t.y - o.y) / (o.len + 6);
      t.x = b.x + nx * (b.w + 2);
      t.y = b.y + ny * (b.len + 6);
    });
    return parcels;
  }

  async function loadPilotFields(farmW, farmH) {
    const res = await fetch(PILOT_FIELD_URL);
    if (!res.ok) throw new Error('Pilot field GeoJSON missing');
    const gj = await res.json();
    const parcels = (gj.features || []).map((f) => ({
      block: (f.properties && f.properties.block) || 0,
      osm_id: 0,
      landuse: 'orchard',
      coord_sys: (gj.properties && gj.properties.coord_sys) || 'uv',
      ring: f.geometry.coordinates[0],
    }));
    if (parcels.length < 4) throw new Error('Pilot field set incomplete');
    return {
      source: 'pilot',
      pilotSatellite: (gj.properties && gj.properties.satellite_asset) || 'img/pilot-site.jpg',
      parcels,
    };
  }

  async function loadFieldPolygons(BL, trees, farmW, farmH) {
    try {
      const pilot = await loadPilotFields(farmW, farmH);
      applyFieldsToFarm(BL, trees, pilot.parcels, 'uv', farmW, farmH);
      return pilot;
    } catch (e) {
      console.warn('Pilot selected fields not used:', e);
    }
    let parcels = null;
    let source = 'bundled';
    try {
      parcels = await fetchOsmParcels();
      source = 'osm';
    } catch (err) {
      console.warn('OSM field fetch failed, using bundled polygons.', err);
      parcels = await loadBundledFields();
    }
    applyFieldsToFarm(BL, trees, parcels, 'lonlat', farmW, farmH);
    return { source, parcels, bounds: bboxOfRings(parcels.map((p) => p.ring)) };
  }

  function drawFieldPolygons(ctx, BL, TX, TY, S, style) {
    BL.forEach((b) => {
      if (!b.poly || b.poly.length < 3) return;
      ctx.beginPath();
      b.poly.forEach((p, i) => {
        const x = TX + p.x * S;
        const y = TY + p.y * S;
        if (i) ctx.lineTo(x, y);
        else ctx.moveTo(x, y);
      });
      ctx.closePath();
      if (style.fill) {
        ctx.fillStyle = style.fill;
        ctx.fill();
      }
      ctx.strokeStyle = style.stroke || 'rgba(255,255,255,0.7)';
      ctx.lineWidth = style.lineWidth || 2;
      ctx.stroke();
    });
  }

  global.TrseeFields = {
    FARM_ORIGIN: () => FARM_ORIGIN,
    setFarmOrigin,
    lonLatToMeters,
    metersToLonLat,
    loadFieldPolygons,
    drawFieldPolygons,
    pointInPoly,
    OSM_BBOX,
  };
})(typeof window !== 'undefined' ? window : globalThis);