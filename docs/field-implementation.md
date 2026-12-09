# Field implementation: where the cameras go on the tractor

Draft for the Quba Orchard pilot, December 2026. Drawings are in [`field-implementation.html`](field-implementation.html) (open it in a browser).

## Short answer

For the pilot, put the cameras on a **steel tool bar bolted to the tractor's front weight bracket**. Two **side-facing camera enclosures** sit at the ends of the bar, one per row side. Each holds one stereo camera **turned on its side (portrait), about 1.3 m above the ground, tilted about 12° upward, with the lens about 0.3 m either side of the centreline**. The posts have holes for a second camera per side at about 2.2 m, in case the first field day shows the top of the trees is under-counted. The GNSS antenna goes on the middle of the cab roof, and the antenna-to-camera lever arm is measured and stored. Put the compute box in the cab, and feed everything from the battery through a fused, protected DC-DC converter, not the cigarette socket.

This replaces the earlier recommendation, a mast on the rear three-point hitch (option A below), which stays as the fallback.

Why the front bar:

- **Nothing blocks the cameras.** They are the first thing in the row, ahead of the bonnet and tyres, so neither the tractor body nor the rear tyres get into the frame, and no dust trail from the wheels reaches them.
- **The hitch stays free.** Scanning can ride along with spraying or mowing instead of always being a separate pass (if the job runs at 3–5 km/h; see [Speed guidance](#speed-guidance-for-the-driver)).
- **The driver can see the rig** over the bonnet or past its sides, so a bent post or a hanging branch gets noticed.
- **No drilling into the bonnet.** The bar clamps to the front weight bracket, which every tractor with front ballast already has.
- Both sides of the row are still scanned in one pass, as with the mast.

What it costs: coverage of the canopy face is slightly lower than with the hitch mast (0.41–3.54 m against 0.05–3.76 m in 4.5 m rows), vibration ahead of the unsprung front axle is the worst on the tractor, and the bar ends are the first thing to meet a low branch. The mitigations are in [option C](#c-front-tool-bar-on-the-front-weight-bracket-recommended).

## Reference: front tool-bar rig

![Front tool-bar rig on a narrow orchard tractor, with a side-facing camera enclosure at each end of the bar](assets/reference-front-toolbar-rig.jpg)

*Reference: front tool-bar rig with two side-facing camera enclosures (owner's photo). In Quba's ~2 m canopies we keep the enclosures near the centreline — see the front views in [`field-implementation.html`](field-implementation.html).*

The owner shared this photo of a rig they like. What it shows:

- A narrow green orchard tractor, John Deere 5-series style, with a cab, in a high-density apple row. A tank sprayer is hitched behind, so the rig runs while another job uses the hitch.
- A black horizontal bar across the front, mounted on or just above the front weight bracket, at about headlight height. It looks about as wide as the front axle. The right enclosure reaches roughly the outside of the right front tyre. I cannot tell the exact width from the photo.
- One black box-shaped camera enclosure at each end of the bar, on a short upright, at about bonnet height (low to mid canopy). Each has a hood over the window and appears to look out sideways or slightly forward, toward the tree wall on its side.
- Small light-coloured devices on top of and beside the right enclosure. They could be lights, GNSS antennas or IMUs; the photo does not show which. There is also a black diagonal tube or post near the centre, going up to the left enclosure, which may be a brace or a cable conduit.
- The trees in the photo look like narrow trellised walls with fruit on the outside. Quba's canopies are 1.6–2.2 m wide (assumption A2), which matters for how far out the cameras can go (see [the geometry](#the-geometry-that-decides-everything)).

## Assumptions

Everything below rests on these. Several are guesses and need checking at the orchard.

| # | Assumption | Source | Check |
|---|---|---|---|
| A1 | Row spacing (trunk to trunk) is 4.0–4.5 m. I show 3.5 m as a worst case. The architecture doc uses 4.2 m. | "A few metres" in the brief; PR #16 used 4.5 m | Tape measure at the pilot, 3 rows per block |
| A2 | Tree height 2.9–3.7 m, canopy 1.6–2.2 m wide, so the canopy face is about 1 m from the trunk line. | Sample data in the web dashboard (`t.h`, `t.cw`) | Measure 10 trees |
| A3 | Lowest branches start about 0.5–0.8 m above the ground. | Typical for apple; not in our data | Look at the rows |
| A4 | Rows run roughly north–south. | The six blocks traced on the pilot satellite image are north–south strips | Compass on site |
| A5 | Camera is the Stereolabs ZED X with the 2.2 mm lens: 110° × 80° field of view, IP67, depth from about 0.3 m. | Plan PDF (hardware list); FOV and depth range from the [TwinRobo camera catalogue](https://github.com/TwinRobo/TwinRobo-Core) and [Stereolabs SDK notes](https://github.com/stereolabs/zed-gstreamer) | Confirm the lens on the cameras we own |
| A6 | Two cameras are available, one per side. | The task needs both sides. The plan lists one camera for Variant A and two for Variant B | Open question 2 |
| A7 | The pilot tractor is a Belarus (MTZ) 80/82-type with a cab: about 2.0 m wide, 2.8 m tall over the cab, rear tyres about 1.5 m tall, wheelbase about 2.4 m, front ballast bracket, Category 2 hitch, 12 V electrics. The reference photo shows a narrower John Deere 5-series-style tractor; the front bar works on either. | Belarus tractors are common in Azerbaijan; in May 2025 Ganja Auto Plant and Minsk Tractor Works signed a [tractor supply memorandum](https://qurium.storage.googleapis.com/gununsesi.org/traktor-texnikasinin-t%c9%99darukun%c9%99-dair-memorandum-imzalandi.html). The dimensions are from memory, not from a datasheet | Photograph and measure the actual tractor (see the checklist) |
| A8 | Driving speed 3–5 km/h, same as the product journey. | Product journey doc | Field day |
| A9 | Prices are 2026 ballparks in US dollars (1 USD ≈ 1.70 AZN). I could not open vendor sites from this environment, so camera and compute prices are from memory. | — | Get quotes |
| A10 | The pilot tractor has a front weight bracket that can carry about 30–40 kg of bar, posts and cameras, with or without its weights on. | The reference photo; common on 4WD tractors | Look at the bracket and ask the owner whether the weights must stay |

I could not confirm the tractor fleet mix in Quba from public sources. Belarus tractors are clearly present in Azerbaijan, but I found no numbers on which models orchards use. Small Chinese, Turkish-built New Holland and John Deere tractors are plausible too. The front bar needs an adapter plate per bracket type, which is the main brand-specific part.

## The geometry that decides everything

A tractor drives down the middle of the alley. Each side camera looks sideways at the canopy face of the next row. What matters is how far that face is from the lens:

- distance to trunk line = row spacing ÷ 2 − camera's sideways offset from the tractor centreline
- distance to canopy face = distance to trunk line − about 1.0 m (half the canopy width)

At 4.5 m spacing with a 2 m canopy, the alley between canopy faces is only 2.5 m wide. A 2 m wide tractor leaves about 0.25 m on each side. So the cameras have very little room, and every 10 cm of sideways offset costs coverage. With the settings below, each 10 cm a camera moves outward costs about 0.33 m of visible canopy face.

Vertical coverage at distance *d* for a camera at height *h* with vertical field of view *v* and tilt *t* is roughly *h + d·tan(t − v/2)* to *h + d·tan(t + v/2)*.

The ZED X wide lens is 110° across its long side and 80° across its short side. Turned on its side (portrait), the 110° goes vertical. That is the single biggest gain available. The UPC Lleida apple-counting dataset, recorded with ZED cameras, was captured this way: "cameras in vertical setup to cover the complete height of the trees" ([VideoFruitCounting](https://github.com/imatge-upc/VideoFruitCounting)). Stereo depth still works with the camera on its side; the images are rotated in software before detection.

### Coverage by setup (canopy face / trunk line, metres above ground)

| Setup | Row spacing 4.5 m | 4.0 m | 3.5 m |
|---|---|---|---|
| PR #16 roll bar, cameras ±0.6 m, 1.75 m high, landscape, level | 1.20–2.30 / 0.37–3.13 | 1.41–2.09 / 0.58–2.92 | 1.62–1.88 / 0.79–2.71 |
| Same bar, cameras turned to portrait | 0.82–2.68 / 0–4.1 | 1.18–2.32 / 0–3.75 | 1.54–1.96 / 0.11–3.39 |
| **Front tool bar, lenses ±0.3 m, portrait, 1.3 m, tilted up 12° (recommended)** | **0.41–3.54** / 0–5.9 | **0.65–2.95** / 0–5.3 | 0.88–2.36 / 0–4.7 |
| Front tool bar, second camera on the post at 2.2 m, tilted up 10° | 1.25–4.24 / 0.25–6.4 | 1.50–3.70 / 0.50–5.9 | 1.75–3.17 / 0.75–5.3 |
| Front tool bar, enclosures out past the tyres (lenses ±0.9 m), 1.3 m, +12° | 0.97–2.12 / 0.04–4.5 | 1.21–1.54 / 0.27–3.9 | does not fit |
| Rear centre mast, portrait, 1.1 m, tilted up 12° (previous recommendation) | 0.05–3.76 / 0–6.1 | 0.28–3.17 / 0–5.5 | 0.51–2.58 / 0–4.9 |
| Rear centre mast, second camera at 2.3 m, tilted up 10° | 1.17–4.72 / 0.17–6.9 | 1.42–4.19 / 0.42–6.3 | 1.67–3.65 / 0.67–5.8 |
| Cab roof edge, ±0.55 m, 2.7 m high, portrait, tilted down 20° | 0.09–3.19 / 0–3.9 | 1.02–3.02 / 0–3.7 | 1.95–2.84 / 0–3.5 |

At the 4.2 m spacing used in the architecture doc, the recommended front bar sees 0.55–3.18 m of the canopy face.

These are straight-line numbers: no lens distortion, no leaves in the way. They are good enough for choosing where to mount.

Three things follow from them:

1. **PR #16 quotes coverage at the trunk line (0.4–3.1 m), but most apples hang on the outside of the canopy, about 1 m closer.** At the canopy face, the level landscape bar sees only a 1.1 m band from 1.2 to 2.3 m. Turning the cameras to portrait helps a lot; keeping them near the centreline helps more.
2. **Keep the front enclosures close to the centreline in Quba's rows.** Placed out past the tyres, as the reference photo seems to show, the lens would be only 0.35 m from a 2 m wide canopy in 4.5 m rows and would see a 1.2 m band. That layout suits narrow trellised walls, not Quba's canopies. At ±0.3 m the front bar gives up about 0.4 m at the bottom (mostly below the lowest branches, A3) and 0.2 m at the top compared with the rear mast.
3. **A low camera tilted up sees under the lowest branches.** Trunks are needed for tree IDs. At 1.3 m the line of sight to the trunk base crosses the canopy face at about 0.65 m, close to where the lowest branches start. If trunks are hidden on the field day, lower the cameras to 1.1 m (face 0.21–3.34 m in 4.5 m rows). The cost of a low camera is that fruit at the top is seen from below, at a steep angle, through leaves. That is why the posts keep a slot for a 2.2 m camera.

### Is the image sharp enough?

ZED X frames are 1920 × 1200. In portrait at the canopy face of a 4.5 m row (about 0.95 m away with the front bar), one metre of canopy spans about 700 pixels. A 30 mm July fruitlet is then about 21 px across and a 70 mm October apple about 49 px. Fruit deeper in the canopy, near the trunk line (1.95 m), drops to about 10 px for a fruitlet. That is near the lower limit for reliable detection, so **July counts will be the harder test**, and the 2.2 m camera or slower driving may be needed then.

## Mounting options compared

| | A. Rear hitch mast (centre) | B. Cab roof / ROPS frame | **C. Front tool bar (recommended)** | D. Towed sensor cart | E. Clamp-on brackets (PR #16 style) |
|---|---|---|---|---|---|
| Where the cameras sit | Behind the tractor, on the centreline, 1.1 m (and optionally 2.3 m) | Roof edge at 2.6–2.8 m, or roll bar at about 1.75 m | Ahead of the bonnet, lenses ±0.3 m, 1.3 m (and optionally 2.2 m) | On the cart's own mast, behind the tractor | Wherever the tractor offers a tube: roll bar, mirror arm, cab pillar |
| Coverage of a 3 m canopy | Best: whole face at 4.0–4.5 m spacing | Roof: good at 4.5 m, poor at 3.5 m. Roll bar: weak (see table) | Close to A at 4.5 m; top third short at 4.0 m without the 2.2 m camera | Same as A | Depends on the tractor; often like the roll bar |
| Cameras per side | 1, upgradable to 2 | 1 | 1, upgradable to 2 | 1–2 | 1 |
| Both row sides in one pass | Yes | Yes | Yes | Yes | Yes |
| View blocked by the tractor | Rear tyre at the front edge unless 1.2 m behind the axle | Roof edge and mirrors | Nothing | Nothing | Depends |
| Branch strikes | Low: the cab and fenders clear the way | High: the roof and its edges brush the canopy all the time | Medium: first thing into the branches; spring-hinged mounts and foam bumpers | Low to medium: the cart may track wider in turns | Medium to high: cameras sit at the tractor's widest points |
| Vibration | Medium. The hitch is rigid to the rear axle with no suspension; needs isolators and a brace to the top link | Lowest on a cab, which sits on rubber mounts. A roll bar is rigid | Worst: ahead of an unsprung front axle, near the engine; needs wire-rope isolators | Low: own tyres; can add suspension | Medium; clamps can creep |
| Dust and mud | Medium: in the wheel dust trail | Lowest | Low dust; mud thrown forward by the front tyres on wet days | Medium | Medium |
| Sun and glare | Hoods easy to fit | Hoods easy; roof shadow helps from above | Hoods easy; engine heat haze close to the grille | Easy | Hard: limited space |
| Driver can see the cameras | No | No | Yes | No | Partly |
| Install (first time) | Half a day by the farm mechanic plus a Trsee technician | Half a day to a day; may need drilling on the roof | Half a day; adapter plate per bracket type | An hour or two once the cart is built | About an hour |
| Daily on/off | About 15 min, done by the driver: hitch on, two plugs, two camera plates | About 15 min with a ladder, or left on all season | About 10 min: bar stays on, two quick-release camera plates and two plugs | About 5 min: drawbar pin, one plug | 5–10 min, but the camera position moves each time |
| Fits common tractors | Any tractor with a Cat 1 or Cat 2 hitch | Each cab and roll bar is different; a custom bracket per model | Any tractor with a front weight bracket, via an adapter plate | Any tractor with a drawbar | Only tractors with a suitable tube |
| Works during other jobs | No: the hitch is busy | Yes: can run during spraying or mowing (but spray mist on lenses) | Yes, if the job runs at 3–5 km/h. Not with a front loader | No: the drawbar is busy | Yes |
| Theft | Cameras come off nightly; the mast is not worth stealing | Roof frame stays, cameras come off | Bar stays, cameras come off nightly | The whole cart is lockable in a shed | Easy to steal if left on |
| Build cost (frame only) | $150–400 local fabrication | $150–500 per tractor model | $200–450 local fabrication | $800–2,500 (axle, wheels, frame, battery box) | $100–400 |

### C. Front tool bar on the front weight bracket (recommended)

The draft of this plan rejected a front mount because a camera low on the front only saw the bottom of the canopy and a tall front mast would block the driver's view. With portrait cameras tilted up 12° on short posts, the front position gets close to the rear mast's coverage without a tall mast. The reference rig the owner shared showed the layout works in practice.

**Structure**

- **Adapter plate** bolted to the front weight bracket using the bracket's existing holes or U-bolts around its frame. No drilling into the bonnet, grille or chassis. If the weights must stay on, the plate goes in front of them; otherwise it takes the place of the front slab.
- **Tool bar:** about 0.9 m of 80 × 80 × 4 mm square steel tube (or 60 × 60 × 4 mm on a light tractor), about 0.7 m above the ground and at least 15 cm ahead of the grille, so the radiator still gets air. It stays well inside the tractor's width.
- **Two uprights at the bar ends**, held by **quick-release clamps** so they slide along the bar to set the sideways position, with a row of holes for height from 0.9 to 1.5 m (default 1.3 m) and a top slot for a second camera at about 2.2 m.
- **Camera plate on each upright** with a **yaw swivel** (straight sideways by default, with notches every 5° up to 20° forward) and a **tilt wedge** (+12° default). Each camera sits portrait, looking outward at its row, and comes off the plate with a locking pin.
- **Enclosure with a sun hood**: a top visor plus short side flaps reaching 5–8 cm past the window, as in the photo.
- **Vibration dampers:** four wire-rope isolators under each camera plate. Wire rope copes better than rubber with the low-frequency pitching of the front axle and does not harden in the cold.
- **Spring-hinged (breakaway) uprights:** each upright pivots backward on a spring-loaded hinge if a branch or post hits it hard, then springs back to a fixed stop. Foam bumpers on the outer front corners of each enclosure.

**Suggested dimensions for Quba Orchard** (from A1, A2 and A5):

| Item | Value | Why |
|---|---|---|
| Lens offset from centreline | ±0.3 m (adjustable ±0.2 to ±0.5 m) | Leaves 0.95 m to the canopy face in 4.5 m rows (0.80 m in 4.2 m rows, 0.70 m in 4.0 m rows) |
| Overall rig width, enclosures included | about 0.9 m; never wider than the tractor minus 0.2 m | The tractor, not the rig, sets the width in the row |
| Camera height | 1.3 m (0.9–1.5 m) | Face 0.41–3.54 m in 4.5 m rows with +12° tilt |
| Optional upper camera | 2.2 m, +10° | Face 1.25–4.24 m; only if the top third is under-counted |
| Lens ahead of the front tyre's leading edge | at least 0.6 m | Keeps the tyre out of the rear edge of the 80° horizontal view (see the top view) |
| Depth range used | about 0.4–3.0 m | From the canopy face to the back of the near row (2.8 m in 4.2 m rows, 2.95 m in 4.5 m rows); anything further is the next row |

At 4.0 m rows, or if the tractor is narrower than 2 m, set the offset to ±0.25 m or fit the 2.2 m cameras. Pushing the enclosures out past the tyres (lenses ±0.9 m) leaves only 0.35 m to a Quba canopy and is not recommended here.

**Front bar compared with the rear hitch mast**

| | Front tool bar (new) | Rear hitch mast (previous) |
|---|---|---|
| View | Nothing in front of the lenses; the canopy is seen before the tractor disturbs it | Rear tyre at the edge of the view unless the mast sits 1.2 m behind the axle; branches already pushed by the cab |
| Coverage, 4.5 m rows | 0.41–3.54 m | 0.05–3.76 m |
| Both row sides per pass | Yes | Yes |
| Hitch | Free: scanning can run during spraying or mowing at 3–5 km/h | Busy: scanning is its own pass |
| Driver | Sees the cameras and hoods | Cannot see the cameras |
| Dust | Ahead of the wheel dust trail | In the dust trail |
| Vibration | Worst position; needs good isolators | Medium |
| Lever arm to the roof antenna | About 3.4 m, so heading errors weigh more | About 1.5 m |
| Fit | Adapter plate per weight-bracket type | One frame fits any Cat 1/2 hitch |

**Risks and mitigations**

| Risk | Mitigation |
|---|---|
| Branch strikes at the bar ends: the bar is the first thing in the row and low fruit-laden branches hang into the alley | Spring-hinged uprights that fold back and return to a stop; foam bumpers on the outer front corners; enclosures at least 0.1 m inside the tractor's outline; a quick look at the hoods after each block |
| Front weights removed to fit the bar: less front axle load, worse steering with a heavy sprayer behind | Mount in front of the weights where the bracket allows. The rig itself adds about 30–40 kg well ahead of the axle. Ask the owner whether the weights must stay (open question 8) |
| Overall width and length | Width set by the tractor (rule above). The bar adds about 0.5 m at the front, so headland turns need slightly more room; check on the narrowest headland |
| Mud splash from the front tyres on wet days | Lens at least 0.6 m ahead of the tyre; front mudguards if the tractor has fittings for them; hoods; wipe the windows with water before each block |
| Camera pose changes after a bump | Paint marks on every clamp bolt; a 2-minute **daily calibration check** against a fixed target in the yard (see [Calibration](#calibration-at-install)); the two-direction self-test from the architecture doc on the first row of each scan |
| Vibration from the unsprung front axle and the engine | Wire-rope isolators; the ZED X global shutter (to confirm on our units); log the ZED IMU and flag rough passes; 3–4 km/h on rough alleys |
| Engine heat haze near the grille | Keep the lenses at least 15 cm from the grille and above the hot air outlet; check the image on a hot day |
| Front loader needed on the same tractor | The bar and a loader do not fit together. Use the rear mast (A) on that tractor |

### A. Rear three-point-hitch mast (previous recommendation, now the fallback)

An A-frame welded from about 60 × 60 × 4 mm square steel tube, with Cat 1 and Cat 2 pins (pin sleeves cover both), a vertical post on the centreline and a diagonal brace up to the top-link point. Two camera plates, back to back, sit at 1.1 m. Bolt holes for a second pair sit at 2.3 m. The top of the mast must stay below the cab roof, so the cab always clears branches first.

It still has the best coverage and fits any tractor with a hitch, so keep it for tractors with a front loader, tractors without a usable front weight bracket, and narrow rows where the front bar's top coverage runs short. Practical points if it is used:

- **Set the hitch height with a mechanical stop**, not just the hydraulic lever. Many older hydraulic hitches sink slowly. Check chains or stabilisers stop the frame swinging sideways.
- **Keep the cameras at least about 1.2 m behind the rear axle.** Closer than that, the rear tyre (about 1.5 m tall) blocks the front edge of each low camera's view.
- **Fit a branch deflector**: a bent tube from the mast top forward to the tractor, so a branch that springs back after the cab passes slides over the camera instead of hitting it.
- Mount each camera plate on four small wire-rope or rubber isolators.

### B. Cab roof or ROPS frame

Mounting on the roof is attractive because the cab is the most protected, least shaken and least dusty part of the tractor. It also leaves the hitch free. But the roof edge is where the canopy rubs. On an MTZ-80/82 cab the roof is about 2.8 m high, close to the height of the trees, so roof-mounted cameras would sit in the branches and have to point down through the canopy to see trunks. It works acceptably at 4.5 m spacing and badly at 3.5 m.

A roll-bar bar like PR #16 suits small open-station tractors. With the cameras turned to portrait, it is a reasonable fallback where the hitch is busy (row 2 of the coverage table).

### D. Towed sensor cart

A small two-wheeled cart on the drawbar, carrying the mast, its own battery and the compute box. It does not depend on the tractor at all: one pin, no tractor power, the same geometry on every farm, and good vibration isolation from its own tyres. It is a good long-term product shape if Trsee moves units between farms often. For the pilot it costs more to build, adds 2–3 m in the headland turns, cannot be reversed easily, and needs its own transport between farms. Revisit after the pilot.

### E. Clamp-on modular brackets (PR #16)

PR #16's "Trsee camera bar" is well thought out as a product: one housing, two clamps, one cable, a fixed height stop, and honest notes on heat and coverage. What would need to change before it is used for counting:

1. **Coverage is quoted at the trunk line.** At the canopy face it sees 1.2–2.3 m (table above). Turning the cameras to portrait inside the housing helps (0.82–2.68 m at 4.5 m spacing). It is still worse than the front bar or the centre mast, because the cameras sit 0.6 m off centre.
2. **The roll bar is the exception, not the rule, for the likely pilot tractor.** The MTZ-80/82 family mostly has a cab, so the "cab version" the sheet mentions is the main case.
3. **The single 12 V socket cable** will shake loose and carries no surge protection (see [Power](#power-cable-routing-and-weatherproofing)).
4. **Dropping the wheel-speed sensor goes against the plan.** The plan's answer to 1–2 m GPS drift under canopy is "trunk order in row + wheel speed, not GPS alone". Without a speed input, the u-blox F9R's dead reckoning leans on its IMU alone and drifts much faster during a GPS gap. Either keep a wheel-speed sensor or use the ZED's visual odometry as the speed source, and test it.
5. **The compute box sits in the same sunlit housing above the driver**, where a summer October day can push it past its temperature limit. PR #16 notes this itself.
6. **A height stop does not fix tilt and yaw.** Every fitting on a new tractor needs the calibration drive described below.

Keep the bar for small open-station tractors and for demos. Do not use it as the counting rig for the pilot.

## Sun, glare and lighting

With north–south rows (assumption A4) and an early-morning scan, the sun is low in the east:

- The camera looking **east** sees the west face of the next row with the sun behind it: dark leaves, bright sky through the gaps, lens flare.
- The camera looking **west** sees a sunlit face with hard shadows. With the front bar, the tractor's own shadow falls behind the cameras, not across their view.
- **Driving direction does not change this.** Each pass always sees one east face and one west face.

What to do:

1. **Pick the time of day.** For north–south rows the cleanest light is roughly 10:00–15:00, when the sun is high, or any time under even overcast. A scan starting at 07:00 in October will give one backlit side per pass. If early morning is fixed for labour reasons, accept it and check accuracy for that side separately in the first field day.
2. **Fit sun hoods**: a flat top visor plus short side flaps, extending about 5–8 cm beyond the lens. Keep them narrow so they do not catch branches. For east–west rows the low sun runs along the alley, outside the camera's view, but hoods still stop stray light.
3. **Polarising filters** cut glare from waxy apple skin and wet morning leaves. They cost about one stop of light, which means longer exposure and more blur. On a stereo camera, both lenses need identical filters at the same angle, and depth needs checking afterwards. The older ZED 2i has one built in; confirm whether our ZED X units do before buying add-ons. Treat this as an experiment, not a default.
4. **Exposure and blur.** At 4 km/h and 0.95 m from the face, the image moves about 0.8 px per millisecond of exposure. Keeping blur under 2 px needs exposures of 2.5 ms or less. In shaded early-morning canopy, that only works with high gain or with added light.
5. **Lighting for consistent exposure (optional, phase 2).** One LED work light on top of each enclosure, aimed at the same patch of canopy as the camera, gives even light with no backlight problem and fills shadows in the daytime. A second light per side on the upright gives overlapping beams. The OpenWeedLocator project found night use "quite doable with an LED flood light", recommended about one light per camera with overlapping beams, and noted the daytime shadow benefit ([discussion](https://github.com/geezacoleman/OpenWeedLocator/discussions/77)). Budget 2 × 40–60 W per side. That is 160–240 W, or 13–20 A at 12 V, which needs its own fused, relayed battery feed and a check of the alternator's capacity. Strobes synced to the exposure would allow very short exposures, but they need a camera trigger output we have not confirmed on the ZED X. Leave that for later.

## Vibration, dust, branches

- **Vibration**: wire-rope isolators under each camera plate, a braced bar, the compute box in the cab on its own isolators, and cable strain relief everywhere a cable changes direction. Log the ZED IMU data so that rough passes can be found afterwards.
- **Dust and mud**: the front bar is ahead of the dust the wheels raise. On wet mornings the front tyres can throw mud forward and up. Clean the lenses before every scan with clean water and a microfibre cloth, never dry, because grit scratches the glass. Check during the field day whether a small clear protective window over each lens pair is worth it; it would need a fresh depth check.
- **Branches**: keep the rig inside the tractor's outline and the uprights below the bonnet top unless the 2.2 m cameras are fitted. The spring hinges and foam bumpers take the knocks. Check the paint marks on the clamp bolts after each scan.

## Power, cable routing and weatherproofing

**Power budget (estimate):** compute box 25–40 W, two cameras about 3–5 W each, GNSS about 1 W, 4G router 5–10 W, tablet charging 10 W. That is about 50–75 W, or 4–6 A at 12 V, before any lights.

**Wiring:**

- Take power **directly from the battery** through a 15–20 A fuse within 30 cm of the terminal, switched by a relay on the ignition. Do not use the cigarette socket: the plug shakes loose and the circuit is usually rated about 10 A.
- Feed the electronics through an **isolated, wide-input DC-DC converter** (9–36 V in). Older tractors may lack alternator load-dump protection, and ISO 16750-2 load-dump pulses can reach tens of volts. A TVS diode across the input is the usual fix ([rusEFI discussion of ISO 16750-2 load dump](https://github.com/rusefi/hw_microRusEfi/issues/113)). A wide input also covers tractors with 24 V circuits.
- Add a **small hold-up buffer** (a supercapacitor or a small LiFePO4 pack with a delay-off timer) so that an engine stall or restart in the middle of a row does not cut power while the unit is writing to its database.

**Cable routing from the front bar to the cab:**

- Use 5–10 m GMSL2 camera cables (the run is about 4–5 m on an MTZ-80/82 plus slack). Run them from the uprights along the bar, then back along the chassis rail under the bonnet side, away from the exhaust and the fan, and up into the cab through a rubber grommet or an existing cable port. Confirm the lengths Stereolabs sells.
- Keep at least 15 cm from the exhaust manifold and turbo; use heat sleeve where the route passes near them.
- Leave a loop at each spring hinge, so the upright can fold back without pulling the cable tight.
- Use a breakaway or strain-relief point at the bar, so a snagged upright pulls a connector apart rather than ripping it out of the camera.
- Put drip loops at every outdoor connector, and protect cables with spiral wrap or split conduit held by P-clips every 30 cm.

**Weatherproofing:** the ZED X is IP67. Every other outdoor part (converter if mounted outside, junctions, GNSS antenna, lights) should also be IP67. Unmated camera connectors get caps. The compute box stays in the cab, out of direct sun. Many older MTZ cabs have no air conditioning, so log the compute temperature on the first hot day.

## GNSS antenna, compute box and tablet

- **GNSS antenna:** in the middle of the cab roof. That is the highest point with the clearest sky, and the steel roof acts as a ground plane. Use a magnetic or bolted bracket; fibreglass roofs need a small steel plate under the antenna. Keep it at least 30 cm from the 4G antenna. Do not move it onto the front bar: at 1.5 m under the canopy it would lose sky view and RTK fix.
- **Record the lever arm.** Measure the offset (forward, sideways, up) from the antenna's phase centre to each camera's left lens. With the front bar it is roughly 3.4 m forward, 0.3 m to each side and 1.55 m down. Enter it in the unit's config and photograph the tape measurements. Re-measure if the antenna, bar or uprights are ever moved. Because the arm is long, heading matters: a 1° heading error moves every tree by about 6 cm, and 10° by about 60 cm. Every frame is placed using the full roll, pitch and heading from the F9R, so the arm is applied correctly when the front pitches over bumps.
- **IMU:** the simpleRTK2B Fusion board (u-blox F9R) must be bolted rigidly to the tractor body, with its axes aligned to the tractor's and the orientation entered in its config. Do not mount it on isolators. Feed it wheel speed, or plan for the visual-odometry alternative.
- **Compute box:** in the cab, behind or beside the seat, in a lockable bracket on isolators, out of direct sun, with air space around the fins.
- **Tablet or phone:** a clamp holder on the right-hand cab pillar, within reach and out of the driver's line of sight down the row, charged by USB from the protected supply. The driver only presses Start and End, so it does not need to be in the line of sight.
- **4G router:** in the cab, with its antenna on the roof.

## Speed guidance for the driver

- **Normal: 4 km/h. Range 3–5 km/h.** In July (small fruitlets) or in low morning light, keep to 3 km/h.
- Keep the speed steady and in the middle of the alley. Do not stop to look at anything.
- The tablet's speed indicator should show green for 3–5 km/h, amber at 5–6 km/h and red above 6 km/h. It already shows speed in the scan screen; only the colour bands are new.
- **Drive every alley, including the outside of the first and last rows of each block.** Otherwise the outer faces of the edge rows are never seen.
- Driving time for 5.1 ha: about 2.8 h at 4 km/h with 4.5 m rows, or 3.2 h with 4.0 m rows, plus headland turns. Plan about 3.5–4 h per full scan. The front bar does not change this, because the mast also covered both sides in one pass.
- **Scanning during another job.** With the hitch free, a scan can run during spraying or mowing, but only if that job is driven at 3–5 km/h down every alley. Many airblast sprayers run faster. If they do, scan as a separate pass.

## Calibration at install

Do this on every tractor the first time, and again whenever the bar, uprights, cameras or antenna are moved.

1. **Measure and record** with a tape and a digital inclinometer, on level ground:
   - each camera's height above the ground
   - each camera's sideways offset from the tractor centreline
   - each camera's distance ahead of the front axle
   - camera tilt, roll and yaw
   - the antenna-to-camera lever arm
   - the tyre pressures

   Photograph each measurement with the tape visible.
2. **Depth check:** stand a flat board with a printed target at 1.0 m and 2.0 m from each camera, measured with the tape. The camera's depth reading should agree within a few centimetres. If it does not, run the ZED self-calibration and check again.
3. **Live-view check:** use the technician live view (the plan keeps it for mounting only). Confirm that each camera shows the full canopy face from below the lowest branches to the top, and that the front tyre and front weights do not appear in the frame or are masked.
4. **Daily check target:** fix two printed targets on posts in the yard and paint a parking mark for the front wheels, so each target sits about 1.0 m from one camera. Record the targets' position and depth in the image at install. Every scan day, the driver parks on the mark before the first block and the unit compares the targets with the stored values. A shift of more than about 1° in tilt or yaw, or 3 cm in depth, flags the rig for a re-check before scanning. It takes about 2 minutes.
5. **Test row:**
   - Pick 10 consecutive trees in one row and hang a numbered tag on each trunk, facing both alleys.
   - Two people hand-count the fruit on each face of each tree separately. Expect about 10–20 minutes per face in October, so this is roughly 3–6 person-hours. In July, count a smaller sample.
   - Drive both alleys next to that row at 3, 4 and 5 km/h, in both directions.
   - Compare: the tree count must be 10/10 on every pass, and the fruit per face against the hand counts.
   - Record the tape-measured position of the first and last trunk and compare them with the GNSS-mapped positions.
6. **Save** the config, photos, daily-target reference and test-row results with the unit's serial number in the admin panel.

## Recommended setup for the pilot

| Item | Choice |
|---|---|
| Mount | Front tool bar on the front weight bracket via an adapter plate, no drilling into the bonnet; quick-release clamps; spring-hinged uprights at the bar ends; foam bumpers; rig inside the tractor's outline |
| Cameras | 2 × ZED X 2.2 mm, portrait, one per side facing sideways, lenses about ±0.3 m from the centreline, about 1.3 m high, tilted up about 12°, at least 0.6 m ahead of the front tyre. Second pair at 2.2 m only if the field day shows under-counting in the top third |
| Adjustment | Height 0.9–1.5 m, sideways ±0.2 to ±0.5 m, yaw 0–20° forward in 5° notches, tilt by wedge |
| Isolation | Wire-rope isolators under each camera plate |
| Sun | Top visor and side flaps; polariser as a test only |
| Lights | None for the pilot. Wiring prepared for one LED work light per enclosure (two per side in phase 2) |
| GNSS | Multi-band antenna, middle of the cab roof; lever arm (about 3.4 m forward) measured and stored |
| Positioning | simpleRTK2B Fusion bolted to the tractor body plus a wheel-speed sensor (or a tested visual-odometry substitute) |
| Compute | ZED Box Orin NX in the cab, lockable, out of the sun |
| Power | Battery feed, 15–20 A fuse, ignition relay, isolated 9–36 V DC-DC with TVS, hold-up buffer |
| Tablet | Pillar clamp, USB from the protected supply |
| Scan time | Dry, sun high (10:00–15:00) or overcast. Early morning allowed, but checked separately |
| Speed | 4 km/h (3 km/h in July) |
| Fallback | Rear hitch mast (option A) for tractors with a front loader or no front weight bracket |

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
| Front tool bar: adapter plate, 80 × 80 mm bar, two uprights with quick-release clamps, paint or galvanising (local) | 1 | $200–450 |
| Camera plates with quick release and locking pin, yaw swivel, tilt wedges, sun hoods | 2 | $60–200 |
| Wire-rope vibration isolators | 8–12 | $40–150 |
| Spring hinges for the uprights and foam bumpers | 2 | $40–120 |
| GMSL2 camera cables, 5–10 m | 2 | $160–400 |
| Cable protection: spiral wrap, heat sleeve, P-clips, grommet, strain relief | — | $30–80 |
| Power kit: fused battery lead, relay, isolated DC-DC, TVS, hold-up buffer | 1 | $150–350 |
| GNSS roof bracket and antenna cable | 1 | $20–60 |
| Cab: compute lockbox and bracket, tablet holder, USB supply | 1 | $50–150 |
| Calibration kit: inclinometer, 30 m tape, laser distance meter, target board, two yard targets on posts, numbered tree tags | 1 | $60–150 |
| **Subtotal** | | **$810–2,110** |

**Optional (phase 2):**

| Item | Qty | Price range |
|---|---|---|
| Second camera pair for 2.2 m | 2 | $1,100–1,400 |
| LED work lights with relay and wiring | 4 | $200–500 |

**First install labour:** half a day for the farm mechanic plus a Trsee technician.

**Total per unit, without the options: about $3,700–6,400.** The mount is 15–30% of that, so it is not worth saving money on the mount at the expense of coverage.

### Does the cost hold up?

- At one pilot farm of 5.1 ha scanned twice a year, about $5,000 of hardware is far more than any per-hectare fee will return. The unit has to move between the 2–3 pilot farms. The front bar needs an adapter plate per weight-bracket type (about $50–100 each), so check the tractors on the other farms before building.
- The hidden cost is people: about half a day to install, and 3–6 person-hours of hand counting per test row. Budget for these in the pilot plan; they are larger than the steel.
- A dedicated scan pass costs about 4 tractor-hours and some diesel per scan. The front bar can save that when a job at 3–5 km/h is already planned for every alley. At 5.1 ha and two scans a year the saving is small; it matters if scans become frequent or farms grow.

## Install checklist

Before the visit:

- [ ] Photos of the pilot tractor from the front, side and top, plus the front weight bracket (holes, frame size, weights on or off), battery location and voltage, and the cab cable entry
- [ ] Row spacing, canopy width, lowest-branch height and row direction measured in 3 blocks
- [ ] Bar and adapter plate built and test-fitted to the bracket; all bolts with lock nuts
- [ ] Cables, power kit and spares (fuses, P-clips, cable ties, grommets) packed

At the tractor:

- [ ] Adapter plate on the weight bracket, bar fitted at least 15 cm ahead of the grille, rig inside the tractor's outline
- [ ] Uprights clamped at ±0.3 m lens offset, height 1.3 m, spring hinges at their stops, foam bumpers on
- [ ] Cameras on the plates in portrait, tilt set, yaw straight sideways, hoods on, isolators fitted
- [ ] Cables routed along the chassis rail with heat sleeve near the exhaust, loops at the hinges, strain relief, drip loops, caps on spare connectors
- [ ] Battery feed fused within 30 cm of the terminal, relay on ignition, DC-DC and buffer mounted in the cab
- [ ] GNSS antenna on the roof centre, IMU bolted rigidly, wheel-speed sensor fitted
- [ ] Compute box locked in the cab, tablet holder fitted, 4G antenna on the roof
- [ ] Engine running: voltage at the DC-DC input logged at idle, under load and during a restart
- [ ] All offsets measured, photographed and entered in the config
- [ ] Depth check at 1 m and 2 m, live-view check, tyre and weight mask set
- [ ] Yard targets and parking mark set, reference recorded
- [ ] Driver shown Start, End, the speed colours, the daily target check, the paint marks and lens cleaning

## What to test on the first field day

1. **Coverage:** in live view, does each camera see the whole face, from below the lowest branch to the top? Repeat in the narrowest block.
2. **Test row** (10 tagged, hand-counted trees): the tree count must be 10/10 on every pass. Compare fruit per face with the hand counts, split into bottom, middle and top thirds of the canopy. A shortfall in the top third is the trigger for the 2.2 m camera pair.
3. **Speed:** 3, 4 and 5 km/h on the same row. Check fruit count, blur and tree count at each speed.
4. **Sun:** one pass early in the morning and one around midday on the same row. Compare the east-facing and west-facing results.
5. **Positioning:** GNSS track against the tape-measured trunk positions, with and without the wheel-speed input. With the long lever arm, check the trunk positions from both directions agree within 10 cm.
6. **Hardware:** compute temperature through the day, voltage dips at engine start, camera plate movement (paint marks on the bolts, checked after each pass), dust and mud on the lenses after an hour, any branch knocks on the uprights.
7. **Daily check:** park on the mark at the start and end of the day and compare the target readings.
8. **People:** time the driver's daily attach and remove. Note anything the mechanic had to improvise.
9. **Full block:** one full block from Start to End, to check row detection at headland turns, headland room with the longer front, and the upload afterwards.

Record all results against the unit serial and tractor in the admin panel, so the second farm starts from known numbers.

## Open questions

1. **Row spacing, lowest-branch height and row direction at Quba Orchard.** The front bar holds at 4.5 m spacing. At 4.0 m it misses the top of taller trees without the 2.2 m cameras; at 3.5 m both the front bar and the rear mast need the second camera.
2. **How many ZED X cameras do we have, and with which lens?** Counting both sides needs two. The plan's Variant A/B question is still open.
3. **Which tractor will the pilot use?** Exact model, cab or open station, width, and a photo of the front weight bracket. The reference photo shows a John Deere 5-series-style tractor; the plan assumes an MTZ-80/82.
4. **Must scans happen early in the morning,** or can they move to midday or overcast days? This decides whether lighting is needed in phase 1.
5. **Will scans be combined with spraying or mowing,** and at what speed? Above 5 km/h the scan has to be a separate pass.
6. **Wheel-speed sensor or visual odometry?** PR #16 dropped the sensor. The plan relies on it against GPS drift under canopy. This needs a decision and a test.
7. **Who owns the bar between seasons:** the farm or Trsee? Can it stay on the tractor all season?
8. **Must the front weights stay on** while scanning, especially with a sprayer on the hitch? This decides the adapter plate design.
9. **Does the owner want the enclosures out at the tyres, as in the photo?** In Quba's 2 m wide canopies that loses most of the canopy face (0.97–2.12 m in 4.5 m rows), so this plan keeps them near the centreline.
