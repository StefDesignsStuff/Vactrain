# Vactrain project: background and design log (as of 2026-12-04)

> This is the starting design log. Later work updated some of it: the route is now Sydney–Melbourne ([route.md](route.md)), levitation is Inductrack ([levitation.md](levitation.md)), and the tube shrank to 3.0 m thanks to the air bypass model ([../models/air-bypass](../models/air-bypass/)). Where they disagree, the newer files win.

## What this is
Designing an underground, low-pressure tube with magnetically driven passenger pods (a "vactrain"), as a better way to travel between cities and countries. This started out of a chat about how green EVs and transport really are, then why Starship point-to-point travel is a bad idea for passengers. It's a hobby engineering design exercise. First-pass numbers are back-of-napkin, so treat them as estimates.

## Baseline assumptions
- Reference route: **500 km** (roughly London–Edinburgh). The real route isn't chosen yet.
- Pod: ~**20 t**, ~**40 passengers**, ~**2.3 m** diameter, ~**4 m²** frontal area.
- Tube pressure: ~**100 Pa** (≈1/1000 atm). Air density ≈ 0.0012 kg/m³.
- Comfort limits: ~**0.1 g** acceleration (≈1 m/s²), lateral ~1–2 m/s² with banking.

## Decisions so far
1. **Underground tube.** The ground temperature stays stable, which mostly removes thermal expansion: 500 km of steel × 20 °C swing ≈ 120 m of length change if exposed. It also avoids weather and vandalism.
2. **Partial vacuum, not a hard vacuum.** 100 Pa is easy for industrial pumps. Drag drops ~1000× compared with normal air.
3. **Propulsion.** Linear motors only at the ends. The pod coasts through the middle. Regenerative braking recovers energy.
4. **Energy handoff at stations.** Time it so a pod braking into a station directly powers a pod launching out (no storage loss, ~82–85% recovery).
5. **Pod shape.** Teardrop with a rounded nose and a long tapering tail (the tail matters most), length about 3–4× diameter.
6. **Cruise speed revised to ~600–700 km/h** (originally 1,000 km/h) because of the Kantrowitz limit (see below). The 500 km trip is ~53 min at 600 km/h vs ~35 min at 1,000 km/h.
7. **Air bypass strategy (current plan):**
   - Two tubes (one per direction) connected by **relief holes**, spaced closer than the pod length so there's always one hole ahead of the nose and one behind the tail. Air ahead of the pod escapes into the other tube and re-enters behind it. This is like the Channel Tunnel's piston relief ducts (every 250 m), but much denser.
   - **Dedicated bypass loops (the author's idea)** (pipes leaving the tube ahead of the pod and re-entering behind it, same tube) placed where pods pass each other or bunch up, e.g. near stations. They avoid the interference problem of the cross-tube holes.
   - A **small nose compressor** handles whatever air is left. Its exhaust can give a bit of thrust and/or feed air-cushion levitation.
   - The cross-holes double as **emergency escape routes** into the other tube.

## Key numbers (at 1,000 km/h unless noted)
| Item | Value |
|---|---|
| Accel to 1,000 km/h at 0.1 g | 278 s, 39 km of motor section per end |
| Trip time, 500 km | ~35 min (1,000 km/h) / ~53 min (600 km/h) |
| Min curve radius | ~40–77 km at 1,000 km/h |
| Air drag in tube (100 Pa) | ~90 N, ~25 kW |
| Same pod in open air | ~25 MW (perfect teardrop Cd 0.04 still ~7,400 N / ~2 MW) |
| Pod kinetic energy | ~215 kWh (773 MJ) |
| Regen round-trip recovery | ~75–80% (with storage), ~82–85% (direct handoff) |
| Inductrack magnetic drag | ~400–1,000 N (L/D 200–500), ~45–115 kWh per trip, pod loses 30–75 m/s while coasting |
| Air hitting pod face | ~1.4 kg/s |
| Nose compressor (pressure ratio ~3) | ~100–200 kW, ~60–120 kWh per trip |
| Hole area needed near nose (relief holes) | ~3 m² open at all times (rough) |

## Kantrowitz limit (the main constraint on tube size)
The maximum share of the tube the pod can block before air chokes and piles up in front of it (isentropic choked-flow calc, γ = 1.4):

| Speed | Max blockage | Tube diameter for 2.3 m pod |
|---|---|---|
| 370 km/h | ~50% | ~3.3 m |
| 600 km/h | ~26% | ~4.5 m |
| 800 km/h | ~12% | ~6.6 m |
| 1,000 km/h | ~3% | ~13 m |

Passive channels only help by adding total open area. **Where** the channel is doesn't matter. Tunnel cost scales with diameter, so smaller is far cheaper.

## Energy budget per 500 km trip (rough, full pods)
| Loss | Energy |
|---|---|
| Regen braking losses | ~35–55 kWh |
| Air drag | ~10 kWh |
| Magnetic drag (Inductrack) | ~45–115 kWh |
| Hotel loads (lights, AC, life support) | ~15–30 kWh |
| Compressor (if used at full size) | ~60–120 kWh |
| **Per passenger** | **~3–5 kWh without compressor, ~5–7 kWh with** |

Not yet counted: vacuum pumping (leak maintenance), tunnel cooling, station loads. Expect real-world values 1.5–2× worse than these.

## Comparisons (Wh per passenger-km, rough)
| System | Wh/pkm |
|---|---|
| Short-haul plane | ~340 |
| EV car (1–2 people) | ~80–200 |
| Metro | ~30–100 |
| High-speed rail | ~30–50 |
| Transrapid maglev | ~30–60 (also ~1.7 kW/t just to hover) |
| This vactrain (napkin) | ~6–14 |

Key insight: trains are already efficient, so **construction cost and embodied CO2 (concrete and steel for 500 km of tunnel) is the real obstacle**, not energy. Shrinking tube diameter is the biggest lever.

## Rejected ideas and why
- **Hard vacuum:** too hard to maintain. 100 Pa is good enough.
- **Beating drag with shape alone (no tube):** the best possible Cd (0.04 vs ~0.26 for a train) is only ~6.5× better. The tube cuts density 1000×.
- **Holes to the outside:** floods the vacuum.
- **Passive channels through the pod alone:** they just count as bypass area. That isn't enough at high speed and eats cabin space.
- **Full-length overlapping bypass loops:** effectively building a second bent tube with lots of bend losses. Kept only for passing zones and stations.
- **Starship point-to-point (for context):** offshore pads plus boat transfers, g-forces, safety, huge propellant use per seat, ~$657k/seat quotes. Only realistic for military cargo.
- **Hyperloop One:** shut down in 2023 without a passenger line.

## Open problems / next steps
1. **Levitation choice (biggest energy loss right now):**
   - Inductrack (passive magnets on the pod, coils in track): no powered track, but magnetic drag.
   - Air cushion fed by the nose compressor (Hyperloop Alpha style): removes magnetic drag but needs a very smooth, precise tube surface.
   - Active electromagnets (Transrapid style): ~1.7 kW/t continuous.
2. **Size the relief holes and the compressor together.** How much the holes handle decides how small the compressor can be.
3. **Pick a real route.**
4. **Safety:** sealed gate valves every few km to contain a breach, escape via cross-holes, pressurised pod with its own oxygen, emergency braking limits.
5. **Capacity:** 40-pax pods every 2 min ≈ 1,200 pax/h vs 10,000+ for high-speed rail. Consider coupling pods into trains.
6. **Pod-passing timing** between the two tubes (air dumping interference).
7. **Booster motor sections** along the route if levitation drag stays high.
8. Possibly model the pod and tube cross-section in CAD (SolidCraft).

## Formulas used
- Drag: F = ½ ρ v² Cd A
- Accel distance: d = v² / 2a, time t = v / a
- Curve radius: r = v² / a_lateral
- Kinetic energy: E = ½ m v²
- Thermal expansion: ΔL = α L ΔT (steel α ≈ 12×10⁻⁶ /K)
- Kantrowitz / isentropic area ratio: A/A* = (1/M)·[(2/(γ+1))(1 + (γ−1)/2·M²)]^((γ+1)/(2(γ−1)))
- Choked mass flow (air): ṁ ≈ 0.0404 · A · p₀ / √T
- Compressor work: w = cₚ T (PR^0.286 − 1) / η
