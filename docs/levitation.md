# Levitation: Inductrack vs air cushion vs active EMS

*Design note, 2026-12-04. Napkin-grade estimates; expect real values to be 1.5 to 2 times worse.*

**Pick: Inductrack, with 3 to 5 short booster motor sections along the route.** Active EMS uses the least energy (about 2 to 4 Wh/pkm), but Inductrack (about 3 to 8 Wh/pkm) is passive, fails safe and tolerates a centimetre-scale gap. That matters more for 1,000 km of underground track that will settle over time. The air cushion is out: at 100 Pa the compressor has to push the air up 300 to 400 times in pressure, so it costs 240 to 1,200+ kWh per trip and needs a floor that is flat to a fraction of a millimetre.

The surprise: at 650 km/h a pod **cannot coast 467 km on any of these**. Inductrack at 700 N of drag would stop after about 440 km. So booster sections are part of the plan, not an option. Energy is a rounding error next to tunnel cost for all three options except the air cushion, so the pick comes down to precision, cost and safety.

## Baseline and trip profile

The trip takes 49 minutes, and the pod is levitated for all of it. Inputs come from [background.md](background.md). (This note used the original 500 km reference route; the Sydney–Melbourne pick is 713 km, so coasting losses grow.)

| Input | Value |
| --- | --- |
| Pod mass / weight | 20 t / W = m·g = 196 kN |
| Passengers, route | 40 pax, 500 km → 20,000 pax-km per full trip |
| Cruise | 650 km/h = 180.6 m/s |
| Acceleration | 1 m/s² → 181 s and 16.3 km per end |
| Cruise leg | 467 km, 2,588 s |
| Total trip | ≈ 2,950 s ≈ 49 min |
| Pod kinetic energy at cruise | ½mv² ≈ 326 MJ ≈ 91 kWh |
| Air drag at 650 km/h | 90 N × (180.6/277.8)² ≈ 38 N |
| Air arriving at the nose | ρ·v·A = 0.0012 × 180.6 × 4 ≈ 0.87 kg/s |
| Motor / battery efficiency | 90% |

Coasting check, used for all three options:

```
v_end² = v_0² − 2·F_drag·d / m
```

Energy per trip from a drag force: E = F × 500 km ÷ 0.9. Wh per pax-km = E ÷ 20,000.

## Option 1: Inductrack (passive Halbach magnets, passive coil track)

**About 62 to 154 kWh per trip, or 3 to 8 Wh/pkm.** It's free to hover, but you pay in drag. Permanent Halbach arrays on the pod sweep over a ladder of shorted conductors in the track. The induced currents push the pod up, and their resistance also drags it backwards.

```
L/D ≈ ω·L_coil / R_coil = (2π·v / λ) · (L_coil / R_coil),    F_drag = W / (L/D)
```

- **Energy:** At L/D 200 to 500, drag = 196 kN ÷ (200 to 500) ≈ 400 to 1,000 N. Energy = (400 to 1,000 N) × 500 km ÷ 0.9 ≈ 62 to 154 kWh, or 3.1 to 7.7 Wh/pkm.
- **Coasting:** With 400 N + 38 N of air drag, the pod arrives at 110 m/s (about 400 km/h). At 700 N it stops after about 440 km, and at 1,000 N after about 310 km. **So you need booster linear motors along the route**, for example 3 to 5 short sections, each topping the pod up by about 10 to 20 m/s.
- **Precision and cost:** The gap is about 2 to 5 cm and lift changes slowly with the gap, so track tolerance in the few-mm range is fine. The track is just conductor, roughly 20 to 40 kg/m of aluminium or Litz copper per tube (a guess). Across 1,000 km of tube that's about $0.1 to 0.4 bn, which is small compared with tens of billions for the tunnel. Each pod carries a few hundred kg of NdFeB magnets.
- **Failure modes:** Lift is passive and stable, and it physically can't switch off while the pod moves. Below about 10 to 30 km/h lift fades and drag peaks, so the pod needs landing wheels in stations and launch zones. It also needs a separate lateral guidance array. Hot magnets lose strength, so keep them below about 80 °C. Strong stray fields in the cabin need shielding.
- **Compressor interaction:** None. The compressor is sized only for the Kantrowitz air problem, so it can shrink, or disappear if the relief holes cope.

