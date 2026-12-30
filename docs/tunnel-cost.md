# Tunnel cost and CO2: Sydney–Melbourne

*Design note, 2026-12-04. Napkin model with sourced unit rates. Script and outputs: [models/tunnel-cost](../models/tunnel-cost/).*

Twin 3.0 m tubes, bored only under the cities and the hills and buried in a trench across the 543 km of farmland, cost about **A$35–37 bn** (2025 dollars). That is **44% less** than the old plan of twin 4.5 m bored tunnels (A$65 bn), and embodied CO2 drops from 10.0 to about 6 million tonnes. Who builds it matters as much as how: the same design is A$21 bn at Spanish/Italian prices and A$53 bn at a 50% premium.

## Sydney–Melbourne results

The route is 713 km. The model splits it into 50 km under Sydney and Melbourne suburbs (bored, 40 m deep), 120 km of hills and ridges (bored, 30 m deep) and 543 km of farmland. Those splits are a guess, not a surveyed alignment. Costs are out-turn estimates in 2025 Australian dollars, including 30% indirects and 25% contingency, priced at UK/HS2 levels.

| Scenario | Cost (A$ bn) | A$ M per route-km | Embodied CO2 (Mt) | CO2 payback vs flights |
| --- | --- | --- | --- | --- |
| A. Old plan: twin 4.5 m TBM bores the whole way | 65.1 | 91 | 10.0 | 12.2 yr |
| B. Twin 3.0 m TBM bores the whole way | 48.8 | 68 | 6.1 | 7.5 yr |
| C. One 6.3 m bore split by a centre wall, the whole way | 55.8 | 78 | 10.1 | 12.4 yr |
| D. Twin 3.0 m: bored in cities and hills, trench in farmland | 36.6 | 51 | 6.1 | 7.5 yr |
| E. Like D, but cities and hills as one bore with a centre wall | 38.2 | 54 | 7.0 | 8.6 yr |
| F. Like D, with 2.8 m tubes (650 km/h instead of 700) | 35.0 | 49 | 5.6 | 6.9 yr |

Payback assumes all 8.8 million yearly Sydney–Melbourne flyers switch, saving 0.82 Mt of CO2 a year at 0.13 kg per passenger-km. That is optimistic: if half switch, double the years. The cost covers the tube only. Stations, the guideway magnets, motors, pods and city land are not in it.

Digging time is manageable. One 3.0 m TBM bores about 10 km a year, so the 340 tube-km of bored sections in D take about 33 machine-years, or roughly 4 years with 8 machines.

## Biggest savings, ranked

| Lever | Change | Saving | Notes |
| --- | --- | --- | --- |
| Who builds it | UK-level prices to Spanish/Italian-level (x0.6) | A$15.6 bn on D (A$36.6 to 21.0 bn) | Not engineering. Spain, Italy and Korea build tunnels for about half what the UK, US and Australia pay. A 50% premium instead pushes D to A$52.6 bn. |
| Shrink the tubes | 4.5 m to 3.0 m, still all bored (A to B) | A$16.4 bn (25%) | The relief holes and nose compressor from the air model pay for themselves many times over. |
| Trench the farmland | Bore only cities and hills, trench 543 km (B to D) | A$12.2 bn (25%) | Two buried steel pipes in one trench, 2 m of soil on top. Same CO2 as boring, because the steel pipe emits about as much as the concrete lining. |
| Shrink further | 3.0 m to 2.8 m (D to F) | A$1.6 bn | Costs 3 minutes of trip time (700 to 650 km/h). |
| Cheaper airtight skin | 6 mm steel liner to a sprayed membrane | about A$2 bn | Unproven at 100 Pa. Don't count on it yet. |

Two ideas lose money. One big bore with a centre wall (C and E) costs more than two small bores, because the circle around two pods wastes a lot of area: a 6.3 m bore digs about twice as much ground as two 3.0 m bores. It does make the relief holes nearly free, but that saving is far smaller. Pipe jacking (microtunnelling) also loses: its 1 km drives need a shaft every kilometre, which costs more than a TBM over long distances.

The blunt summary: the physics work already done (small tubes) and a boring decision (dig a ditch where nobody lives) save more than any clever tunnelling trick.

## Cost per km by method and tube size

On shallow farmland, a trench is about a third cheaper than boring at every tube size. Figures are A$ M per route-km (both tubes), out-turn. The tube size is the inside diameter of each tube.

