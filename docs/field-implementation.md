# Field implementation: where the cameras go on the tractor

Draft for the Quba Orchard pilot, December 2026. Drawings are in [`field-implementation.html`](field-implementation.html) (open it in a browser).

## Short answer

For the pilot, put the cameras on a **steel mast held by the tractor's rear three-point hitch**, centred behind the tractor. Mount **one stereo camera per side, back to back, turned on its side (portrait), about 1.1 m above the ground and tilted about 12° upward**. Leave bolt holes for a second pair at about 2.3 m in case the first field day shows the top of the trees is under-counted. Put the GNSS antenna on the middle of the cab roof. Put the compute box in the cab, and feed everything from the battery through a fused, protected DC-DC converter, not the cigarette socket.

Why this option:

- The camera sits in the middle of the alley, so it is as far from both tree walls as it can be. Distance is what lets a wide lens see a 3 m canopy top to bottom.
- The tractor body goes through the row first, so branches hit the cab and fenders before they reach the cameras.
- A three-point hitch is on almost every tractor in the region. One welded frame fits many tractors, and drivers already know how to hitch and unhitch implements.
- A local welding shop can build it for a few hundred dollars.

The main cost is that the hitch is busy, so scanning is its own pass and cannot be combined with spraying or mowing. At 5.1 ha that is about 3–4 hours of driving per scan, twice a year (worked out in [Speed guidance](#speed-guidance-for-the-driver)).

## Assumptions

Everything below rests on these. Several are guesses and need checking at the orchard.

| # | Assumption | Source | Check |
|---|---|---|---|
| A1 | Row spacing (trunk to trunk) is 4.0–4.5 m. I show 3.5 m as a worst case. | "A few metres" in the brief; PR #16 used 4.5 m | Tape measure at the pilot, 3 rows per block |
| A2 | Tree height 2.9–3.7 m, canopy 1.6–2.2 m wide, so the canopy face is about 1 m from the trunk line. | Sample data in the web dashboard (`t.h`, `t.cw`) | Measure 10 trees |
| A3 | Lowest branches start about 0.5–0.8 m above the ground. | Typical for apple; not in our data | Look at the rows |
| A4 | Rows run roughly north–south. | The six blocks traced on the pilot satellite image are north–south strips | Compass on site |
| A5 | Camera is the Stereolabs ZED X with the 2.2 mm lens: 110° × 80° field of view, IP67, depth from about 0.3 m. | Plan PDF (hardware list); FOV and depth range from the [TwinRobo camera catalogue](https://github.com/TwinRobo/TwinRobo-Core) and [Stereolabs SDK notes](https://github.com/stereolabs/zed-gstreamer) | Confirm the lens on the cameras we own |
| A6 | Two cameras are available, one per side. | The task needs both sides. The plan lists one camera for Variant A and two for Variant B | Open question 2 |
| A7 | The pilot tractor is a Belarus (MTZ) 80/82-type with a cab: about 2.0 m wide, 2.8 m tall over the cab, rear tyres about 1.5 m tall, Category 2 hitch, 12 V electrics. | Belarus tractors are common in Azerbaijan; in May 2025 Ganja Auto Plant and Minsk Tractor Works signed a [tractor supply memorandum](https://qurium.storage.googleapis.com/gununsesi.org/traktor-texnikasinin-t%c9%99darukun%c9%99-dair-memorandum-imzalandi.html). The dimensions are from memory, not from a datasheet | Photograph and measure the actual tractor (see the checklist) |
| A8 | Driving speed 3–5 km/h, same as the product journey. | Product journey doc | Field day |
| A9 | Prices are 2026 ballparks in US dollars (1 USD ≈ 1.70 AZN). I could not open vendor sites from this environment, so camera and compute prices are from memory. | — | Get quotes |

I could not confirm the tractor fleet mix in Quba from public sources. Belarus tractors are clearly present in Azerbaijan, but I found no numbers on which models orchards use. Small Chinese, Turkish-built New Holland and John Deere tractors are plausible too. The recommended hitch mast does not depend on the brand, which is one reason I prefer it.

## The geometry that decides everything

A tractor drives down the middle of the alley. Each side camera looks sideways at the canopy face of the next row. What matters is how far that face is from the lens:

- distance to trunk line = row spacing ÷ 2 − camera's sideways offset from the tractor centreline
- distance to canopy face = distance to trunk line − about 1.0 m (half the canopy width)

At 4.5 m spacing with a 2 m canopy, the alley between canopy faces is only 2.5 m wide. A 2 m wide tractor leaves about 0.25 m on each side. So the cameras have very little room, and every 10 cm of sideways offset costs coverage.

Vertical coverage at distance *d* for a camera at height *h* with vertical field of view *v* and tilt *t* is roughly *h + d·tan(t − v/2)* to *h + d·tan(t + v/2)*.

The ZED X wide lens is 110° across its long side and 80° across its short side. Turned on its side (portrait), the 110° goes vertical. That is the single biggest gain available. The UPC Lleida apple-counting dataset, recorded with ZED cameras, was captured this way: "cameras in vertical setup to cover the complete height of the trees" ([VideoFruitCounting](https://github.com/imatge-upc/VideoFruitCounting)). Stereo depth still works with the camera on its side; the images are rotated in software before detection.

### Coverage by setup (canopy face / trunk line, metres above ground)

| Setup | Row spacing 4.5 m | 4.0 m | 3.5 m |
|---|---|---|---|
| PR #16 roll bar, cameras ±0.6 m, 1.75 m high, landscape, level | **1.20–2.30** / 0.37–3.13 | 1.41–2.09 / 0.58–2.92 | 1.62–1.88 / 0.79–2.71 |
| Same bar, cameras turned to portrait | 0.82–2.68 / 0–4.1 | 1.18–2.32 / 0–3.75 | 1.54–1.96 / 0.11–3.39 |
| **Centre mast, portrait, 1.1 m, tilted up 12° (recommended)** | **0.05–3.76** / 0–6.1 | 0.28–3.17 / 0–5.5 | 0.51–2.58 / 0–4.9 |
| Centre mast, portrait, 1.7 m, level | 0.09–3.31 / 0–4.7 | 0.44–2.96 / 0–4.4 | 0.80–2.60 / 0–4.0 |
| Centre mast, second camera at 2.3 m, tilted up 10° | 1.17–4.72 / 0.17–6.9 | 1.42–4.19 / 0.42–6.3 | 1.67–3.65 / 0.67–5.8 |
| Cab roof edge, ±0.55 m, 2.7 m high, portrait, tilted down 20° | 0.09–3.19 / 0–3.9 | 1.02–3.02 / 0–3.7 | 1.95–2.84 / 0–3.5 |

These are straight-line numbers: no lens distortion, no leaves in the way. They are good enough for choosing where to mount.

Two things follow from them:

1. **PR #16 quotes coverage at the trunk line (0.4–3.1 m), but most apples hang on the outside of the canopy, about 1 m closer.** At the canopy face, the level landscape bar sees only a 1.1 m band from 1.2 to 2.3 m. Fruit on the outer shell below 1.2 m and above 2.3 m is either missed or seen only through the canopy. Turning the cameras to portrait helps a lot; moving them to the centreline helps more.
2. **A low camera tilted up sees under the lowest branches.** Trunks are needed for tree IDs, and a camera at 1.7 m looks down through the lower canopy to reach the trunk base. At 1.1 m the view to the trunk passes under branches that start at about 0.6 m. The cost is that fruit at the top is seen from below, at a steep angle, through leaves. That is why the mast keeps a slot for a 2.3 m camera.

### Is the image sharp enough?

ZED X frames are 1920 × 1200. In portrait at the canopy face of a 4.5 m row (about 1.15 m away), one metre of canopy spans about 580 pixels. A 30 mm July fruitlet is then about 18 px across and a 70 mm October apple about 40 px. Fruit deeper in the canopy, near the trunk line (2.1 m), drops to about 9 px for a fruitlet. That is near the lower limit for reliable detection, so **July counts will be the harder test**, and the 2.3 m camera or slower driving may be needed then.

## Mounting options compared

| | A. Rear hitch mast (centre) | B. Cab roof / ROPS frame | C. Front weight bracket | D. Towed sensor cart | E. Clamp-on brackets (PR #16 style) |
|---|---|---|---|---|---|
| Where the cameras sit | Behind the tractor, on the centreline, 1.1 m (and optionally 2.3 m) | Roof edge at 2.6–2.8 m, or roll bar at about 1.75 m | Ahead of the bonnet, 0.6–1.2 m | On the cart's own mast, behind the tractor | Wherever the tractor offers a tube: roll bar, mirror arm, cab pillar |
| Coverage of a 3 m canopy | Best: whole face at 4.0–4.5 m spacing | Roof: good at 4.5 m, poor at 3.5 m. Roll bar: weak (see table) | Low part only unless a tall mast is added, which blocks the driver's view | Same as A | Depends on the tractor; often like the roll bar |
| Cameras per side | 1, upgradable to 2 | 1 | 1 | 1–2 | 1 |
| Branch strikes | Low: the cab and fenders clear the way | High: the roof and its edges brush the canopy all the time | Medium: first thing into the branches | Low to medium: the cart may track wider in turns | Medium to high: cameras sit at the tractor's widest points |
| Vibration | Medium. The hitch is rigid to the rear axle with no suspension; needs isolators and a brace to the top link | Lowest on a cab, which sits on rubber mounts. A roll bar is rigid | Worst: unsprung front axle, engine vibration | Low: own tyres; can add suspension | Medium; clamps can creep |
| Dust | Medium: in the wheel dust trail | Lowest | Low | Medium | Medium |
| Sun and glare | Hoods easy to fit | Hoods easy; roof shadow helps from above | Engine heat haze | Easy | Hard: limited space |
| Install (first time) | Half a day by the farm mechanic plus a Trsee technician | Half a day to a day; may need drilling on the roof | Half a day | An hour or two once the cart is built | About an hour |
| Daily on/off | About 15 min, done by the driver: hitch on, two plugs, two camera plates | About 15 min with a ladder, or left on all season | About 10 min | About 5 min: drawbar pin, one plug | 5–10 min, but the camera position moves each time |
| Fits common tractors | Any tractor with a Cat 1 or Cat 2 hitch | Each cab and roll bar is different; a custom bracket per model | Front ballast brackets differ by brand | Any tractor with a drawbar | Only tractors with a suitable tube |
| Works during other jobs | No: the hitch is busy | Yes: can run during spraying or mowing (but spray mist on lenses) | Partly: blocks a front loader or front weights | No: the drawbar is busy | Yes |
| Theft | Cameras come off nightly; the mast is not worth stealing | Roof frame stays, cameras come off | Same | The whole cart is lockable in a shed | Easy to steal if left on |
| Build cost (frame only) | $150–400 local fabrication | $150–500 per tractor model | $100–300 | $800–2,500 (axle, wheels, frame, battery box) | $100–400 |

### A. Rear three-point-hitch mast (recommended for the pilot)

An A-frame welded from about 60 × 60 × 4 mm square steel tube, with Cat 1 and Cat 2 pins (pin sleeves cover both), a vertical post on the centreline and a diagonal brace up to the top-link point. Two camera plates, back to back, sit at 1.1 m. Bolt holes for a second pair sit at 2.3 m. The top of the mast must stay below the cab roof, so the cab always clears branches first.

Practical points:

- **Set the hitch height with a mechanical stop**, not just the hydraulic lever. Many older hydraulic hitches sink slowly. Check chains or stabilisers stop the frame swinging sideways. The ZED X's built-in IMU and the ground plane seen in the depth image both give the real camera height and tilt in every scan, so a sag can be detected and flagged.
- **Keep the cameras at least about 1.2 m behind the rear axle.** Closer than that, the rear tyre (about 1.5 m tall) blocks the front edge of each low camera's view. The top view in the HTML shows this. If the hitch geometry puts the mast closer, the software can mask that part of the frame. Tree assignment does not suffer much, because each point on the canopy appears in about 25 frames at 4 km/h.
- **Fit a branch deflector**: a bent tube from the mast top forward to the tractor, so a branch that springs back after the cab passes slides over the camera instead of hitting it.
- Mount each camera plate on four small wire-rope or rubber isolators. They should be stiff enough that the camera does not wobble. The ZED X sensors are global shutter (Stereolabs spec, to confirm on our units), which avoids the rolling-shutter skew that vibration causes on cheaper cameras.

### B. Cab roof or ROPS frame

Mounting on the roof is attractive because the cab is the most protected, least shaken and least dusty part of the tractor. It also leaves the hitch free. But the roof edge is where the canopy rubs. On an MTZ-80/82 cab the roof is about 2.8 m high, close to the height of the trees, so roof-mounted cameras would sit in the branches and have to point down through the canopy to see trunks. It works acceptably at 4.5 m spacing and badly at 3.5 m.

A roll-bar bar like PR #16 suits small open-station tractors. With the cameras turned to portrait, it is a reasonable fallback where the hitch is busy (row 2 of the coverage table).

### C. Front-loader or front-weight bracket

Cameras in front see the canopy before the tractor disturbs it, and the air there is cleaner. But the front axle is unsprung and the engine is right there, so this is the worst place for vibration. A mast tall enough to reach the canopy top blocks the driver's view down the row. Front loaders are usually taken off in orchards. Not recommended.

### D. Towed sensor cart

A small two-wheeled cart on the drawbar, carrying the mast, its own battery and the compute box. It does not depend on the tractor at all: one pin, no tractor power, the same geometry on every farm, and good vibration isolation from its own tyres. It is a good long-term product shape if Trsee moves units between farms often. For the pilot it costs more to build, adds 2–3 m in the headland turns, cannot be reversed easily, and needs its own transport between farms. Revisit after the pilot.

### E. Clamp-on modular brackets (PR #16)

PR #16's "Trsee camera bar" is well thought out as a product: one housing, two clamps, one cable, a fixed height stop, and honest notes on heat and coverage. What would need to change before it is used for counting:

1. **Coverage is quoted at the trunk line.** At the canopy face it sees 1.2–2.3 m (table above). Turning the cameras to portrait inside the housing helps (0.82–2.68 m at 4.5 m spacing). It is still worse than the centre mast, because the cameras sit 0.6 m off centre.
2. **The roll bar is the exception, not the rule, for the likely pilot tractor.** The MTZ-80/82 family mostly has a cab, so the "cab version" the sheet mentions is the main case.
3. **The single 12 V socket cable** will shake loose and carries no surge protection (see [Power](#power-cable-routing-and-weatherproofing)).
4. **Dropping the wheel-speed sensor goes against the plan.** The plan's answer to 1–2 m GPS drift under canopy is "trunk order in row + wheel speed, not GPS alone". Without a speed input, the u-blox F9R's dead reckoning leans on its IMU alone and drifts much faster during a GPS gap. Either keep a wheel-speed sensor or use the ZED's visual odometry as the speed source, and test it.
5. **The compute box sits in the same sunlit housing above the driver**, where a summer October day can push it past its temperature limit. PR #16 notes this itself.
6. **A height stop does not fix tilt and yaw.** Every fitting on a new tractor needs the calibration drive described below.

Keep the bar for small open-station tractors and for demos. Do not use it as the counting rig for the pilot.

## Sun, glare and lighting

With north–south rows (assumption A4) and an early-morning scan, the sun is low in the east:

- The camera looking **east** sees the west face of the next row with the sun behind it: dark leaves, bright sky through the gaps, lens flare.
- The camera looking **west** sees a sunlit face with hard shadows, including the tractor's own shadow.
- **Driving direction does not change this.** Each pass always sees one east face and one west face.

What to do:

1. **Pick the time of day.** For north–south rows the cleanest light is roughly 10:00–15:00, when the sun is high, or any time under even overcast. A scan starting at 07:00 in October will give one backlit side per pass. If early morning is fixed for labour reasons, accept it and check accuracy for that side separately in the first field day.
2. **Fit sun hoods**: a flat top visor plus short side flaps, extending about 5–8 cm beyond the lens. Keep them narrow so they do not catch branches. For east–west rows the low sun runs along the alley, outside the camera's view, but hoods still stop stray light.
3. **Polarising filters** cut glare from waxy apple skin and wet morning leaves. They cost about one stop of light, which means longer exposure and more blur. On a stereo camera, both lenses need identical filters at the same angle, and depth needs checking afterwards. The older ZED 2i has one built in; confirm whether our ZED X units do before buying add-ons. Treat this as an experiment, not a default.
4. **Exposure and blur.** At 4 km/h and 1.15 m from the face, the image moves about 0.65 px per millisecond of exposure. Keeping blur under 2 px needs exposures of 3 ms or less. In shaded early-morning canopy, that only works with high gain or with added light.
5. **Lighting for dawn, dusk or night (optional, phase 2).** Side-facing LED work lights give even light with no backlight problem and also fill shadows in the daytime. The OpenWeedLocator project found night use "quite doable with an LED flood light", recommended about one light per camera with overlapping beams, and noted the daytime shadow benefit ([discussion](https://github.com/geezacoleman/OpenWeedLocator/discussions/77)). Budget 2 × 40–60 W per side. That is 160–240 W, or 13–20 A at 12 V, which needs its own fused, relayed battery feed and a check of the alternator's capacity. Strobes synced to the exposure would allow very short exposures, but they need a camera trigger output we have not confirmed on the ZED X. Leave that for later.

## Vibration, dust, branches

- **Vibration**: isolators under each camera plate, a braced mast, the compute box in the cab on its own isolators, and cable strain relief everywhere a cable changes direction. Log the ZED IMU data so that rough passes can be found afterwards.
- **Dust**: October and dry July days raise dust behind the rear wheels. Morning dew keeps it down. Clean the lenses before every scan with clean water and a microfibre cloth, never dry, because grit scratches the glass. Check during the field day whether a small clear protective window over each lens pair is worth it; it would need a fresh depth check.
- **Branches**: keep everything inside the tractor's outline, and keep the mast top below the cab roof. The deflector tube protects the upper camera slot. Inspect the camera plates for bending after each scan.

## Power, cable routing and weatherproofing

**Power budget (estimate):** compute box 25–40 W, two cameras about 3–5 W each, GNSS about 1 W, 4G router 5–10 W, tablet charging 10 W. That is about 50–75 W, or 4–6 A at 12 V, before any lights.

**Wiring:**

- Take power **directly from the battery** through a 15–20 A fuse within 30 cm of the terminal, switched by a relay on the ignition. Do not use the cigarette socket: the plug shakes loose and the circuit is usually rated about 10 A.
- Feed the electronics through an **isolated, wide-input DC-DC converter** (9–36 V in). Older tractors may lack alternator load-dump protection, and ISO 16750-2 load-dump pulses can reach tens of volts. A TVS diode across the input is the usual fix ([rusEFI discussion of ISO 16750-2 load dump](https://github.com/rusefi/hw_microRusEfi/issues/113)). A wide input also covers tractors with 24 V circuits.
- Add a **small hold-up buffer** (a supercapacitor or a small LiFePO4 pack with a delay-off timer) so that an engine stall or restart in the middle of a row does not cut power while the unit is writing to its database.

**Cable routing:**

- Use 5–10 m GMSL2 camera cables from the mast to the cab, run along the top link and into the cab through a rubber grommet or an existing cable port. Confirm the lengths Stereolabs sells.
- Leave a loop where the hitch moves, so lifting the hitch does not pull the cable tight.
- Use a breakaway or strain-relief point at the hitch, so a snagged mast pulls a connector apart rather than ripping it out of the camera.
- Put drip loops at every outdoor connector, and protect cables with spiral wrap or split conduit held by P-clips every 30 cm.

**Weatherproofing:** the ZED X is IP67. Every other outdoor part (converter if mounted outside, junctions, GNSS antenna) should also be IP67. Unmated camera connectors get caps. The compute box stays in the cab, out of direct sun. Many older MTZ cabs have no air conditioning, so log the compute temperature on the first hot day.

## GNSS antenna, compute box and tablet

- **GNSS antenna:** in the middle of the cab roof. That is the highest point with the clearest sky, and the steel roof acts as a ground plane. Use a magnetic or bolted bracket; fibreglass roofs need a small steel plate under the antenna. Keep it at least 30 cm from the 4G antenna.
- **Record the lever arm.** Measure the offset (forward, sideways, up) from the antenna's phase centre to each camera's left lens. In the recommended layout it is roughly 1.5 m back, 0.1 m to the side and 1.75 m down. Enter it in the unit's config and photograph the tape measurements. Re-measure if the antenna or mast is ever moved. A 10° heading error over a 1.5 m lever arm moves every tree by about 25 cm, so this matters.
- **IMU:** the simpleRTK2B Fusion board (u-blox F9R) must be bolted rigidly to the tractor body, with its axes aligned to the tractor's and the orientation entered in its config. Do not mount it on isolators. Feed it wheel speed, or plan for the visual-odometry alternative.
- **Compute box:** in the cab, behind or beside the seat, in a lockable bracket on isolators, out of direct sun, with air space around the fins.
- **Tablet or phone:** a clamp holder on the right-hand cab pillar, within reach and out of the driver's line of sight down the row, charged by USB from the protected supply. The driver only presses Start and End, so it does not need to be in the line of sight.
- **4G router:** in the cab, with its antenna on the roof.

## Speed guidance for the driver

- **Normal: 4 km/h. Range 3–5 km/h.** In July (small fruitlets) or in low morning light, keep to 3 km/h.
- Keep the speed steady and in the middle of the alley. Do not stop to look at anything.
- The tablet's speed indicator should show green for 3–5 km/h, amber at 5–6 km/h and red above 6 km/h. It already shows speed in the scan screen; only the colour bands are new.
- **Drive every alley, including the outside of the first and last rows of each block.** Otherwise the outer faces of the edge rows are never seen.
- Driving time for 5.1 ha: about 2.8 h at 4 km/h with 4.5 m rows, or 3.2 h with 4.0 m rows, plus headland turns. Plan about 3.5–4 h per full scan.

## Calibration at install

Do this on every tractor the first time, and again whenever the mast, cameras or antenna are moved.

1. **Measure and record** with a tape and a digital inclinometer, on level ground with the hitch at its stop:
   - each camera's height above the ground
   - each camera's sideways offset from the tractor centreline
   - each camera's distance behind the rear axle
   - camera tilt and roll
   - the antenna-to-camera lever arm
   - the tyre pressures

   Photograph each measurement with the tape visible.
2. **Depth check:** stand a flat board with a printed target at 1.0 m and 2.0 m from each camera, measured with the tape. The camera's depth reading should agree within a few centimetres. If it does not, run the ZED self-calibration and check again.
3. **Live-view check:** use the technician live view (the plan keeps it for mounting only). Confirm that each camera shows the full canopy face from below the lowest branches to the top, and that the tyre does not appear in the frame or is masked.
4. **Test row:**
   - Pick 10 consecutive trees in one row and hang a numbered tag on each trunk, facing both alleys.
   - Two people hand-count the fruit on each face of each tree separately. Expect about 10–20 minutes per face in October, so this is roughly 3–6 person-hours. In July, count a smaller sample.
   - Drive both alleys next to that row at 3, 4 and 5 km/h, in both directions.
   - Compare: the tree count must be 10/10 on every pass, and the fruit per face against the hand counts.
   - Record the tape-measured position of the first and last trunk and compare them with the GNSS-mapped positions.
5. **Save** the config, photos and test-row results with the unit's serial number in the admin panel.

## Recommended setup for the pilot

| Item | Choice |
|---|---|
| Mount | Rear three-point-hitch A-frame mast, centreline, Cat 1/2 pins, brace to top link, mechanical hitch stop, branch deflector |
| Cameras | 2 × ZED X 2.2 mm, portrait, back to back, about 1.1 m high, tilted up about 12°, at least 1.2 m behind the rear axle. Second pair at 2.3 m only if the field day shows under-counting in the top third |
| Isolation | Wire-rope or rubber isolators under each camera plate |
| Sun | Top visor and side flaps; polariser as a test only |
| Lights | None for the pilot. Wiring prepared for 4 × LED work lights in phase 2 |
| GNSS | Multi-band antenna, middle of the cab roof; lever arm measured and stored |
| Positioning | simpleRTK2B Fusion bolted to the tractor body plus a wheel-speed sensor (or a tested visual-odometry substitute) |
| Compute | ZED Box Orin NX in the cab, lockable, out of the sun |
| Power | Battery feed, 15–20 A fuse, ignition relay, isolated 9–36 V DC-DC with TVS, hold-up buffer |
| Tablet | Pillar clamp, USB from the protected supply |
| Scan time | Dry, sun high (10:00–15:00) or overcast. Early morning allowed, but checked separately |
| Speed | 4 km/h (3 km/h in July) |

## Bill of materials (ballpark)

Prices are rough 2026 estimates in USD and need quotes. Local fabrication prices assume a welding shop in Quba or Baku.

**Electronics already in the plan** (listed so the total unit cost is visible):

| Item | Qty | Price range |
|---|---|---|
| Stereolabs ZED X, 2.2 mm lens | 2 | $1,100–1,400 |
| ZED Box Orin NX | 1 | $1,300–2,000 |
| simpleRTK2B Fusion and multi-band antenna | 1 | $350–550 |
| 4G router with roof antenna | 1 | $80–200 |
| Wheel-speed sensor kit | 1 | $30–120 |
| **Subtotal** | | **$2,860–4,270** |

**Mounting and installation (new):**

| Item | Qty | Price range |
|---|---|---|
| Hitch A-frame mast, steel tube, Cat 1/2 pins, brace, paint or galvanising (local) | 1 | $150–400 |
| Camera plates with quick release and locking pin, tilt wedges, sun hoods | 2 | $60–200 |
| Vibration isolators | 8–12 | $40–150 |
| Branch deflector tube | 1 | $30–80 |
| GMSL2 camera cables, 5–10 m | 2 | $160–400 |
| Cable protection: spiral wrap, P-clips, grommet, strain relief | — | $30–80 |
| Power kit: fused battery lead, relay, isolated DC-DC, TVS, hold-up buffer | 1 | $150–350 |
| GNSS roof bracket and antenna cable | 1 | $20–60 |
| Cab: compute lockbox and bracket, tablet holder, USB supply | 1 | $50–150 |
| Calibration kit: inclinometer, 30 m tape, laser distance meter, target board, numbered tree tags | 1 | $60–150 |
| **Subtotal** | | **$750–2,000** |

**Optional (phase 2):**

| Item | Qty | Price range |
|---|---|---|
| Second camera pair for 2.3 m | 2 | $1,100–1,400 |
| LED work lights with relay and wiring | 4 | $200–500 |

**First install labour:** half a day for the farm mechanic plus a Trsee technician.

**Total per unit, without the options: about $3,600–6,300.** The mount is 15–30% of that, so it is not worth saving money on the mount at the expense of coverage.

### Does the cost hold up?

- At one pilot farm of 5.1 ha scanned twice a year, about $5,000 of hardware is far more than any per-hectare fee will return. The unit has to move between the 2–3 pilot farms. That favours a mount that fits any tractor in 15 minutes, which the hitch mast does, and a calibration drive short enough to repeat on each farm.
- The hidden cost is people: about half a day to install, and 3–6 person-hours of hand counting per test row. Budget for these in the pilot plan; they are larger than the steel.
- A dedicated scan pass costs about 4 tractor-hours and some diesel per scan. That is small at 5.1 ha. It becomes a real argument for a roof mount, which can scan during other work, only if scans become weekly or farms grow to hundreds of hectares.

## Install checklist

Before the visit:

- [ ] Photos of the pilot tractor from the rear, side and top, plus the hitch category, battery location and voltage, and the cab cable entry
- [ ] Row spacing, canopy width, lowest-branch height and row direction measured in 3 blocks
- [ ] Mast built and test-fitted to a hitch; all bolts with lock nuts
- [ ] Cables, power kit and spares (fuses, P-clips, cable ties, grommets) packed

At the tractor:

- [ ] Mast on the hitch, hitch stop set, check chains tight, brace fitted
- [ ] Cameras on the plates in portrait, tilt set, hoods on, isolators fitted
- [ ] Cables routed with loops at the hitch, strain relief, drip loops, caps on spare connectors
- [ ] Battery feed fused within 30 cm of the terminal, relay on ignition, DC-DC and buffer mounted in the cab
- [ ] GNSS antenna on the roof centre, IMU bolted rigidly, wheel-speed sensor fitted
- [ ] Compute box locked in the cab, tablet holder fitted, 4G antenna on the roof
- [ ] Engine running: voltage at the DC-DC input logged at idle, under load and during a restart
- [ ] All offsets measured, photographed and entered in the config
- [ ] Depth check at 1 m and 2 m, live-view check, tyre mask set
- [ ] Driver shown Start, End, the speed colours and lens cleaning

## What to test on the first field day

1. **Coverage:** in live view, does each camera see the whole face, from below the lowest branch to the top? Repeat in the narrowest block.
2. **Test row** (10 tagged, hand-counted trees): the tree count must be 10/10 on every pass. Compare fruit per face with the hand counts, split into bottom, middle and top thirds of the canopy. A shortfall in the top third is the trigger for the 2.3 m camera pair.
3. **Speed:** 3, 4 and 5 km/h on the same row. Check fruit count, blur and tree count at each speed.
4. **Sun:** one pass early in the morning and one around midday on the same row. Compare the east-facing and west-facing results.
5. **Positioning:** GNSS track against the tape-measured trunk positions, with and without the wheel-speed input.
6. **Hardware:** compute temperature through the day, voltage dips at engine start, camera plate movement (mark the bolts with paint and check them after each pass), dust on the lenses after an hour.
7. **People:** time the driver's daily attach and remove. Note anything the mechanic had to improvise.
8. **Full block:** one full block from Start to End, to check row detection at headland turns and the upload afterwards.

Record all results against the unit serial and tractor in the admin panel, so the second farm starts from known numbers.

## Open questions

1. **Row spacing, lowest-branch height and row direction at Quba Orchard.** The recommendation holds at 4.0–4.5 m spacing. At 3.5 m, even the centre mast misses the top of the canopy face, and the 2.3 m pair becomes necessary.
2. **How many ZED X cameras do we have, and with which lens?** Counting both sides needs two. The plan's Variant A/B question is still open.
3. **Which tractor will the pilot use?** Model, cab or open station, hitch category, whether the hitch is free on scan days, and whether there is a 24 V circuit.
4. **Must scans happen early in the morning,** or can they move to midday or overcast days? This decides whether lighting is needed in phase 1.
5. **Will scans ever be combined with spraying or mowing?** If yes, a roof mount (option B) or the clamp bar (E) is needed for those tractors, and spray mist on the lenses becomes a problem.
6. **Wheel-speed sensor or visual odometry?** PR #16 dropped the sensor. The plan relies on it against GPS drift under canopy. This needs a decision and a test.
7. **Who owns the mast between seasons:** the farm or Trsee? And where is it stored?
