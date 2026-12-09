# Trsee

Tractor-mounted orchard scanning: count every tree and every visible fruit, then see it on a map.

This repository holds the product design work so far. There is no production code yet.

## Open everything on your computer

Everything runs from your own computer. Nothing gets published online.

**Download and double-click**

1. Download the ZIP. To get every prototype and document, including the ones still in open pull requests, use [this link](https://github.com/miriakbar/Trsee/archive/refs/heads/cursor/all-in-one-preview-1282.zip) (you need to be signed in to GitHub). For any other branch, pick it in the branch menu on GitHub, then click **Code > Download ZIP**.
2. Unzip it. On Windows, right-click the ZIP and choose **Extract All** (the launcher won't work from inside the ZIP). On a Mac, Safari usually unzips it for you.
3. Open the unzipped folder and double-click:
   - Windows: **Open Trsee (Windows)**
   - Mac: **Open Trsee (Mac)**
   - Linux: `open-trsee.sh`

A small terminal window opens and your browser shows a page listing everything. Keep the terminal window open while you look around, and close it when you're done.

The first time, your computer may warn you because the launcher isn't from a known developer:

- **Windows** ("Windows protected your PC"): click **More info**, then **Run anyway**.
- **Mac** ("can't be opened because it is from an unidentified developer"): right-click the file, choose **Open**, then **Open** again. On macOS 15 and later, if there's no Open button, go to **System Settings > Privacy & Security**, scroll down and click **Open Anyway**.

The launchers need Python 3. Macs usually have it already. If it's missing, the launcher tells you how to install it (on Windows, get it from [python.org](https://www.python.org/downloads/) and tick "Add python.exe to PATH" during setup).

**With git instead**

```
git clone https://github.com/miriakbar/Trsee.git
cd Trsee
python3 serve.py
```

On Windows, use `py serve.py`. The page opens at http://127.0.0.1:8000 (or the next free port). Press Ctrl+C in the terminal to stop.

## What's here

| Folder | What it is | How to open |
| --- | --- | --- |
| `prototypes/phone-app/` | Clickable phone app: sign-in, tour, Home, Map (tap any tree), Blocks, Scan (driver presses Start once, End once) | Open `index.html` in a browser |
| `prototypes/web-dashboard/` | Clickable web dashboard for the farm owner: Overview, Map with tree panel, Blocks and row analytics, Scans, Reports with export, Settings | Open `index.html` in a browser |
| `docs/product-vision-mvp-architecture.pdf` | Product vision, MVP scope for Feb–Mar 2027, roadmap, system architecture, admin panel, risks | Any PDF reader |
| `docs/architecture.md` | End-to-end system architecture: scan process, tractor unit, cloud, data volumes, team split, milestones, interfaces, risks | GitHub renders it, diagrams included |
| `docs/trsee-product-journey.html` | End-to-end user journey map, gap review, and screenshot walkthrough (phone + web prototypes) | Open in a browser (images in `docs/product-journey/images/`) |
| `design/brand-board/` | Brand identity v0.1: logo, colour, type, voice | Source files of a Claude design canvas (`.dc.html`); see the live board link below |
| `design/archive/first-mockups/` | First static mockups, superseded by the prototypes | Kept for reference only |
| `index.html`, `serve.py`, `Open Trsee …` | The hub page and the local server behind the launchers | See "Open everything on your computer" above |

Both prototypes are single HTML files with no build step. They load fonts from Google Fonts; everything else is local.

Both prototypes switch between Azerbaijani, Russian and English (sign-in screen or settings).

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
