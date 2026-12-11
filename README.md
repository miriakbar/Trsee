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
| `prototypes/tablet-driver/` | Tablet app for the tractor cab: driver taps their name, checks go green, Start, live GPS on a block map, End, scan saved | Open `index.html` in a browser |
| `prototypes/web-dashboard/` | Clickable web dashboard for the farm owner: Overview, Map with tree panel, Blocks and row analytics, Scans, Reports with export, Settings | Open `index.html` in a browser |
| `prototypes/web-simple/` | Simpler alternative to the web dashboard: map-first, three tabs (Orchard, Scans, Reports), one side panel that goes from farm to block to tree | Open `index.html` in a browser |
| `docs/product-vision-mvp-architecture.pdf` | Product vision, MVP scope for Feb–Mar 2027, roadmap, system architecture, admin panel, risks | Any PDF reader |
| `docs/architecture.md` | End-to-end system architecture: scan process, tractor unit, cloud, data volumes, team split, milestones, interfaces, risks | GitHub renders it, diagrams included |
| `docs/trsee-product-journey.html` | End-to-end user journey map, gap review, and screenshot walkthrough (phone + web prototypes) | Open in a browser (images in `docs/product-journey/images/`) |
| `docs/trsee-web-simple-eval.html` | Design evaluation of the current web dashboard next to the simple version, with screenshots | Open in a browser (images in `docs/trsee-web-simple-eval/`) |
| `data-format/` | Draft data formats: what the tractor unit records in a scan, and what the analysis hands to the cloud and dashboard. JSON Schemas, a checker script and sample Quba folders | Start with `data-format/README.md`; run `python3 check.py FOLDER` |
| `design/brand-board/` | Brand identity v0.1: logo, colour, type, voice | Source files of a Claude design canvas (`.dc.html`); see the live board link below |
| `design/archive/first-mockups/` | First static mockups, superseded by the prototypes | Kept for reference only |
| `index.html`, `serve.py`, `Open Trsee …` | The hub page and the local server behind the launchers | See "Open everything on your computer" above |

All prototypes are single HTML files with no build step. They load fonts from Google Fonts; everything else is local.

All prototypes switch between Azerbaijani, Russian and English (sign-in screen, settings, or the AZ / RU / EN switch in the simple web app's top bar).

## Simple web app (alternative layout)

`prototypes/web-simple/` tries a calmer layout for the same owner and agronomist, built around four questions: how much harvest to expect, where the problems are, which trees are missing, and how to share a report.

- **Intro.** The app opens on the same sign-in screen as the web dashboard: the orchard map on the left, a prefilled demo account for Leyla Həsənova on the right, and a language switch. On the first visit a three-step tour follows (the map, the expected harvest, the Scans and Reports tabs). Settings can replay the tour or sign out. Add `?intro=0` to the URL to open the app directly.

- **Orchard** is the home screen. The satellite map fills the page, and each block shows its expected tonnes. The side panel has one large number (239 t), a short "Needs a look" list, and the six blocks. Click a block or a problem and the panel moves to that block: tonnes, weak rows, fruit by row, and photos of live trees in the chosen row. Click a tree for its photo and counts. A back link returns to the level above, and Esc does the same.
- **Scans** lists tractor runs. Click a finished run to open its first block on the map.
- **Reports** has three report types (harvest forecast, replant list, tree data), a block picker, a preview, and buttons to download or copy a link.
- Settings (gear icon) holds the fruit weight used for tonnes, the team list, and the tour and sign-out buttons.
- The July forecast (254 t, using the 0.74 share of July fruitlets that reach harvest) and the 1.22 hidden-fruit factor are explained under "How it is calculated" beneath the main number.
- Azerbaijani is the default language. `img` and `shared` are symlinks to the web dashboard's photos and the shared field outlines.
- Serve the folder over HTTP (for example `python3 -m http.server`) to see the pilot satellite photo. Opened straight from disk, the map falls back to a drawn backdrop.

The comparison with the current dashboard is in `docs/trsee-web-simple-eval.html`.

## One dashboard, two views

The simple web app and the web dashboard work as one product with two views. A **Simple / Detailed** switch (AZ: Sadə / Ətraflı, RU: Простой / Подробный) sits in the simple app's top bar and at the top of the dashboard's sidebar. It opens the other view already signed in and in the same language, using `?intro=0&lang=az|ru|en`. The web dashboard now also accepts `?intro=0` to skip its sign-in screen. On narrow screens the switch shows only the link to the other view. Phones (640 px wide or less) get the Simple view only: the switch is hidden there, and opening the web dashboard on a phone sends you to the Simple view.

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
