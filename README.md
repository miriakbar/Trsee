# Trsee

Tractor-mounted orchard scanning: count every tree and every visible fruit, then see it on a map.

This repository holds the product design work so far. There is no production code yet.

## What's here

| Folder | What it is | How to open |
| --- | --- | --- |
| `prototypes/phone-app/` | Clickable phone app: sign-in, tour, Home, Map (tap any tree), Blocks, Scan (driver presses Start once, End once) | Open `index.html` in a browser |
| `prototypes/tablet-driver/` | Tablet app for the tractor cab: driver taps their name, checks go green, Start, live GPS on a block map, End, scan saved | Open `index.html` in a browser |
| `prototypes/web-dashboard/` | Clickable web dashboard for the farm owner: Overview, Map with tree panel, Blocks and row analytics, Scans, Reports with export, Settings | Open `index.html` in a browser |
| `docs/product-vision-mvp-architecture.pdf` | Product vision, MVP scope for Feb–Mar 2027, roadmap, system architecture, admin panel, risks | Any PDF reader |
| `docs/trsee-product-journey.html` | End-to-end user journey map, gap review, and screenshot walkthrough (phone + web prototypes) | Open in a browser (images in `docs/product-journey/images/`) |
| `design/brand-board/` | Brand identity v0.1: logo, colour, type, voice | Source files of a Claude design canvas (`.dc.html`); see the live board link below |
| `design/archive/first-mockups/` | First static mockups, superseded by the prototypes | Kept for reference only |

All prototypes are single HTML files with no build step. They load fonts from Google Fonts; everything else is local.

All prototypes switch between Azerbaijani, Russian and English (sign-in screen or settings).

## Driver tablet prototype

`prototypes/tablet-driver/index.html` is the app on the tablet mounted in the tractor cab (landscape, 1280×800). The driver only starts and ends a scan. It shows no tree counts and no camera feed. The only live information is GPS: how good the fix is and where the tractor is on the block.

The flow:

1. **Who is driving?** The driver taps their name (Elvin or Rauf). There is no password.
2. **Ready.** The app picks the block from GPS and shows it on a plan of the farm. "Other block" lets the driver choose another one. Three checks turn green: camera unit, storage and GPS. Start stays locked until nothing blocks it.
3. **Recording.** The screen shows the elapsed time, GPS status and accuracy, and a block map with the tractor and its track. To end the scan the driver presses End and then confirms. The confirm button sits away from where End was, so a second accidental tap lands on "keep going".
4. **Scan saved.** A summary of the block, time and driver, plus upload status. The tablet only talks to the Trsee unit over the unit's own Wi‑Fi, and the unit sends the scan by itself over 4G or Wi‑Fi.

Problems appear in plain words with one thing to do: no GPS, weak GPS, camera unit not connected (recording pauses), storage low or full, and driving too fast.

The layout is built for gloves and sunlight: Start and End are 170 px tall or more, nothing tappable is smaller than 56 px, text is dark on white, and the map is a flat plan rather than satellite imagery, which washes out in glare. The block layout matches the phone and web prototypes.

**Demo controls** (bottom-left button) switch GPS, camera unit, storage, speed and upload signal to show each problem. Deep links for review: `?screen=ready|rec|done`, `&problem=gps,weak,unit,low,full,fast`, `&upload=wait|go|done`, `&lang=az|ru|en`, `&clean` to hide the demo button.

## Live versions

- Phone app: https://claude.ai/artifact/KWBVVfqZoER9eriBmXqXAf
- Web dashboard: https://claude.ai/artifact/Ej5Y79XkedHfUiEo8EFuhG
- Plan (editable doc): https://claude.ai/artifact/WCWy36mwmc1zLdWhKXxqWW
- Brand board: https://claude.ai/artifact/2fhvFd78pF1rz8zRgx97iF

## About the data

- Farm, blocks, numbers and people are sample data. Both apps show the same farm: Quba Orchard, 5.1 ha in 6 blocks, owned by Leyla Həsənova.
- Tree photos are real detection frames from the Trsee pilot (partnership one-pager).
- Maps load **Esri World Imagery** georeferenced to the **pilot orchard site** (~41.361°N, 48.512°E from design mockups), not a random tile center.
- **Field boundaries** default to **six strips you select on the pilot reference satellite** (`prototypes/shared/pilot-selected-fields.geojson` + `img/pilot-site.jpg` in each prototype). When that bundle is unavailable, maps fall back to **OpenStreetMap** polygons in the pilot bbox, then `quba-orchard-fields.geojson`. Refresh OSM outlines: `prototypes/web-dashboard/scripts/fetch-osm-fields.sh` (needs network). Offline Esri fallback: `scripts/fetch-satellite-quba.sh` → `img/satellite-quba.jpg`.

## Brand at a glance (v0.1, draft)

| Role | Colour |
| --- | --- |
| Orchard (primary) | `#1F5D3A` |
| Soil (text) | `#14201A` |
| Persimmon (accent) | `#E36F1E` |
| Leaf (tint) | `#DDEBD9` |
| Chalk (background) | `#F6F4EE` |

Type: Inter Tight (titles, numbers), Inter (UI), IBM Plex Mono (tree IDs such as `B03-R12-T047`).