| Tube inside diameter | Twin TBM bores | One bore + centre wall | Pipe jacking | Trench (steel pipes) | CO2, TBM (t/km) | CO2, trench (t/km) |
| --- | --- | --- | --- | --- | --- | --- |
| 2.8 m | 63 | 70 | 72 | 41 | 5,600 | 5,600 |
| 3.0 m | 66 | 75 | 75 | 43 | 6,100 | 6,100 |
| 3.6 m | 74 | 94 | 84 | 49 | 7,600 | 7,500 |
| 4.5 m | 88 | 128 | 100 | 59 | 10,000 | 9,800 |
| 5.4 m | 108 | 168 | 119 | 69 | 13,600 | 12,300 |
| 6.0 m | 123 | 200 | 134 | 77 | 16,300 | 14,000 |

Cost does not fall with the square of the diameter. Halving the tube cuts the cost by about 45%, not 75%, because crews, M&E, valves and shafts cost about the same whatever the size. The full sweep is in `results.csv` and chart `1_cost_vs_diameter.png`.

## What one km costs inside

For small tubes, the digging itself is a minor cost. Crew time, the vacuum-specific extras and fit-out dominate. A$ M per route-km (both tubes), 3.0 m tubes, farmland, out-turn:

| Item | Twin TBM bores | Trench |
| --- | --- | --- |
| Crew and plant time (TBM running costs) | 17.4 | - |
| Steel pipes (16 mm wall) | - | 17.3 |
| M&E: power, pumps, comms, drainage (GUESS) | 9.8 | 9.8 |
| Airtight 6 mm steel liner | 8.7 | - |
| Concrete segment lining | 7.9 | - |
| Relief holes, 19 per km | 7.7 | 1.5 |
| Earthworks (dig, bed, backfill) | - | 7.3 |
| Boring consumables and power | 3.8 | - |
| Concrete floor for the guideway | 2.5 | 2.5 |
| Spoil haul and disposal | 2.2 | - |
| TBM purchase, spread over 12 km | 2.1 | - |
| Vacuum gate valves every 5 km | 1.9 | 1.9 |
| Shafts every 10 km | 1.6 | 1.0 |
| Road, creek and rail crossings | - | 1.2 |
| Land easement | - | 0.5 |
| **Total** | **65.5** | **43.0** |

Three things stand out. The relief holes cost A$7.7 M per km in a bored tunnel, because each 1.35 m link between bores is assumed at A$250k; in a trench they are short pipe stubs. M&E is the second-biggest item and a pure guess, so it is the next number worth pinning down. In a trench, the steel pipe is 40% of the cost, so the price of steel matters more than the price of digging.

## Model vs real tunnels

The model lands within about 30% of most real projects, which is normal for this stage. It runs high on big rail tunnels and low on small urban ones. That means the saving from shrinking the tubes is probably a bit flattering. A$ M per km of one bore, 2025 prices:

