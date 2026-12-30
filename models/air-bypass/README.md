# Air bypass model: relief holes + nose compressor

*Napkin-grade 1-D model, 2026-12-04. Script: `bypass_model.py`. All numbers are estimates. Expect real values to be worse.*

## Recommended combo (700 km/h)

| Item | Value |
|---|---|
| Cruise speed | **700 km/h** (500 km trip ≈ 46 min) |
| Tube inner diameter | **3.0 m** (a bare tube would need ~5.4 m) |
| Relief holes | **one ~1.35 m hole every ~55 m** (≈19 per km, ≈9,300 on the route, ≈27 m² of hole per km) |
| Nose compressor | **~0.35 kg/s, ~55 kW** at pressure ratio 3 (≈35 kWh per trip). The inlet size limits it, not the power |
| Bypass loops near stations | **Not needed for air.** A 3.0 m tube needs no help below ~300 km/h, and pods reach that speed ~3.5 km out of the station |
| Passing another pod | Relief dips for ~1.4 s. That gives a ~14 Pa blip and ~60 N of extra drag, about 0.003 m/s² on a 20 t pod. Nobody notices |
| Drag (cruise) | ~200 N ≈ 40 kW (≈25 kWh per trip) |

If you'd rather save money, 650 km/h fits in a 2.8 m tube (the clearance floor) for about 13% less tunnel cost and 3 extra minutes.

![tube size](3_tube_size_vs_speed.png)

## What the model found

1. **Holes plus compressor shrink the tube a lot.** At 700 km/h the tube goes from 5.4 m to 3.0 m, roughly 70% less excavated volume. Since tunnel cost is ~95% of the bill in every case, this is the result that matters.
2. **The compressor is capped by its intake, not its power.** A nose inlet that's ~35% of the pod face can only swallow ~0.35 kg/s. At 3 m and 700 km/h the pod sweeps ~1.7 kg/s, so the compressor alone can't do the job (chart 2: dashed means impossible). The holes carry the rest. Pure Hyperloop-style compressor-only only works in a bigger tube.
3. **Holes don't need to be closer than a pod length.** The excess air leaves through every hole in a "pressure zone" ahead of the nose. In this model that zone is ~300 m long, so holes every ~50–60 m work. Spacing them every 8 m (the "always one hole ahead of the nose" rule) needs ~62,000 holes instead of ~9,000 for the same total area. That's ~1.6 bn EUR of extra holes for no gain.
4. **Total hole area per km stays almost the same whatever the spacing** (~20–30 m²/km, chart 1). Spacing only decides whether you get many small holes or a few big ones. Big and few is cheaper.
5. **Passing interference is real but small** (chart 4). When the two noses meet, each pod's pressure zone sits on the other side of the same holes, and relief drops to zero for a moment. Right after, each pod's low-pressure wake helps the other (the bump above 100%). The pile-up lasts about a second. Fully cancelling it would take ~70 kW of extra compressor, which isn't worth it.
6. **Bypass loops are an expensive way to do a hole's job.** A loop that takes all the excess at 700 km/h needs a ~2.3 m pipe. That's basically a second tube. Near stations the pods are too slow to need relief anyway. Keep loops only where pods pass *at speed in the same tube* (express overtaking), if that ever happens.

![holes](1_hole_area_vs_tube.png)
![compressor](2_compressor_alone_vs_tube.png)
![passing](4_passing_interference.png)

## How the model works (short version)

- **Kantrowitz:** the gap around the pod (annulus) can pass at most a choked flow. Whatever the pod sweeps beyond that is "excess" air (this reproduces the context's table: 4.5 m at 600 km/h, 6.6 m at 800 km/h).
- **Compressor** swallows up to its inlet capacity. Power = ṁ·cₚ·T·(PR^0.286 − 1)/η.
- **Holes:** in the pod's frame the air arriving slows down as the holes bleed it into the other tube, so pressure rises toward the nose. The model integrates that from the nose outward. Zone length is inversely proportional to the hole area per metre.
- **Passing:** the second pod's pressure field (zone ahead, low-pressure annulus, wake) is placed in the other tube, and the model recomputes hole flow as the two pods close at 2v. Air that can't escape piles up and slowly leaks out again.
- **Cost index:** tunnel ∝ D², holes = fixed + per m², and 30 years of compressor and drag energy. The cost numbers are **made up** (40 M EUR/km per 6 m bore, etc.). Change them.

## Big assumptions (where this could be wrong)

- **Zone length (300 m) is the biggest guess.** A 1-D inviscid model doesn't say how long the zone "wants" to be. A shorter zone means more hole area (100 m → 80 m²/km). A longer zone means fewer holes but longer, bigger passing blips (1,000 m → 8 m²/km, but the blip limit fails). CFD or a proper unsteady model is needed here.
- **Drag** = nose pressure minus choked-annulus pressure times pod area. It ignores shocks in the annulus, so at high blockage (60%+) real drag is likely higher.
- **2.8 m tube floor** = pod + 25 cm per side. Evacuation walkways, track hardware and curve sway will probably set the real tube size, not the air. Honestly, that's now the next problem.
- Other-tube pressure is treated as 100 Pa. The dumped air raises it by only ~4 Pa, so that's fine.
- The 15 Pa blip limit is the constraint that sets the tube size in the sweep. It's conservative: 60 N on a 20 t pod is nothing.

## Rerun with your own numbers

```bash
pip install -r ../../requirements.txt   # or just: pip install matplotlib
python bypass_model.py                                  # full sweep, charts, results.csv
python bypass_model.py --speed 650 --tube-d 3.2 --comp-kw 50    # check one design
python bypass_model.py --dump-config > mine.json        # all knobs; edit, then:
python bypass_model.py --config mine.json
```

The handiest knobs are `pod_d`, `pod_len`, `zone_max`, `wall_clearance`, `inlet_area_frac`, `comp_pr`, `comp_kw_max`, `spike_max_pa`, `speeds_kmh` and the cost numbers. The full sweep takes about 30 s.
