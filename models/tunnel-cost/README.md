# Vactrain tunnel cost + CO2 model

Napkin-grade model with sourced unit rates (2026-12-04). Money in A$ millions, 2025 prices.
Numbers marked GUESS in the script have no direct source: change them.

Headline (Sydney–Melbourne, 713 km): twin 3.0 m tubes, bored under cities and hills and
trenched across farmland ≈ A$37 bn and ≈ 6 Mt CO2e, vs A$65 bn / 10 Mt for twin 4.5 m bores.

    pip install -r ../../requirements.txt   # or just: pip install matplotlib
    python tunnel_cost_model.py               # tables + results.csv + results.txt + charts
    python tunnel_cost_model.py --region 0.6  # cheap-builder price level
    python tunnel_cost_model.py --dump-config > mine.json ; python tunnel_cost_model.py --config mine.json

Full write-up, sources and weak spots: [docs/tunnel-cost.md](../../docs/tunnel-cost.md).

Concept study, not engineering advice, not for construction.