## Option 2: Air cushion fed by the nose compressor

**About 240 to 1,200 kWh per trip (12 to 60 Wh/pkm) at a 0.5 mm gap, and over 1,900 kWh at 1 mm.** The problem is that the tube is almost empty. To hold up 196 kN on the pads that fit under a 2.3 m pod (about 8 m²), the cushion pressure has to be about 25 kPa:

```
p_cushion = W / A_pad = 196,000 / 8 ≈ 25 kPa
```

With a 30 to 40 kPa feed, that is a pressure ratio of 300 to 400 over the 100 Pa tube air. The Kantrowitz compressor runs at a ratio of about 3, so this is a much bigger machine.

Leakage through a thin gap of height h (compressible viscous flow, edge length P ≈ 34 m for two 8 × 0.5 m skis, flow path L ≈ 0.25 m):

```
ṁ = h³ · (p_feed² − p_tube²) / (24 · μ · R · T · L) · P
```

Compressor power, intercooled (best case) to adiabatic (worst case), at η = 0.7:

```
w_iso = R·T·ln(PR) / η ≈ 0.69–0.72 MJ/kg        w_ad = c_p·T·(PR^0.286 − 1) / η ≈ 1.7–1.9 MJ/kg
```

| Gap h | Air flow | Compressor power | Energy per trip |
| --- | --- | --- | --- |
| 0.5 mm | 0.4–0.75 kg/s | 0.3–1.4 MW | 240–1,170 kWh |
| 1.0 mm | 3.4–6.0 kg/s | 2.3–11 MW | 1,900–9,400 kWh |

- **Coasting:** Drag is close to zero, which is the one thing it does well. But the compressor's 0.3+ MW has to come from batteries: about 240 to 1,200 kWh, or roughly 1.5 to 6 t of battery on a 20 t pod.
- **Air supply:** 0.4 to 0.75 kg/s is half or more of the 0.87 kg/s reaching the nose. A 1 mm gap needs more air than the tube can give.
- **Precision and cost:** Flow scales with h³, so the gap has to stay below about 0.5 mm. That means a running surface flat to roughly 0.1 mm over 1,000 km of tunnel, kept that way as the ground settles. That makes it the most expensive track of the three, and it stays expensive to maintain.
- **Failure modes:** Compressor failure at 650 km/h means steel skis touching down at 180 m/s. One dropped bolt or a bit of grit taller than 0.5 mm causes a strike. The compressor also dumps hundreds of kW of heat in a vacuum. Its one upside is that it works at 0 km/h, so no wheels are needed.
- **Compressor interaction:** Total. Levitation would set the compressor's size, not the Kantrowitz problem. It also gives you a reason to *raise* tube pressure, which fights the whole design.

## Option 3: Active electromagnets (EMS, Transrapid style)

**About 39 to 77 kWh per trip, or 2 to 4 Wh/pkm, the lowest of the three.** Electromagnets on the pod wrap under a steel rail and pull up towards it. A controller adjusts the current thousands of times a second to hold a gap of about 10 mm.

```
E_hover = p_hover · m · t_trip / η_batt = (1.7–2.5 kW/t)(20 t)(0.82 h) / 0.9 ≈ 31–46 kWh
```

