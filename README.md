# Vactrain: an open hobby design study

**A low-pressure tube train for intercity travel, worked out in the open with every number either sourced or labelled as a guess.**

> **Read this first.** This is a hobby concept study by [@StefDesignsStuff](https://github.com/StefDesignsStuff), not an engineering design. Nothing here has been checked by a qualified engineer or a safety authority. It is not engineering advice and must not be used to build anything. Expect real-world numbers to be worse, often 1.5 to 2 times worse.
>
> **AI help, said upfront:** the calculations, Python models and write-ups were produced with a lot of help from Claude, an AI assistant made by Anthropic. The ideas, design decisions and direction are mine; Claude did much of the maths and code. That is exactly why everything is published with its sources, assumptions and runnable code: so anyone can check it instead of taking it on trust. If you find a mistake, please [open an issue](../../issues).

## The idea in one minute

Put pods in an underground tube that has had most of its air pumped out (about 1/1000 of normal air pressure). With almost no air to push through, a pod can cruise at around **650–700 km/h** using very little energy. Linear motors at each end launch and brake the pod, recovering most of the energy; the pod coasts in between, with a few short booster sections to top up its speed.

The physics is the easy part. A train like this is already very energy-efficient. **The real problem is the cost of digging the tunnel**, so most of this study is about making the tube smaller and cheaper.

## The design so far

| Part | Choice | Why |
| --- | --- | --- |
| Route | **Sydney–Melbourne, 713 km** | Australia's busiest air route (8.8M flyers in 2025) and no fast rail. 71 minutes instead of ~3.5 h door to door by plane. [docs/route.md](docs/route.md) |
| Tube | **Two 3.0 m tubes** (one per direction) at ~100 Pa | Cut from 4.5 m by letting air escape through holes between the tubes. [models/air-bypass](models/air-bypass/) |
| Air bypass | **One ~1.35 m hole between the tubes every ~55 m**, plus a small ~55 kW nose compressor | Without them, air piles up in front of the pod (the Kantrowitz limit) and the tube must be much bigger. The holes double as emergency escape routes. |
| Levitation | **Inductrack** (passive magnets) + 3–5 short booster motor sections | Keeps floating if power fails and tolerates a centimetre-scale gap as the ground settles. [docs/levitation.md](docs/levitation.md) |
| Building method | **Bore under cities and hills, bury steel pipes in a trench across farmland** | Trenching 543 km of farmland saves about A$12 bn compared with boring it. [docs/tunnel-cost.md](docs/tunnel-cost.md) |
| Pod | ~20 t, 40 passengers, 2.3 m diameter, teardrop shape | [docs/background.md](docs/background.md) |

## Key numbers

| | Value |
| --- | --- |
| Cruise speed | 700 km/h (650 km/h with 2.8 m tubes) |
| Sydney–Melbourne trip | ~71 min |
| Energy per passenger-km | ~6–14 Wh (high-speed rail ~30–50, short-haul plane ~340) |
| Tunnel cost, recommended design | **~A$35–37 bn** (2025 dollars, incl. 25% contingency), vs A$65 bn for the original twin 4.5 m bored tunnels |
| Same design at Spanish/Italian building prices | ~A$21 bn |
| Embodied CO2 of the tunnel | ~6 Mt, paid back in ~7 years *if* all current flyers switch (~14 years if half do) |
| Capacity | ~1,200 passengers/hour each way (40-seat pods every 2 min) |

Tunnel cost covers the tube only. Stations, pods, motors, magnets and land are not included yet.

## What's in here

```
docs/
  background.md      the starting design log: assumptions, decisions, rejected ideas, formulas
  route.md           five candidate routes compared, and why Sydney–Melbourne
  levitation.md      Inductrack vs air cushion vs active electromagnets
  tunnel-cost.md     tunnel cost and CO2 write-up, with sources and weak spots
models/
  air-bypass/        Python model: relief holes + nose compressor vs tube size, pods passing
  tunnel-cost/       Python model: cost and embodied CO2 per km and for the whole route
```

## Rerun the models yourself

You need Python 3.9 or newer. The models use only the standard library; matplotlib is only for the charts.

```bash
git clone https://github.com/StefDesignsStuff/vactrain.git
cd vactrain
pip install -r requirements.txt

cd models/air-bypass
python bypass_model.py                               # full sweep (~30 s): charts + results.csv
python bypass_model.py --speed 650 --tube-d 3.2 --comp-kw 50   # check one design

cd ../tunnel-cost
python tunnel_cost_model.py                          # tables, charts, results.csv, results.txt (a few seconds)
python tunnel_cost_model.py --region 0.6             # price at cheap-builder level
```

Both scripts accept `--dump-config > mine.json` to print every assumption, and `--config mine.json` to rerun with your own numbers. Running them with the defaults reproduces the committed results exactly.

## Biggest open questions

These are where the study is most likely wrong, and where help is most welcome:

1. **Pressure zone length in the air model** (assumed 300 m). It sets how much hole area is needed. Needs CFD or a proper unsteady flow model.
2. **Route split** for the tunnel (50 km city, 120 km hills, 543 km farmland) is a guess, not a surveyed alignment.
3. **Airtightness.** Tunnel linings are built to keep water out, not hold a near-vacuum. The cost model adds a welded steel skin; whether something cheaper works needs a physical test.
4. **Buried steel pipe under vacuum**: buckling resistance depends on soil compaction and needs a real structural check.
5. **Mechanical and electrical fit-out cost** is the second-biggest cost item and still a guess.
6. **Safety**: breach containment (gate valves every ~5 km), evacuation through the cross-holes, pressurised pods, emergency braking. Barely started.
7. **Energy numbers** were worked out for a 500 km reference route and need rerunning for 713 km.

## Contributing

Corrections are the most valuable contribution. If a number looks wrong, open an issue with what you think it should be and a source. Pull requests to the models are welcome; please keep every new number either sourced or marked `GUESS` in a comment.

## Licence

- **Code** (`*.py`): [MIT](LICENSE)
- **Documents, charts and data** (`*.md`, `*.png`, `*.csv`, `*.txt`): [Creative Commons Attribution 4.0](LICENSE-docs.txt). Reuse freely, just credit "StefDesignsStuff/vactrain".