| Real project | Real | Model |
| --- | --- | --- |
| [EU rail tunnels, TBM single-track ~9 m](https://ec.europa.eu/regional_policy/sources/studies/assess_unit_cost_rail/annex_13_case_study_tunneling.pdf) (EU unit cost study, 2016 prices) | 56 | 64 |
| [HS2 tunnelling guide](https://assets.publishing.service.gov.uk/media/5a819fe740f0b623026984f5/HS2_Guide_to_Tunnelling_Costs.pdf), 8.8 m inside (2011 prices) | 98 | 78 |
| [Brenner Base Tunnel](https://www.bbt-se.com/en/newsroom/detail/update-of-total-project-costs/), EUR 7.7 bn over ~230 km of tunnels | 69 | 88 |
| [London Power Tunnels 2](https://en.wikipedia.org/wiki/London_Power_Tunnels), 32.5 km, 3–3.5 m, urban | 63 | 44 |
| [Las Vegas Convention Center Loop](https://enr.com/articles/51596-elon-musks-boring-co-completes-first-commercial-project), 3.66 m, includes 3 stations | 39 | 31 |
| [Lee Tunnel](https://en.wikipedia.org/wiki/Lee_Tunnel), London, 7.2 m, 75–80 m deep | 245 | 92 |
| [Boring Company Prufrock](https://boringcompany.com/prufrock) target, under US$5 M per mile (not yet achieved) | 5 | - |
| CO2: [CERN CLIC tunnel LCA](https://indico.cern.ch/event/1304851/attachments/2679640/4648105/CERN%20LCA_Final%20Report_June%202023.pdf), 5.6 m, t CO2e per km | 8,050 | 7,800 |

The Lee Tunnel is an outlier: very deep, huge shafts, central London. The Boring Company target is a promise, not a result; if they ever hit it, every number here drops by 80%+. For context, Melbourne's Metro Tunnel cost about [A$11 bn for 9 km with 5 stations](https://transitcosts.com/melbourne-metro-tunnel/): stations and city works are what make metro tunnels so expensive, and this route has almost none of either. The CO2 side carries a 40% allowance for things not modelled one by one (walkways, cross-passage concrete, site works), set so the model matches the CERN study.

## Assumptions and weak spots

Every number in the script is either sourced or marked GUESS. These are the ones most likely to be wrong:

- **Route split (50 km city, 120 km hills, 543 km farmland).** A guess. A real alignment study could find far more hills. At 250 km of hills, D rises 8% to A$39 bn.
- **The trench has to stay nearly straight and level.** At 650–700 km/h a crest or dip needs a curve radius of about 65 km, so the trench can't follow every rise. The model adds 1.5 m of average extra depth; 4 m adds 6%. Rough country needs embankments or cuts the model doesn't price.
- **Contingency is 25%.** Big projects often overrun far more. Grattan Institute found about a quarter of Australian projects overrun after construction starts. At 50% contingency, D is A$42 bn.
- **M&E at A$3 M per tube-km** is a guess (HS2's rail M&E was about twice that, but includes ventilation a vacuum tube doesn't need).
- **Relief holes at A$250k each** between bored tubes is a guess. At A$1 M each, D rises 11%.
- **Airtightness.** Tunnel segments and their gaskets are built to keep water out, not hold a near-vacuum. The model adds a 6 mm welded steel skin. Whether something cheaper works is an open question worth testing on a prototype.
- **Buried steel pipe under vacuum.** A 3 m pipe with a 16 mm wall relies on well-compacted soil around it to resist buckling, as large water pipelines do. It needs a proper check.
- **Not included:** stations, guideway magnets and motors, pods, depots, city land purchase, financing, and the cost of approvals.
- **Exchange rates and inflation** are rough: A$1.75 per euro, A$2.05 per pound, A$1.54 per US dollar.

## How to rerun the model

See [models/tunnel-cost](../models/tunnel-cost/). It runs in a few seconds.

```bash
pip install -r requirements.txt                          # from the repo root; only matplotlib, for the charts
cd models/tunnel-cost
python tunnel_cost_model.py                              # tables, results.csv, results.txt, 3 charts
python tunnel_cost_model.py --region 0.6                 # price at Spanish/Italian builder level
python tunnel_cost_model.py --dump-config > mine.json    # every knob; edit, then:
python tunnel_cost_model.py --config mine.json
```

The handiest knobs are `region_factor`, `contingency`, `urban_km`, `hills_km`, `liner`, `trench_pipe`, `trench_extra_depth_m`, `hole_twin_maud` and `mande_maud_per_bore_km`.

## Sources

- [EU study on unit costs of rail, Annex 13: tunnelling](https://ec.europa.eu/regional_policy/sources/studies/assess_unit_cost_rail/annex_13_case_study_tunneling.pdf): TBM, cut-and-cover and twin-bore costs per km (2016 prices)
- [HS2 Guide to Tunnelling Costs](https://assets.publishing.service.gov.uk/media/5a819fe740f0b623026984f5/HS2_Guide_to_Tunnelling_Costs.pdf): construction rates, spoil, TBM prices, lining thickness (2011 prices)
- [UK tunnelling cost and production benchmarking (IPA)](https://assets.publishing.service.gov.uk/government/uploads/system/uploads/attachment_data/file/762006/CCS207_CCS1118018748-001_Benchmarking_tunnelling_costs_and_production_rates_in_the_UK_Web_Accessible.pdf): 150–200 m/week advance rates
- [London Power Tunnels](https://en.wikipedia.org/wiki/London_Power_Tunnels) and [Lee Tunnel](https://en.wikipedia.org/wiki/Lee_Tunnel) (Wikipedia)
- [Brenner Base Tunnel cost update](https://www.bbt-se.com/en/newsroom/detail/update-of-total-project-costs/)
- [ENR: Las Vegas Convention Center Loop](https://enr.com/articles/51596-elon-musks-boring-co-completes-first-commercial-project) and [Boring Company Prufrock](https://boringcompany.com/prufrock)
- [Transit Costs Project: Melbourne Metro Tunnel](https://transitcosts.com/melbourne-metro-tunnel/)
- [Works in Progress: Why we stopped building cut and cover](https://worksinprogress.co/issue/why-we-stopped-building-cut-and-cover/)
- [CERN linear collider tunnels LCA (Arup, 2023)](https://indico.cern.ch/event/1304851/attachments/2679640/4648105/CERN%20LCA_Final%20Report_June%202023.pdf): embodied CO2 per km
- [IStructE guide to calculating embodied carbon](https://www.istructe.org/IStructE/media/Public/TSE-Archive/2020/A-brief-guide-to-calculating-embodied-carbon.pdf): ICE V3 factors for concrete and steel
- [Grattan Institute: Megabang for megabucks](https://grattan.edu.au/report/megabang-for-megabucks/): Australian cost overruns
- [Oil & Gas Journal: pipeline construction costs](https://ogj.com/pipelines-transportation/pipelines/article/55322093/pipeline-construction-costs-reach-record-121-million-mile): US average US$12.1 M per mile (2024–25)