- **Energy:** Hover and guidance power of 34 to 50 kW comes from an on-board battery of about 50 kWh (about 250 kg), recharged at stations. Eddy and hysteresis drag in a laminated rail is a guess at 50 to 200 N, which adds 8 to 31 kWh. Total ≈ 39 to 77 kWh, or 1.9 to 3.9 Wh/pkm.
- **Coasting:** Only the rail drag slows the pod, because hover power comes from the battery. It arrives at about 147 to 169 m/s (530 to 610 km/h), so you need one or two boosters, or none if you accept the slowdown.
- **Precision and cost:** A 10 mm gap means the rail needs roughly mm-class alignment over 1,000 km of tube, re-checked as the ground settles. That's tighter than Inductrack and looser than the air cushion. The rail is laminated steel (a guess of 100 to 200 kg/m per tube, about $0.2 to 0.8 bn in total). It doesn't need a motor stator along the whole route, unlike the real Transrapid.
- **Failure modes:** EMS is unstable without its controller. Losing power or control drops the pod onto skids, so it needs redundant controllers, a backup battery and skids rated for an emergency stop at speed. Shanghai's Transrapid has run this way since 2004. The coils also put 34 to 50 kW of heat (about 100 MJ per trip) into a vacuum with no air to cool them, so you need a cold store such as ~1 t of water or phase-change material, dumped at stations.
- **Compressor interaction:** None, as with Inductrack. You could reject a little coil heat into the compressor's exhaust air if you keep a compressor.

## Side by side

All three, compared with high-speed rail at 30 to 50 Wh/pkm.

| | Inductrack | Air cushion | Active EMS |
| --- | --- | --- | --- |
| Energy per trip | 62–154 kWh | 240–1,200+ kWh | 39–77 kWh |
| Wh per pax-km | 3–8 | 12–60+ | 2–4 |
| Arrival speed with no boosters | 110 m/s, or stops | ~180 m/s (but battery-limited) | 147–169 m/s |
| Levitation gap | 20–50 mm | <0.5 mm | ~10 mm |
| Track tolerance | few mm | ~0.1 mm | ~1 mm |
| Track hardware (1,000 km of tube) | conductor ladder, ~$0.1–0.4 bn | precision running surface, highest | laminated steel rail, ~$0.2–0.8 bn |
| On-board kit | magnets, wheels | 0.3–1.4 MW compressor, 1.5–6 t battery | coils, ~50 kWh battery, controller, heat store |
| If power is lost | still levitates (passive) | crashes onto skis at speed | drops onto skids, needs backup |
| Works at standstill | no (wheels below ~20 km/h) | yes | yes |
| Compressor role | Kantrowitz only | sets compressor size | Kantrowitz only |
| Proven in service | prototypes only | small test sleds | Shanghai, since 2004 |

## Recommendation

**Go with Inductrack, plus booster sections.** EMS saves about 25 to 80 kWh per trip, which is 1 to 4 Wh/pkm. That's real, but tiny next to the tunnel's cost and embodied CO2, and both options already beat high-speed rail by about 10×. What Inductrack buys you matters more underground: a centimetre-scale gap that forgives ground settlement, no levitation controller that can fail, no hover heat to dump in a vacuum, and a pod that keeps floating if everything on board dies.

- **Keep EMS as plan B** if the Inductrack drag at 650 km/h comes out above about 1,000 N, or if the boosters cost more than the alignment work EMS needs.
- **Drop the air cushion** from the compressor plan. The compressor now only has to deal with the Kantrowitz air, so size it together with the relief holes. It may shrink to zero.

Next steps:

- [ ] Size the booster sections: how many, how long, and where (they could double as passing zones)
- [ ] Trade conductor mass against L/D: a heavier ladder means less drag and fewer boosters
- [ ] Decide the landing wheel and low-speed zone length at each station
- [x] Re-size the compressor and relief holes without the levitation load (done: [models/air-bypass](../models/air-bypass/))

Caveats: the rail and ladder masses, the EMS rail drag (50 to 200 N) and the hardware costs are estimates, not sourced figures. The Inductrack L/D range and the 1.7 kW/t EMS hover figure come from [background.md](background.md). The air cushion numbers assume two 8 × 0.5 m skis and a 0.25 m leakage path.
