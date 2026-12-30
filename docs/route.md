# First route: shortlist and pick

*Design note, 2026-12-04. Napkin-grade; cost and CO2 per km are ±50%.*

**Pick: Sydney–Melbourne.** It is Australia's busiest air route (8.8M flyers in 2025), has no fast rail, and the vactrain would cut the trip from ~3.5 h by plane (11 h by train) to 71 min. That makes it the only candidate that pays back its tunnel's embodied CO2 in under a decade (~9 years). It sits slightly over the 700 km target window at 713 km. London–Edinburgh is the runner-up.

> The cost and CO2 figures on this page use the early "twin 4.5 m bores all the way" assumption. The later, more detailed [tunnel cost model](tunnel-cost.md) brings Sydney–Melbourne down to about A$35–37 bn and 6 Mt CO2 with 3.0 m tubes and trenching. The route ranking doesn't change.

## How the routes are judged

A first line has to prove the concept, so it should win big on time, replace a lot of flights, and avoid nasty rock. Five things are scored for each route:

- **Demand:** yearly air passengers on the city pair, plus rail where it competes. Flights are the market a vactrain steals, and the CO2 it saves.
- **Time gain:** today's best door-to-door option (rail, or air incl. ~2 h airport overhead) against the vactrain.
- **Geology:** soft, uniform, dry rock (chalk, mudstone, shale, limestone) bores fast and cheap. Hard granite, fault zones, karst and water-bearing sand are slow and risky.
- **Alignment:** at 650 km/h with ~1 m/s² lateral, the minimum curve radius is v²/a ≈ 33 km; with a comfort margin, **~40 km**. The route must fit a near-straight line between city centres, so the detour factor (route length / straight-line distance) should stay under ~1.1.
- **Cost and embodied CO2:** scales with route length, since it is two bores all the way.

### Shared assumptions

| Item | Value |
| --- | --- |
| Cruise speed | 650 km/h |
| Accel / decel | 1 m/s²: 3 min and ~16 km per end at 650 km/h |
| Tube | 2 bores, 4.5 m inner (Kantrowitz at 600 km/h), ~5.5 m bored |
| Lining | 0.3 m concrete segments + ~10 mm steel liner for vacuum tightness |
| Tunnel cost | €50–100M per route-km (twin small bore, incl. shafts, cross-passages, vacuum kit) |
| Embodied CO2 | ~8–12 kt CO2 per route-km (concrete ~4 kt + steel liner ~4.5 kt + spoil, cross-passages) |
| Flight CO2 | ~0.13 kg CO2e per passenger-km, short-haul incl. high-altitude effects (UK government factor) |

The cost and CO2 per km are napkin numbers from typical small-diameter TBM projects, so treat them as ±50%. They matter mostly for comparing routes against each other.

## Comparison of the five candidates

Sydney–Melbourne has 3–7× the flyers of any other candidate and pays back its embodied CO2 in about 9 years, against 28+ for the rest.

| Route | Straight line (km) | Air passengers / yr | Best today (city centre to city centre) | Vactrain at 650 km/h | Geology | Build cost (€bn) | Embodied CO2 (Mt) | CO2 payback if all flyers switch |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **Sydney–Melbourne** | 713 | 8.8M (2025) | Fly ~3.5 h (1h25 flight); train ~11 h | **71 min** | Good to mixed: sandstone and siltstone at the ends, hard fold-belt rock in the middle | 37–74 | ~7.4 | **~9 yrs** |
| London–Edinburgh | 534 | 2.9M (2025) | Train ~4h20; fly ~3.5 h | 55 min | Mixed: chalk and clay south, old coal-mine workings in the middle, hard greywacke in the Southern Uplands | 28–56 | ~5.6 | ~28 yrs |
| Madrid–Barcelona | 505 | ~1.5–2M (approx.) | Train 2h30 (81.5% of the market) | 52 min | Mixed: soft basins, but gypsum and karst limestone in the Iberian Range and Ebro valley | 27–53 | ~5.3 | ~45 yrs |
| Toronto–Montreal | 504 | ~1.5–2M (approx.) | Fly ~3.5 h; train ~5 h | 51 min | Good: flat-lying shale and limestone, short granite crossing near Kingston | 26–52 | ~5.3 | ~47 yrs |
| New York–Washington | 328 | ~1M (approx.) | Acela ~2h50 | 35 min | Poor: wet coastal-plain sands for long stretches, hard schist at the ends | 17–35 | ~3.5 | ~68 yrs |

How these are worked out: vactrain time = 3 min accelerating + cruise + 3 min braking over a route ~4% longer than the straight line. Cost and CO2 use the per-km ranges in the assumptions above. Payback = embodied CO2 ÷ (flyers × straight-line km × 0.13 kg). It ignores the vactrain's own electricity, which is small next to the build. Air numbers marked approx. are estimates from airline schedules, not official route statistics.

## Route notes

### Sydney–Melbourne (713 km)

- **Demand:** Australia's busiest air route, 8.8M passengers in 2025 and growing 9% a year. There is no fast rail at all, so the vactrain competes only with planes.
- **Alignment:** the straight line runs inland past Goulburn, Yass and Albury through farmland and low ranges. A 40 km curve radius fits easily outside the two cities, and a Canberra stop is a small detour.
- **Geology:** Sydney sits on Hawkesbury Sandstone and Melbourne on Silurian siltstone, both well-known easy tunnelling ground. The middle crosses the Lachlan Fold Belt, harder folded sediments and granite, which bore slower. Low earthquake risk throughout.
- **Catch:** 713 km is just over the 700 km window, and it is the most expensive build in absolute terms.

