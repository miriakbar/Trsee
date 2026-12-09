# Greenhouses or orchards: where Trsee should start

Draft for the founder · 9 Dec 2026 · Status: recommendation, not yet validated with greenhouse growers

## Recommendation in one paragraph

Start with orchards and run one bounded greenhouse experiment alongside it. The orchard track already has a pilot farm, hardware built for a tractor, and a model trained on apples. A team of one data scientist and one embedded engineer cannot build two products at once. Greenhouses could still be the better business: scans happen every week instead of 2–4 times a season, value per hectare is much higher, and fruit is on the plants in February–March, exactly when the orchard MVP has nothing to count. So the greenhouse question gets a cheap test: about ten grower interviews, then two visits to one greenhouse with the existing camera on a cart. Clear pass/fail criteria decide whether it becomes the second product, replaces orchards, or is parked.

## What decides it

1. **Access.** The Quba Orchard relationship exists today. Trsee has no greenhouse contact. A product with no first customer is a research project.
2. **Hardware and model fit.** The Trsee Unit (ZED X, Orin NX, GNSS, wheel-speed sensor) and the trunk-plus-GPS tree ID are designed for a tractor in open rows. Indoors, GPS is not reliable and the per-tree ID logic has to be rebuilt around rail position. The fruit detector and tracker carry over; the rest mostly does not.
3. **Scan frequency.** This is the strongest argument for greenhouses. Weekly scans give 40+ data points per house per year versus 2–4 per orchard block. That changes both revenue (if priced per scan or per hectare-month) and how quickly the model improves.
4. **Who has the pain and pays for it.** Orchard owners need a harvest estimate to sell, store and hire. Quba growers reportedly still held half their apples six months after harvest in early 2025 ([Günün Səsi, Feb 2025](https://qurium.storage.googleapis.com/gununsesi.org/fermerler-mehsullarini-niye-sata-bilmir.html)), which is a sales and storage problem a count can feed into but not solve alone. Large greenhouse exporters run weekly harvest and shipping plans and face pest-driven export bans; whether they would pay a startup for this is unknown.
5. **Team learning speed.** Apple fruit is visible roughly June to October. Heated greenhouses have fruit all year. With a two-person team, the number of real field iterations per year may matter more than any single feature.

## Context and data

### Orchards in Azerbaijan

| Fact | Value | Source / confidence |
| --- | --- | --- |
| Apple harvested area | 28,647 ha (2018) | FAOSTAT, via [mirror CSV](https://raw.githubusercontent.com/BjnNowak/playground/main/data/all_crops_area.csv). Old figure; the current area is likely higher |
| Persimmon harvested area | 10,474 ha (2018) | Same FAOSTAT file |
| New orchards planted in the last 5 years | about 30,000 ha | Agriculture minister, Nov 2025 ([Günün Səsi](https://qurium.storage.googleapis.com/gununsesi.org/kendde-hami-kend-teserrufati-ile-mesgul-olmamlidir.html)) |
| Average farm size | 1.7 ha; minister says 3–5 ha is the minimum viable fruit farm | Same source |
| Apple export revenue, Q1 2025 | $19.3M, up 17% year on year | Economic Reforms Analysis Center via [Günün Səsi, Apr 2025](https://qurium.storage.googleapis.com/gununsesi.org/az%c9%99rbaycan-alma-ixracindan-20-milyon-dollara-yaxin-qazanc-goturdu.html) |
| Intensive orchard planting subsidy | 800 AZN/ha (coefficient 4, the highest in the scheme when set in 2019) | Minister, Dec 2019 ([Günün Səsi](https://qurium.storage.googleapis.com/gununsesi.org/nazir-pambiqciliq-uzumculuk-v%c9%99-taxilciliqla-bagli-veril%c9%99c%c9%99k-dovl%c9%99t-subsidiyalarinin-miqdarini-aciqladi-r%c9%99q%c9%99ml%c9%99r.html)). Current rate not confirmed |
| Export quality risk | 163 t of apples bound for Turkey blocked for pesticide residue, Oct 2025 | Food Safety Agency via [Günün Səsi](https://qurium.storage.googleapis.com/gununsesi.org/olk%c9%99mizd%c9%99n-turkiy%c9%99y%c9%99-alma-ixracina-icaz%c9%99-verilm%c9%99di.html) |

Main apple regions are Quba and Qusar in the north-east; pomegranate and persimmon grow mostly in the central lowlands and the south. A national programme for agriculture for 2026–2030 was approved on 25 May 2026 ([Günün Səsi](https://qurium.storage.googleapis.com/gununsesi.org/abseronda-sahibkarlarla-gorus-kecirildi-fotolar.html)); its support lines for agri-tech were not checked.

What this means: there are many orchard hectares, but they are split across many small farms. The buyers worth selling to are the intensive orchards planted in the last decade (trellised, uniform rows, often 10 ha and up). How many of those exist is the most useful number we do not have.

### Greenhouses in Azerbaijan

| Fact | Value | Source / confidence |
| --- | --- | --- |
| Greenhouse area, Absheron district alone | about 700 ha (2026) | Absheron district executive, Jun 2026 ([Günün Səsi](https://qurium.storage.googleapis.com/gununsesi.org/abseronda-sahibkarlarla-gorus-kecirildi-fotolar.html)) |
| National greenhouse area | Not found. Estimate: low thousands of hectares, with Absheron, Khizi, Shamakhi, Lankaran and Masally as the main areas | **Estimate.** Confirm from stat.gov.az or agrodata.az |
| Tomato exports, Jan–Sep 2024 | $139.6M, the second-largest non-oil export after cotton fibre | [Günün Səsi, Oct 2024](https://qurium.storage.googleapis.com/gununsesi.org/az%c9%99rbaycandan-%c9%99n-cox-ixrac-edil%c9%99n-uc-m%c9%99hsul-hansilardir.html) |
| Tomato exports, Jan 2025 | 13,040 t, $14.7M (winter months are greenhouse tomatoes) | State Customs Committee via [Günün Səsi](https://qurium.storage.googleapis.com/gununsesi.org/az%c9%99rbaycan-pomidor-ixracini-artirdi.html) |
| Tomato exports to Russia | about $300–350M a year | One economist's estimate, 2023 ([Günün Səsi](https://qurium.storage.googleapis.com/gununsesi.org/rusiya-az%c9%99rbaycandan-pomidor-idxalina-qadaga-qoydu.html)). Treat as rough |
| Pest-driven export ban | Russia banned Azerbaijani tomatoes in July 2023 after finding South American tomato moth (*Tuta absoluta*) | Same source |
| Export approval per farm | Russia approves greenhouse exporters one by one (for example Aqroterm in Khizi, Dec 2020) | [Günün Səsi, Dec 2020](https://qurium.storage.googleapis.com/gununsesi.org/xizidan-rusiyaya-pomidor-ixrac-olunacaq.html) |
| Tomato / cucumber harvested area (open field and covered) | 19,584 ha / 11,311 ha (2018) | FAOSTAT mirror CSV above. Most of this is open field |

What this means: the greenhouse sector is concentrated in fewer, larger, export-oriented operators who sell to Russia on weekly volumes. That is a better buyer profile for software than 1.7 ha farms. Two splits matter, and the data for both is missing:

- **Modern glass or poly greenhouses with heating pipe rails** (typical of the large Absheron, Khizi and Shamakhi operations). A camera trolley can run on the rails, so scanning can be cheap and frequent.
- **Simple unheated tunnels** (common around Lankaran and Masally, by our estimate). No rails, narrow paths, spring season only. Scanning would be handheld or cart-based, and the operators are smaller.

### Nearby markets (estimates, not checked in this run)

| Market | Orchards | Greenhouses |
| --- | --- | --- |
| Georgia | Apple belt in Shida Kartli; mostly small farms | Small sector, growing with state co-financing |
| Uzbekistan, Kazakhstan | Large intensive orchard expansion over the last decade | Uzbekistan has a big greenhouse sector serving Russia and Kazakhstan |
| Turkey | Large apple producer (Isparta, Karaman, Niğde) with existing ag-tech vendors | One of the largest protected-cultivation areas in the world, centred on Antalya and Mersin. Our estimate is tens of thousands of hectares; confirm via TÜİK |

Both directions have a regional market. Turkey is the largest of these markets and also has the most local competition.

## Comparison

### Customer pain and willingness to pay

| | Orchards | Greenhouses |
| --- | --- | --- |
| Who pays | Owner or manager of an intensive orchard; later buyers, insurers, banks | Owner or head grower of a commercial greenhouse; exporters |
| Decisions the count changes | Pre-sale contracts and price talks, cold-storage booking, harvest crew size, thinning after fruit set, replanting missing trees | Weekly harvest volume forecast for buyers and trucks, picker scheduling, early pest and disease spotting (*Tuta absoluta*, whitefly), ripening speed vs. climate settings |
| How often the decision is made | 2–4 times per season | Every week, all year in heated houses |
| What they use today | Eye estimates, a few hand-counted trees, last year's numbers | Head grower walks rows and counts sample plants; scouts check sticky traps; climate computer data |
| Evidence of pain | Quba growers unable to sell half their apples months later ([source](https://qurium.storage.googleapis.com/gununsesi.org/fermerler-mehsullarini-niye-sata-bilmir.html)); export rejections on residue | 2023 Russian ban over tomato moth; weekly export volumes |
| Willingness to pay | Unknown. Small farms, low margins, subsidy-minded | Unknown. Higher revenue per hectare, so a higher price per hectare is plausible |

Neither willingness to pay has been tested. The orchard side has a counterweight: an accurate count does not help a grower who cannot find a buyer at any price. The pilot has to show which decision the count actually changed.

### Scans per year and the revenue model

| | Orchard block | Greenhouse house |
| --- | --- | --- |
| Useful scans per year | 2–4 (blossom, after fruit set, pre-harvest) | 40–50 (weekly) in heated houses; 15–25 in seasonal tunnels (estimate) |
| Natural pricing | Per hectare per season | Per square metre or hectare per month |
| Labelled data per year | A few thousand tree faces per farm, in one window | Continuous; ground truth arrives every week as the harvest weight |
| Cost to serve per scan | One tractor pass the farm already makes | Near zero if a trolley runs on rails; a person's time if it is handheld |

The greenhouse model gets a free accuracy check every week: the forecast for next week is compared with what was actually picked and weighed. Orchards get this check once a year, at harvest. For a team trying to prove accuracy, that difference is large.

### Technical difficulty

| Problem | Orchards | Greenhouses |
| --- | --- | --- |
| Lighting | Sun, shade, glare; changes through the day | More even, but supplementary lights (if used) and whitewashed glass shift colour |
| Occlusion | Leaves hide fruit; two faces per tree | Dense leaf walls; trusses hidden behind leaves, stems and other trusses |
| Positioning | GPS works outdoors (1–2 m drift under canopy, handled by trunk order and wheel speed) | GPS unreliable indoors. Position comes from a rail encoder, row markers or QR tags |
| Target stability | Fruit stays on the tree until harvest | Fruit is picked every week; plants are lowered and leaves removed. The count is a flow, not a stock |
| What "yield" means | Fruit count × size × drop rate → tonnes per block | Fruits or trusses at each ripeness stage × ripening speed (temperature-driven) → kg next week |
| Environment | Dust, heat, vibration on a tractor | Humidity, condensation on the lens, heat; less vibration |

Neither is easy. Orchards have the harder imaging; greenhouses have the harder forecasting model, because harvesting changes what is on the plants every week.

### Hardware form factor

- **Orchards:** the Trsee Unit on the tractor, as in the plan. The driver presses Start and End.
- **Greenhouses, modern houses with pipe rails:** a trolley that runs on the heating pipes, pushed by a worker during routine rounds or motorised. Ecoation's OKO is, to our knowledge, a mobile sensor platform moved down the rows; iUNU's LUNA uses cameras on rails; both are aimed at large North American and European greenhouses (company material, not re-verified in this run).
- **Greenhouses, tunnels:** handheld rig or a simple push cart, which means much more labour per scan.

The ZED X and Orin NX can go on a cart for a test without new parts. A production greenhouse unit would need a different mount, a rail encoder instead of GNSS, condensation protection, and probably a cheaper camera, since weekly scanning across many houses only pays if the unit is cheap.

### Reuse of the existing apple work

| Part | Reuse in greenhouses |
| --- | --- |
| Detector training pipeline, tracker, depth filter for the near row | High: same methods, new labels. A public high-wire tomato dataset exists ([tomato_greenhouse_dataset](https://github.com/akshaykburusa/tomato_greenhouse_dataset), CC BY 4.0) |
| Apple fruit weights | Low. Tomatoes, cucumbers and peppers look different and grow in trusses |
| Trunk-based tree ID and GPS assignment | None. Plants are identified by row and rail position |
| Edge pipeline, offline storage, sync, cloud, admin panel | High |
| Driver app (Start/End) | Medium: same idea, different user (a greenhouse worker) |
| Yield model (count × size × drop) | Low. Needs a ripening-speed model |

Rough estimate: about half of the software carries over (infrastructure, tracking, sync). Most of the parts that make orchard counting accurate (tree ID, apple model) have to be redone.

### Competition

| Segment | Players | What it means for Trsee |
| --- | --- | --- |
| Orchard scanning | Green Atlas (Australia; vehicle-mounted Cartographer), Orchard Robotics / Orchard AI (US; FruitScope cameras on farm vehicles; $22M Series A in 2025 per [TechCrunch](https://techcrunch.com/2025/09/03/orchard-robotics-founded-by-a-thiel-fellow-cornell-dropout-raises-22m-for-farm-vision-ai/); reported acquired by John Deere on 19 Nov 2026, per a [public record citing Deere's press release](https://github.com/Sigil-Wen/tf.directory/pull/2)), Aerobotics (South Africa; drone and phone scouting), Hectre (New Zealand; phone-based fruit sizing), Tevel (Israel; flying harvest robots) | Strong players exist, but none is known to be active in Azerbaijan. The Deere deal (if confirmed) shows orchard counting is valued and may reach the region later through Deere dealers |
| Greenhouse monitoring | Ecoation (Canada), iUNU (US), Koidra (US; autonomous climate control), Priva and Hoogendoorn (Netherlands; climate computers and labour registration, already installed in many modern greenhouses) | The large Azerbaijani greenhouses are often built turnkey with Dutch or Turkish climate systems. Those vendors are already present and could add yield modules. Trsee would sell alongside them, not against them |

Competitor descriptions come from general knowledge of their public material; their websites could not be opened from this environment, so check before quoting them externally.

### Sales cycle and access

- **Orchards:** Quba Orchard is a live relationship with sample data already in the prototypes. The next farms are likely reachable through the same network in Quba and Qusar. Selling to small farms one by one is slow; agronomist networks, cooperatives or the State Agrarian Development Centres could shorten it.
- **Greenhouses:** fewer, larger buyers. One signed operator could cover tens of hectares. These are businesses with procurement, foreign equipment suppliers and head growers who expect proof. No introduction exists yet.

### Seasonality and learning speed

| | Orchards (apple) | Greenhouses (heated tomato/cucumber) |
| --- | --- | --- |
| Fruit visible | About June to October | All year; main export season is winter to spring |
| Feb–Mar 2027 MVP window | Trees only, no fruit (the plan already flags this) | Full production |
| Real field iterations per year | One season | Weekly |

The plan says fruit counting in February–March must be shown on citrus in Lankaran–Astara or on recorded autumn footage. A greenhouse test day in the same window gives live fruit, live ground truth and a second market signal from the same trip.

## Scoring

Scores are 1 (poor) to 5 (strong) for Trsee as it is today: two technical people, one orchard pilot, a tractor rig. Weights reflect what matters most for a first market.

| Criterion | Weight | Orchards | Greenhouses | Why |
| --- | ---: | ---: | ---: | --- |
| Customer pain and willingness to pay | 20 | 3 | 4 | Greenhouse decisions are weekly and tied to export volumes; neither is validated |
| Reachable market (Azerbaijan + near) | 15 | 4 | 3 | More orchard hectares; greenhouse buyers fewer but larger. National greenhouse area unknown |
| Scan frequency (revenue and data) | 10 | 2 | 5 | 2–4 vs 40–50 scans per year |
| Technical difficulty for this team | 15 | 3 | 3 | Different hard problems: imaging outdoors vs forecasting a flow indoors |
| Fit with existing hardware | 10 | 5 | 3 | Tractor rig exists; cart is a test rig only |
| Reuse of apple model and tree ID | 10 | 5 | 2 | Infrastructure carries over; models and ID do not |
| Local competition | 5 | 4 | 3 | Climate-system vendors already sit in large greenhouses |
| Sales access today | 10 | 5 | 2 | Pilot farm vs no contact |
| Learning speed (seasonality) | 5 | 2 | 5 | One season vs all year |
| **Weighted score (out of 5)** | **100** | **3.65** | **3.30** | |

**Sensitivity.** Two pieces of evidence would flip the result. If interviews show strong greenhouse willingness to pay (pain 4 → 5) and one operator agrees to a paid pilot (access 2 → 4), greenhouses score 3.70 against 3.65 for orchards. In the other direction, if Quba Orchard and two other orchards decline to pay after the season, orchard pain drops to 2 and the orchard score falls to 3.45. The current gap is small, and it rests on access and reuse, not on market quality. That is why the recommendation includes a greenhouse test instead of a flat "orchards only".

## Pressure test

The weakest points in this recommendation, stated plainly:

- **The orchard revenue case is thin.** The pilot is 5.1 ha. At any realistic per-hectare price, the pilot pays nothing meaningful. The orchard case depends on finding intensive orchards of 20 ha and more, and we have no count of them.
- **"Access" is a weak moat.** One relationship does not prove a market. If greenhouse interviews go well, the access gap could close in a few meetings.
- **Sunk-cost risk.** Part of the orchard score comes from work already done (rig, model). That is a reason to finish the pilot, not proof that orchards are the better market.
- **Greenhouse estimates are soft.** Scan frequency and value per hectare favour greenhouses, but the national area, the share of houses with pipe rails, and willingness to pay are all assumptions.
- **Export politics cut both ways.** Russian bans (tomatoes in 2023) hurt greenhouse operators' budgets, and also make early pest detection more valuable to them.
- **Focus.** Any greenhouse work takes time from the February–March MVP. The experiment below is sized to take a few field days, not a parallel product build.

## What would change the recommendation

Switch toward greenhouses as the main focus if:

1. At least 5 of about 10 commercial greenhouse operators (houses with pipe rails, 2 ha and up) describe weekly forecasting or pest scouting as a costly problem, and at least one offers a paid pilot or a letter of intent; **and**
2. The greenhouse test day reaches fruit counts within ±15% of hand counts on sample plants and positions plants along the row without GPS; **and**
3. The orchard track stalls: Quba Orchard will not pay for the next season, or no other intensive orchard over 10 ha signs up.

Stay with orchards only (park greenhouses) if interviews show greenhouse operators already get forecasts from their climate-system vendor, or will not let outside hardware on their rails.

Run both as two products only if the team grows by at least one engineer, because the greenhouse product needs its own positioning, mount and forecasting model.

## Cheap validation plan

Each step has a gate. Do not start the next step until the gate is passed.

**Step 1. Desk check.**
Get the national greenhouse area by region and type from stat.gov.az or agrodata.az. List greenhouse operators with houses of 2 ha and up, including Russian-approved exporters. Ask Quba Orchard's owner how many intensive orchards over 10 ha exist in Quba and Qusar and who owns them.
*Gate:* at least 15 named greenhouse operators with pipe-rail houses, and at least 10 named intensive orchards over 10 ha. If greenhouses fall short, stop the greenhouse track.

**Step 2. Interviews (about 10 greenhouse, about 5 orchard).**
Greenhouse operators in Absheron, Khizi, Shamakhi and Lankaran–Masally; orchard owners in Quba and Qusar. Same questions for both:
- How do you forecast next week's (or this season's) harvest today? Who does it, and how long does it take?
- When was the forecast last wrong, and what did that cost (missed truck, unsold stock, extra pickers)?
- How do you find pests and disease today? What did the 2023 tomato ban cost you? (greenhouse only)
- Do you already get yield data from your climate-system or labour-registration vendor?
- Would you let us put a camera trolley on your rails (or a camera on your tractor) for one day?
- If a weekly (or per-season) report gave counts per row, what would you pay per hectare per month (or per season)?

*Gate A (greenhouse):* at least 5 of 10 describe a costly forecasting or scouting problem, and at least 3 agree to a test day.
*Gate A (orchard):* at least 3 of 5 name a decision a count would change and give a price range.

**Step 3. Greenhouse test, two visits one week apart.**
Put the existing ZED X and Orin NX on a pipe-rail trolley or push cart, with a simple wheel encoder for position. Record 3–5 rows. Hand-count fruit or trusses, by ripeness stage, on 30 tagged plants. Repeat a week later and get the operator's actual harvest weight for those rows.
- Use the public tomato dataset plus a few hundred labelled frames from visit one.
- Note condensation, lighting, path width and how the trolley moves on the rails.

*Gate B:* fruit count within ±15% of hand count on the tagged plants; plants matched between the two visits by rail position; the operator says which decision the report would change, and names a price or signs a letter of intent.

**Step 4. Decision.**
- Gate A and Gate B passed, orchard pilot on track → greenhouse becomes the second product. It starts after the orchard MVP gate in March, with a paid pilot at the operator from Step 3.
- Gate A and Gate B passed, orchard pilot stalls → switch the main focus to greenhouses and keep the orchard work as a seasonal add-on.
- Either greenhouse gate fails → park greenhouses, write down why, and revisit after the first full apple season.

The orchard track keeps its own gates from the plan: tree count at least 98%, fruit count within ±10% of hand counts, and the Quba owner agreeing to pay for the next season.

## Open questions for the founder

1. Do you or your network know anyone running a commercial greenhouse in Absheron, Khizi or Shamakhi who would take a meeting?
2. How many intensive orchards over 10 ha does the Quba Orchard owner know of in Quba and Qusar?
3. Has Quba Orchard said what it would pay, or which decision it would use the count for?
4. Is the February–March demo meant for investors, for the pilot farm, or both? A greenhouse test day helps the first more than the second.
5. Would you consider pomegranate and persimmon (already on the roadmap) before any greenhouse crop? They keep the tractor rig and extend the orchard season.

## Sources

Azerbaijani news sources were read through the Günün Səsi archive mirror; most cite official bodies (State Customs Committee, Ministry of Agriculture, district executives). Company websites could not be opened from this environment, so competitor descriptions are unverified.

- Absheron greenhouses (700 ha) and 2026–2030 state programme: [Günün Səsi, 5 Jun 2026](https://qurium.storage.googleapis.com/gununsesi.org/abseronda-sahibkarlarla-gorus-kecirildi-fotolar.html)
- Tomato exports Jan 2025: [Günün Səsi, 17 Feb 2025](https://qurium.storage.googleapis.com/gununsesi.org/az%c9%99rbaycan-pomidor-ixracini-artirdi.html)
- Top non-oil exports Jan–Sep 2024: [Günün Səsi, 31 Oct 2024](https://qurium.storage.googleapis.com/gununsesi.org/az%c9%99rbaycandan-%c9%99n-cox-ixrac-edil%c9%99n-uc-m%c9%99hsul-hansilardir.html)
- Russian tomato ban, July 2023: [Günün Səsi, 18 Jul 2023](https://qurium.storage.googleapis.com/gununsesi.org/rusiya-az%c9%99rbaycandan-pomidor-idxalina-qadaga-qoydu.html)
- Khizi greenhouse approved for Russia: [Günün Səsi, 15 Dec 2020](https://qurium.storage.googleapis.com/gununsesi.org/xizidan-rusiyaya-pomidor-ixrac-olunacaq.html)
- Apple exports Q1 2025: [Günün Səsi, 30 Apr 2025](https://qurium.storage.googleapis.com/gununsesi.org/az%c9%99rbaycan-alma-ixracindan-20-milyon-dollara-yaxin-qazanc-goturdu.html)
- Quba apples unsold: [Günün Səsi, 16 Feb 2025](https://qurium.storage.googleapis.com/gununsesi.org/fermerler-mehsullarini-niye-sata-bilmir.html)
- Apples to Turkey blocked: [Günün Səsi, 30 Oct 2025](https://qurium.storage.googleapis.com/gununsesi.org/olk%c9%99mizd%c9%99n-turkiy%c9%99y%c9%99-alma-ixracina-icaz%c9%99-verilm%c9%99di.html)
- New orchards and farm size: [Günün Səsi, 13 Nov 2025](https://qurium.storage.googleapis.com/gununsesi.org/kendde-hami-kend-teserrufati-ile-mesgul-olmamlidir.html)
- Orchard subsidy coefficients: [Günün Səsi, 24 Dec 2019](https://qurium.storage.googleapis.com/gununsesi.org/nazir-pambiqciliq-uzumculuk-v%c9%99-taxilciliqla-bagli-veril%c9%99c%c9%99k-dovl%c9%99t-subsidiyalarinin-miqdarini-aciqladi-r%c9%99q%c9%99ml%c9%99r.html)
- FAOSTAT harvested areas 2018: [mirror CSV](https://raw.githubusercontent.com/BjnNowak/playground/main/data/all_crops_area.csv)
- Orchard Robotics funding: [TechCrunch, 3 Sep 2025](https://techcrunch.com/2025/09/03/orchard-robotics-founded-by-a-thiel-fellow-cornell-dropout-raises-22m-for-farm-vision-ai/); Deere acquisition as recorded in [tf.directory PR #2](https://github.com/Sigil-Wen/tf.directory/pull/2), citing [Deere's press release](https://www.deere.com/en-us/john-deere-news/john-deere-acquires-orchard-ai) (not opened directly)
- Public greenhouse tomato dataset: [akshaykburusa/tomato_greenhouse_dataset](https://github.com/akshaykburusa/tomato_greenhouse_dataset)
- Trsee plan: `docs/product-vision-mvp-architecture.pdf` (7 Dec 2026)