### London–Edinburgh (534 km)

- **Demand:** 2.9M flyers in 2025 across five London airports, plus 2.1M London–Glasgow flyers that a Y-branch could grab later.
- **Alignment:** the straight line roughly shadows the East Coast Main Line. Deep tunnel means towns on the surface don't bend the route.
- **Geology:** London Clay and chalk are tunnelling heaven. Further north, abandoned coal-mine workings in Yorkshire and the North East are a real hazard for a vacuum-tight tube, and the Southern Uplands are hard greywacke.
- **Catch:** UK tunnel costs are among the world's highest, and HS2's troubles make a new megaproject a tough sell.

### Madrid–Barcelona (505 km)

- **Demand:** huge, but already won by rail: 14.6M train trips on the corridor in 2024 and 81.5% of the train-plus-plane market.
- **Geology:** Madrid's soft basin sediments are cheap to bore, and Spain builds tunnels for a fraction of UK or US prices. But the existing high-speed line had well-known trouble with gypsum and karst near Zaragoza, which dissolves and collapses.
- **Catch:** the vactrain saves ~1h40 against a fast, cheap electric train. Little CO2 to win, and a weak sales pitch.

### Toronto–Montreal (504 km)

- **Demand:** a busy air shuttle, plus a slow ~5 h train. The Alto high-speed rail project (300 km/h, construction from 2029 on Ottawa–Montreal first) will take the rail market.
- **Geology:** the best of the five. Flat-lying Ordovician shale and limestone along Lake Ontario, plus a short crossing of Canadian Shield granite near Kingston.
- **Catch:** fewer flyers, and Alto arrives first, so the vactrain would compete with a brand-new railway.

### New York–Washington (328 km)

- **Demand:** big corridor, but Acela already takes most trips and air traffic is modest.
- **Geology:** long stretches of wet, soft coastal-plain sands, the worst ground for a vacuum tube. US tunnel costs are the world's highest.
- **Catch:** at 328 km, the 3 min accel and braking eat a lot of the gain. A 35 min trip is great, but Acela at 2h50 is good enough for many.

## Recommendation

**Build Sydney–Melbourne first; keep London–Edinburgh as the runner-up.**

1. **It replaces the most flights.** 8.8M flyers a year is the whole point of a vactrain: kill short-haul flights, not compete with good trains.
2. **No rival to beat.** Every other route either has fast rail already (Madrid, New York) or is getting it (Toronto, via Alto). Sydney–Melbourne goes from 11 h by train to 71 min.
3. **Fastest CO2 payback by far.** About 9 years against 28–68 for the others, because the build cost is similar but the flights saved are 3–7× larger.
4. **It fits the current pod design.** 8.8M a year is ~670 passengers an hour each way over an 18 h day, inside the ~1,200/h that 40-seat pods every 2 minutes give. Coupled pods can come later.
5. **Geology is workable.** Easy rock at both city ends, where stations and tight curves go. The hard middle is the only slow bit, and the straight inland line keeps 40 km curves easy.

**Runner-up: London–Edinburgh.** Second-best on flights saved, keeps the baseline numbers valid, and can branch to Glasgow. Old mine workings and UK tunnel prices are the drawbacks.

### Risks and open questions

- [ ] 713 km is 13 km over the brief's window. All energy numbers so far assume 500 km, so they need a rerun (coast phase is 40% longer, so magnetic drag losses grow).
- [ ] Check how much of the Lachlan Fold Belt section is granite versus softer sediment. That decides boring speed and cost.
- [ ] Decide on a Canberra stop: adds one station and some time, but adds a third city to the demand.

## Sources

- [BITRE domestic aviation activity, December 2025](https://www.bitre.gov.au/sites/default/files/documents/domestic-aviation-activity-publication-december-2025%20.pdf) (Sydney–Melbourne 8.80M passengers)
- [UK CAA Table 12.2, domestic air passenger traffic 2025](https://www.caa.co.uk/Documents/Download/24007/87fb7670-4e10-4aeb-942d-509238aa25a1/17595) (London–Edinburgh 2.91M, London–Glasgow 2.10M)
- [Ara: Madrid–Barcelona high-speed fares 35% cheaper since 2019](https://en.ara.cat/economy/high-speed-trains-between-barcelona-and-madrid-have-become-35-cheaper-since_1_5468261.html) (14.6M rail trips, 81.5% rail share)
- [CNMC rail liberalisation review 2024](https://www.cnmc.es/sites/default/files/editor_contenidos/Notas%20de%20prensa/2025/20250922_NP_INF_Balance_Liberalizaci%C3%B3n_2024%20%28en%29.pdf)
- [Transport Canada: Ottawa–Montreal chosen as Alto's first segment](https://www.canada.ca/en/transport-canada/news/2025/12/full-speed-ahead-ottawamontreal-chosen-as-starting-point-for-alto-high-speed-rail.html)
- [Transit Costs Project: what the data is telling us](https://transitcosts.com/new-data/) (Spain cheap, UK and US expensive)

Geology, travel times, Toronto–Montreal and New York–Washington air numbers, and the cost and CO2 per km are approximate, from general knowledge rather than a fetched source.
