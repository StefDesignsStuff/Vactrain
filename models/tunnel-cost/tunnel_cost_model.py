#!/usr/bin/env python3
"""
Vactrain tunnel cost + embodied CO2 model
=========================================

Answers three questions for the vactrain:
  1. What does one km of tube cost, and how does that change with tube
     diameter and building method?
  2. What does the whole Sydney-Melbourne route (713 km) cost and emit?
  3. Which knob saves the most money?

Every number lives in PARAMS below, with a comment saying where it came from
(see SOURCES at the bottom and docs/tunnel-cost.md in the repo). Numbers
marked GUESS are my estimates with no direct source. Change them.

Money is in millions of Australian dollars, 2025 prices (M AUD). CO2 is
"cradle to site" embodied CO2e (materials A1-A3 + transport + construction
energy), in tonnes.

HOW TO RUN
----------
  pip install matplotlib                 # only for the charts
  python tunnel_cost_model.py            # everything: tables, charts, results.csv
  python tunnel_cost_model.py --region 0.6        # price at cheap-builder (Spain/Italy) level
  python tunnel_cost_model.py --dump-config > mine.json   # all knobs; edit, then
  python tunnel_cost_model.py --config mine.json

It is a napkin model with sourced unit rates. It is for "which choice matters
and roughly how much", not for a tender.
"""

import argparse
import csv
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))

# --------------------------------------------------------------------------
# PARAMETERS
# --------------------------------------------------------------------------
PARAMS = {
    # ---- general pricing ----
    "region_factor": 1.0,     # 1.0 = priced like UK/HS2 benchmarks (calibration, see benchmarks()).
                              # ~0.6 = Spanish/Italian cheap-builder level (EU unit cost study).
                              # Australia today is probably >= 1.0 (Grattan: "above global average").
    "indirects": 0.30,        # GUESS: design, project management, insurance, contractor margin (+30%)
    "contingency": 0.25,      # GUESS: early-stage risk allowance (+25%). Real megaprojects overrun more.

    # ---- bored tunnel (TBM) ----
    "overcut_m": 0.05,               # m each side between segments and ground (grouted)
    "lining_t_min": 0.20,            # m, thinnest practical segment lining
    "lining_t_frac": 0.045,          # lining thickness ~4.5% of internal dia (HS2: 0.40 m on 8.8 m)
    "segment_maud_per_m3": 0.0011,   # M AUD per m3 of precast segment, made + installed. GUESS, calibrated
    "segment_rebar_kg_m3": 100,      # kg steel per m3 segment (rebar; fibre segments ~40)
    "invert_m3_per_m_per_d2": 0.12,  # in-situ concrete floor/guideway base per m = 0.12 x D_int^2 (GUESS)
    "invert_maud_per_m3": 0.0007,    # GUESS, in-situ concrete placed in a tube
    "grout_maud_per_m3": 0.0004,     # M AUD per m3 annulus grout. GUESS
    "boring_maud_per_m3": 0.00012,    # M AUD per m3 dug: cutters, power, conveyor, consumables. GUESS, calibrated
    "spread_base_maud_wk": 0.90,     # M AUD per week to run one TBM: crew, plant, supervision. GUESS, calibrated
    "spread_per_m2_maud_wk": 0.012,  # ...plus this x (bore diameter)^2 (bigger machine, bigger logistics)
    "advance_m_wk_at_3m": 200,       # m/week for a ~3 m bore (UK benchmarking: 150-200 m/week typical)
    "advance_drop_per_m": 8,         # m/week slower per extra metre of diameter
    "tbm_price_base_maud": 2.5,      # TBM purchase = base + k * D^2. 3.5 m ~ A$10M, 9.9 m ~ A$60M
    "tbm_price_per_m2_maud": 0.6,    #   (HS2: 16-18 M GBP-2011 for ~9.9 m machines)
    "tbm_drive_km": 12,              # km one machine digs before retirement/refurb (rural long drives)
    "tbm_resale_frac": 0.2,          # value recovered at the end
    "spoil_maud_per_m3": 0.00007,    # haul + disposal per bank m3 (HS2: 3,000-4,500 GBP per twin m of 9.9 m bore)

    # ---- pipe jacking / microtunnelling (small bores pushed from shafts) ----
    "jack_drive_km": 1.0,            # max drive between shafts for ~3 m jacking pipe
    "jack_pipe_t_frac": 0.09,        # jacking pipes are thick (take the thrust): ~9% of dia
    "jack_pipe_maud_per_m3": 0.0009, # factory concrete pipe, cheaper per m3 than segments. GUESS
    "jack_spread_maud_wk": 0.45,     # smaller crew than a TBM. GUESS
    "jack_advance_m_wk": 120,        # GUESS

    # ---- shafts (shared by both bores) ----
    "shaft_base_maud": 4.0,          # GUESS: rural access/vent/pump shaft, fixed part
    "shaft_per_m_depth_maud": 0.4,   # GUESS: + per metre of depth
    "urban_shaft_factor": 2.5,       # urban shafts (land, utilities, headhouse). HS2: 10-30 M GBP-2011 each

    # ---- vacuum-specific items ----
    "liner": "steel6",               # how the tube is made airtight:
                                     #   "membrane": sprayed/sheet sealant on segments (cheapest, UNPROVEN at 100 Pa)
                                     #   "steel6": 6 mm welded steel skin bonded to the concrete (default)
                                     #   "steel16": 16 mm self-supporting steel pipe (no concrete needed to hold vacuum)
    "membrane_maud_per_m2": 0.00015, # GUESS
    "steel_liner_maud_per_t": 0.006, # GUESS: thin plate rolled, welded and tested in a tunnel
    "steel_pipe_maud_per_t": 0.0045, # GUESS: big pipe in a trench (pipeline-style lay)
    "relief_holes_per_km": 19,       # from bypass model (1.35 m hole every ~55 m)
    "hole_twin_maud": 0.25,          # GUESS: cored/jacked 1.35 m link between twin bores, sealed
    "hole_partition_maud": 0.02,     # GUESS: opening in a precast centre wall (single bore)
    "hole_trench_maud": 0.05,        # GUESS: steel stub pipe + flanges between side-by-side pipes
    "valve_spacing_km": 5,           # vacuum isolation gate valve every 5 km per tube
    "valve_maud": 3.0,               # GUESS: 3 m vacuum gate valve installed
    "mande_maud_per_bore_km": 3.0,   # GUESS: power, comms, pumps, drainage, lights (HS2 rail M&E ~6/km)

    # ---- trench / cut-and-cover (rural flat-to-rolling land) ----
    "trench_cover_m": 2.0,           # soil over the top: enough for stable temperature + farming above
    "trench_bed_m": 0.3,
    "trench_gap_m": 1.0,             # between the two pipes
    "trench_work_m": 0.6,            # working space each side
    "trench_slope": 0.75,            # side slope h:v (no shoring in rural soil)
    "trench_extra_depth_m": 1.5,     # GUESS: average extra cut to keep the line straight/level enough
                                     # (650 km/h needs ~65 km vertical curve radius)
    "dig_maud_per_m3": 0.000025,     # bulk rural excavation. GUESS (A$25/m3)
    "backfill_maud_per_m3": 0.00002, # GUESS
    "bedding_maud_per_m3": 0.00006,  # select fill around pipe. GUESS
    "trench_pipe": "steel16",        # "steel16" (16 mm steel pipe) or "rcp" (concrete pipe + 6 mm steel liner)
    "rcp_t_frac": 0.085,             # concrete pipe wall ~8.5% of dia
    "rcp_maud_per_m3": 0.0009,       # GUESS
    "crossings_per_km": 0.5,         # roads, creeks, rail: one every 2 km
    "crossing_maud": 1.5,            # GUESS: trenchless crossing / culvert
    "land_maud_per_km": 0.3,         # GUESS: 30 m easement + compensation through farmland
    "trench_shaft_spacing_km": 10,   # pump/valve/access stations

    # ---- embodied CO2 factors (kg CO2e per kg unless said) ----
    "co2_precast": 0.178,     # ICE V3 precast C40/50 (IStructE guide)
    "co2_insitu": 0.120,      # ICE V3 C32/40 25% GGBS
    "co2_rebar": 1.99,        # ICE V3 worldwide rebar
    "co2_steel": 2.0,         # GUESS for plate/pipe (ICE sections 1.55 world, UK 2.45)
    "co2_grout": 0.20,        # GUESS (cement-rich)
    "unmodelled_co2_frac": 0.40,   # calibration: walkways, cross-passage concrete, site works, temporary
                                   # works etc. Without it the model reads ~30% under CERN's LCA.
    "rho_conc": 2.45,         # t/m3
    "rho_steel": 7.85,        # t/m3
    "kwh_per_m3_bored": 30,   # GUESS: TBM + conveyor + ventilation per m3 dug
    "grid_kg_per_kwh": 0.70,  # GUESS: NSW/Vic grid ~0.65-0.8 kg/kWh
    "diesel_kg_per_m3_moved": 2.7,   # ~1 L diesel per m3 earthworks
    "spoil_haul_km": 20, "road_kg_per_t_km": 0.1065,   # IStructE road transport factor

    # ---- design choices from the air + pod work ----
    "pod_d": 2.3,
    "partition_m": 0.3,       # centre wall thickness for single-bore-with-wall option

    # ---- route (Sydney-Melbourne, 713 km). Splits are GUESSES, change them ----
    "route_km": 713,
    "urban_km": 50,           # deep bore under Sydney (~30 km) and Melbourne (~20 km) suburbs
    "urban_depth_m": 40, "urban_shaft_spacing_km": 2.0,
    "hills_km": 120,          # ridges / Great Dividing Range crossings: bored
    "hills_depth_m": 30, "hills_shaft_spacing_km": 10.0,
    "rural_depth_m": 15,      # if the rural part is bored shallow instead of trenched
    "rural_shaft_spacing_km": 10.0,

    # ---- CO2 payback (same assumptions as route doc) ----
    "flyers_per_year": 8.8e6, "flight_kg_per_pkm": 0.13,
    "aud_per_eur": 1.75, "aud_per_gbp": 2.05, "aud_per_usd": 1.54,

    # ---- sweep ----
    "diameters": [2.8, 3.0, 3.3, 3.6, 4.0, 4.5, 5.0, 5.4, 6.0],
}

P = dict(PARAMS)


# --------------------------------------------------------------------------
# helpers
# --------------------------------------------------------------------------
def circ_area(d):
    return math.pi * d * d / 4


def markup(direct):
    """Direct cost -> out-turn cost (indirects, contingency, regional price level)."""
    return direct * (1 + P["indirects"]) * (1 + P["contingency"]) * P["region_factor"]


def liner_items(d_int, kind):
    """Cost (M AUD/km) and CO2 (t/km) of making ONE tube airtight."""
    if kind == "membrane":
        area = math.pi * d_int * 1000
        return area * P["membrane_maud_per_m2"], area * 0.004  # ~4 kg CO2/m2 GUESS
    t = 0.006 if kind == "steel6" else 0.016
    tonnes = math.pi * d_int * t * P["rho_steel"] * 1000
    rate = P["steel_liner_maud_per_t"] if kind == "steel6" else P["steel_pipe_maud_per_t"]
    return tonnes * rate, tonnes * P["co2_steel"]


# --------------------------------------------------------------------------
# one bored tube, per km
# --------------------------------------------------------------------------
def bored_tube_per_km(d_int, method="tbm"):
    """Direct cost (M AUD) and CO2 (t) of one bored tube, 1 km, excluding
    shafts, holes, valves and M&E. Returns dict of parts."""
    out = {}
    if method == "tbm":
        t = max(P["lining_t_min"], P["lining_t_frac"] * d_int)
        d_exc = d_int + 2 * t + 2 * P["overcut_m"]
        a_exc = circ_area(d_exc)
        lining_m3 = (circ_area(d_int + 2 * t) - circ_area(d_int)) * 1000
        grout_m3 = (a_exc - circ_area(d_int + 2 * t)) * 1000
        spread = P["spread_base_maud_wk"] + P["spread_per_m2_maud_wk"] * d_exc ** 2
        rate = max(60, P["advance_m_wk_at_3m"] - P["advance_drop_per_m"] * (d_exc - 3))
        weeks = 1000 / rate
        tbm_price = P["tbm_price_base_maud"] + P["tbm_price_per_m2_maud"] * d_exc ** 2
        out["crew_time"] = spread * weeks
        out["boring"] = a_exc * 1000 * P["boring_maud_per_m3"]
        out["machine"] = tbm_price * (1 - P["tbm_resale_frac"]) / P["tbm_drive_km"]
        out["lining"] = lining_m3 * P["segment_maud_per_m3"] + grout_m3 * P["grout_maud_per_m3"]
        conc_t = lining_m3 * P["rho_conc"]
        co2_lining = (conc_t * P["co2_precast"] + lining_m3 * P["segment_rebar_kg_m3"] / 1000 * P["co2_rebar"]
                      + grout_m3 * 2.0 * P["co2_grout"])
    else:  # pipe jacking
        t = P["jack_pipe_t_frac"] * d_int
        d_exc = d_int + 2 * t + 2 * 0.02
        a_exc = circ_area(d_exc)
        lining_m3 = (circ_area(d_int + 2 * t) - circ_area(d_int)) * 1000
        rate = P["jack_advance_m_wk"]
        weeks = 1000 / rate
        out["crew_time"] = P["jack_spread_maud_wk"] * weeks
        out["boring"] = a_exc * 1000 * P["boring_maud_per_m3"]
        out["machine"] = 0.5  # GUESS: MTBM + jacking frame amortised per km
        out["lining"] = lining_m3 * P["jack_pipe_maud_per_m3"]
        co2_lining = lining_m3 * P["rho_conc"] * P["co2_precast"] + lining_m3 * 0.06 * P["co2_rebar"]
    out["spoil"] = a_exc * 1000 * P["spoil_maud_per_m3"]
    co2_energy = a_exc * 1000 * P["kwh_per_m3_bored"] * P["grid_kg_per_kwh"] / 1000
    co2_haul = a_exc * 1000 * 2.0 * P["spoil_haul_km"] * P["road_kg_per_t_km"] / 1000
    out["_co2"] = co2_lining + co2_energy + co2_haul
    out["_d_exc"] = d_exc
    out["_weeks"] = weeks
    return out


def invert_items(d_int):
    """Concrete floor that carries the guideway, one tube, per km: (M AUD, t CO2)."""
    m3 = P["invert_m3_per_m_per_d2"] * d_int ** 2 * 1000
    return m3 * P["invert_maud_per_m3"], m3 * P["rho_conc"] * P["co2_insitu"] + m3 * 0.05 * P["co2_rebar"]


def shaft_cost(depth, urban):
    c = P["shaft_base_maud"] + P["shaft_per_m_depth_maud"] * depth
    return c * (P["urban_shaft_factor"] if urban else 1.0)


# --------------------------------------------------------------------------
# a whole cross-section option, per ROUTE km (both directions)
# --------------------------------------------------------------------------
def option_per_route_km(option, d_int, depth=15, shaft_spacing=10.0, urban=False,
                        liner=None, return_parts=False):
    """option: 'twin_tbm', 'single_tbm_wall', 'twin_jack', 'trench'.
    d_int is the inside diameter of EACH tube (the air model's number).
    Returns (out-turn M AUD per route-km, t CO2 per route-km, parts dict of direct costs)."""
    liner = liner or P["liner"]
    parts = {}
    co2 = 0.0
    if option in ("twin_tbm", "twin_jack"):
        b = bored_tube_per_km(d_int, "tbm" if option == "twin_tbm" else "jack")
        for k in ("crew_time", "boring", "machine", "lining", "spoil"):
            parts[k] = 2 * b[k]
        co2 += 2 * b["_co2"]
        lc, lco2 = liner_items(d_int, liner)
        parts["airtight_liner"] = 2 * lc
        co2 += 2 * lco2
        parts["relief_holes"] = P["relief_holes_per_km"] * P["hole_twin_maud"]
        spacing = shaft_spacing if option == "twin_tbm" else min(shaft_spacing, P["jack_drive_km"])
        parts["shafts"] = shaft_cost(depth, urban) / spacing
        n_tubes = 2
    elif option == "single_tbm_wall":
        # one big bore split down the middle by a wall. Each half must hold a
        # circle of (pod + clearance) and have the same free air area as a d_int tube.
        need_r = d_int / 2                       # same clearance circle as the twin tube
        d_big = 2 * (2 * need_r) + P["partition_m"]   # two circles side by side + wall
        b = bored_tube_per_km(d_big, "tbm")
        for k in ("crew_time", "boring", "machine", "lining", "spoil"):
            parts[k] = b[k]
        co2 += b["_co2"]
        wall_m3 = P["partition_m"] * d_big * 1000
        parts["centre_wall"] = wall_m3 * P["segment_maud_per_m3"]
        co2 += wall_m3 * P["rho_conc"] * P["co2_precast"] + wall_m3 * 0.08 * P["co2_rebar"]
        # liner: perimeter of the big circle + both faces of the wall
        perim_equiv = (math.pi * d_big + 2 * d_big) / math.pi   # as an equivalent diameter
        lc, lco2 = liner_items(perim_equiv, liner)
        parts["airtight_liner"] = lc
        co2 += lco2
        parts["relief_holes"] = P["relief_holes_per_km"] * P["hole_partition_maud"]
        parts["shafts"] = shaft_cost(depth, urban) / shaft_spacing
        n_tubes = 2
        parts["_d_big"] = d_big
    elif option == "trench":
        kind = P["trench_pipe"]
        if kind == "steel16":
            d_out = d_int + 0.032 + 0.1          # + stiffener rings / coating
            tonnes = math.pi * d_int * 0.016 * P["rho_steel"] * 1000
            parts["pipe"] = 2 * tonnes * P["steel_pipe_maud_per_t"]
            co2 += 2 * tonnes * P["co2_steel"]
        else:
            t = P["rcp_t_frac"] * d_int
            d_out = d_int + 2 * t
            m3 = (circ_area(d_out) - circ_area(d_int)) * 1000
            parts["pipe"] = 2 * m3 * P["rcp_maud_per_m3"]
            co2 += 2 * (m3 * P["rho_conc"] * P["co2_precast"] + m3 * 0.08 * P["co2_rebar"])
            lc, lco2 = liner_items(d_int, "steel6")
            parts["airtight_liner"] = 2 * lc
            co2 += 2 * lco2
        depth_t = P["trench_bed_m"] + d_out + P["trench_cover_m"] + P["trench_extra_depth_m"]
        w_bot = 2 * d_out + P["trench_gap_m"] + 2 * P["trench_work_m"]
        w_top = w_bot + 2 * P["trench_slope"] * depth_t
        dig_m3 = (w_bot + w_top) / 2 * depth_t * 1000
        bed_m3 = (w_bot * (P["trench_bed_m"] + d_out) - 2 * circ_area(d_out)) * 1000
        back_m3 = dig_m3 - bed_m3 - 2 * circ_area(d_out) * 1000
        parts["earthworks"] = (dig_m3 * P["dig_maud_per_m3"] + bed_m3 * P["bedding_maud_per_m3"]
                               + back_m3 * P["backfill_maud_per_m3"])
        co2 += dig_m3 * 2 * P["diesel_kg_per_m3_moved"] / 1000   # dig + backfill
        parts["crossings"] = P["crossings_per_km"] * P["crossing_maud"]
        parts["land"] = P["land_maud_per_km"]
        parts["relief_holes"] = P["relief_holes_per_km"] * P["hole_trench_maud"]
        parts["shafts"] = shaft_cost(5, False) / P["trench_shaft_spacing_km"]
        n_tubes = 2
        parts["_trench_m3_per_m"] = dig_m3 / 1000
    else:
        raise ValueError(option)

    ic, ico2 = invert_items(d_int)
    parts["invert_floor"] = n_tubes * ic
    co2 += n_tubes * ico2
    parts["vacuum_valves"] = n_tubes * P["valve_maud"] / P["valve_spacing_km"]
    parts["m_and_e"] = n_tubes * P["mande_maud_per_bore_km"]
    co2 *= 1 + P["unmodelled_co2_frac"]
    direct = sum(v for k, v in parts.items() if not k.startswith("_"))
    total = markup(direct)
    if return_parts:
        return total, co2, parts
    return total, co2


# --------------------------------------------------------------------------
# route scenarios
# --------------------------------------------------------------------------
def route(scenario):
    """scenario: dict(name, d, urban=option, hills=option, rural=option, liner)."""
    d = scenario["d"]
    lin = scenario.get("liner")
    rural_km = P["route_km"] - P["urban_km"] - P["hills_km"]
    segs = [
        ("urban", P["urban_km"], scenario["urban"], P["urban_depth_m"], P["urban_shaft_spacing_km"], True),
        ("hills", P["hills_km"], scenario["hills"], P["hills_depth_m"], P["hills_shaft_spacing_km"], False),
        ("rural", rural_km, scenario["rural"], P["rural_depth_m"], P["rural_shaft_spacing_km"], False),
    ]
    cost = co2 = 0.0
    detail = {}
    parts_sum = {}
    for name, km, opt, depth, sp, urb in segs:
        c, e, parts = option_per_route_km(opt, d, depth, sp, urb, lin, return_parts=True)
        cost += c * km
        co2 += e * km
        detail[name] = (km, opt, c, e)
        mk = markup(1.0)
        for k, v in parts.items():
            if not k.startswith("_"):
                parts_sum[k] = parts_sum.get(k, 0) + v * mk * km
    return cost, co2, detail, parts_sum


SCENARIOS = [
    dict(name="A. Old plan: twin 4.5 m TBM all the way", d=4.5,
         urban="twin_tbm", hills="twin_tbm", rural="twin_tbm"),
    dict(name="B. Twin 3.0 m TBM all the way", d=3.0,
         urban="twin_tbm", hills="twin_tbm", rural="twin_tbm"),
    dict(name="C. One 6.3 m bore with centre wall, all the way", d=3.0,
         urban="single_tbm_wall", hills="single_tbm_wall", rural="single_tbm_wall"),
    dict(name="D. Twin 3.0 m: bored in cities+hills, trench in farmland", d=3.0,
         urban="twin_tbm", hills="twin_tbm", rural="trench"),
    dict(name="E. As D, cities+hills as one bore with centre wall", d=3.0,
         urban="single_tbm_wall", hills="single_tbm_wall", rural="trench"),
    dict(name="F. As D, 2.8 m tubes (650 km/h)", d=2.8,
         urban="twin_tbm", hills="twin_tbm", rural="trench"),
]


# --------------------------------------------------------------------------
# benchmark check: does the model land near real projects?
# --------------------------------------------------------------------------
def benchmarks():
    """Real projects converted to M AUD-2025 per km of ONE bore, next to the
    model's figure for a similar tunnel. Conversion factors are rough."""
    eur16 = 1.28 * P["aud_per_eur"]          # EU HICP 2016->2025 ~ +28%
    eur21 = 1.18 * P["aud_per_eur"]
    gbp11 = 1.45 * P["aud_per_gbp"]          # UK GDP deflator 2011->2025 ~ +45%
    usd20 = 1.24 * P["aud_per_usd"]          # US CPI 2020->2025 ~ +24%
    rows = []
    def model_single(d, depth, sp, urban):
        # one bore with its share of shafts, no vacuum extras (real tunnels don't have them)
        b = bored_tube_per_km(d, "tbm")
        direct = sum(b[k] for k in ("crew_time", "boring", "machine", "lining", "spoil"))
        direct += shaft_cost(depth, urban) / sp
        return markup(direct)
    rows.append(("EU rail tunnels, TBM single-track ~9 m (EU unit cost study, 2016)",
                 25 * eur16, model_single(8.0, 30, 10, False)))
    rows.append(("HS2 guide: civil cost per single-tunnel km, 8.8 m ID (2011)",
                 33.07 * gbp11, model_single(8.8, 30, 5, False)))
    rows.append(("Brenner Base Tunnel: 7.7 bn EUR / ~230 km of tunnel system (2021)",
                 7700 / 230 * eur21, model_single(8.1, 300, 8, False)))
    rows.append(("London Power Tunnels 2: 1 bn GBP / 32.5 km, 3-3.5 m, urban (~2020-26)",
                 1000 / 32.5 * P["aud_per_gbp"], model_single(3.2, 30, 2.5, True)))
    rows.append(("Las Vegas LVCC Loop: 52.5 M USD / 2 x 1.29 km, 3.66 m, incl 3 stations (2020)",
                 52.5 / 2.58 * usd20, model_single(3.66, 12, 1.3, False)))
    rows.append(("Lee Tunnel London: 635 M GBP / 6.9 km, 7.2 m, 75-80 m deep (~2010-16)",
                 635 / 6.9 * P["aud_per_gbp"] * 1.3, model_single(7.2, 78, 3.5, True)))
    rows.append(("Boring Co 'Prufrock' TARGET <5 M USD/mile (not achieved yet)",
                 5 / 1.609 * P["aud_per_usd"], float("nan")))
    rows.append(("CO2 check - CERN CLIC drive-beam tunnel 5.6 m ID: 8,050 t CO2e/km",
                 8050, (bored_tube_per_km(5.6, "tbm")["_co2"] + invert_items(5.6)[1]) * (1 + P["unmodelled_co2_frac"])))
    return rows


# --------------------------------------------------------------------------
# output
# --------------------------------------------------------------------------
def fmt_bn(m):
    return f"{m / 1000:6.1f} bn"


def run(make_charts=True):
    out_lines = []
    pr = out_lines.append
    pr("=" * 78)
    pr("VACTRAIN TUNNEL COST MODEL  (M AUD 2025, out-turn incl. "
       f"{P['indirects']:.0%} indirects + {P['contingency']:.0%} contingency, region x{P['region_factor']})")
    pr("=" * 78)

    pr("\n1) Does the model match real tunnels?  (M AUD per km of ONE bore)")
    pr(f"   {'project':78s} {'real':>7s} {'model':>7s}")
    for name, real, mod in benchmarks():
        ms = "   -   " if mod != mod else f"{mod:7.0f}"
        pr(f"   {name:78s} {real:7.0f} {ms}")

    pr("\n2) Cost per ROUTE km (both directions), rural, shallow, by method and tube size")
    opts = ["twin_tbm", "single_tbm_wall", "twin_jack", "trench"]
    pr(f"   {'tube ID m':>9s} " + " ".join(f"{o:>16s}" for o in opts) + "   CO2 t/km (TBM | trench)")
    sweep = []
    for d in P["diameters"]:
        row = [d]
        vals = []
        for o in opts:
            c, e = option_per_route_km(o, d, depth=P["rural_depth_m"], shaft_spacing=P["rural_shaft_spacing_km"])
            vals.append((c, e))
            row += [c, e]
        sweep.append(row)
        pr(f"   {d:9.1f} " + " ".join(f"{c:16.1f}" for c, _ in vals)
           + f"   {vals[0][1]:6.0f} | {vals[3][1]:6.0f}")

    pr("\n3) Where the money goes: twin 3.0 m TBM vs trench, per route-km (out-turn M AUD)")
    for o in ("twin_tbm", "single_tbm_wall", "trench"):
        tot, e, parts = option_per_route_km(o, 3.0, P["rural_depth_m"], P["rural_shaft_spacing_km"],
                                            return_parts=True)
        mk = markup(1.0)
        items = sorted(((k, v * mk) for k, v in parts.items() if not k.startswith("_")),
                       key=lambda kv: -kv[1])
        extra = f" (bore {parts['_d_big']:.1f} m)" if "_d_big" in parts else ""
        pr(f"   {o}{extra}: total {tot:.1f}")
        pr("      " + ", ".join(f"{k} {v:.1f}" for k, v in items))

    pr(f"\n4) Sydney-Melbourne ({P['route_km']} km: {P['urban_km']} km urban bored, "
       f"{P['hills_km']} km hills bored, {P['route_km'] - P['urban_km'] - P['hills_km']} km farmland)")
    saved_per_yr = P["flyers_per_year"] * P["route_km"] * P["flight_kg_per_pkm"] / 1000  # t/yr
    pr(f"   {'scenario':62s} {'cost AUD':>10s} {'per km':>7s} {'CO2 Mt':>7s} {'payback':>8s}")
    res = []
    for s in SCENARIOS:
        c, e, det, parts = route(s)
        res.append((s, c, e, det, parts))
        pr(f"   {s['name']:62s} {fmt_bn(c):>10s} {c / P['route_km']:7.0f} {e / 1e6:7.2f} "
           f"{e / saved_per_yr:6.1f} yr")
    base = res[0][1]
    pr("\n   Savings vs old plan (A):")
    for s, c, e, det, parts in res[1:]:
        pr(f"   {s['name'][:2]} saves {fmt_bn(base - c)} ({(base - c) / base:.0%})")
    pr(f"\n   CO2 payback assumes all {P['flyers_per_year'] / 1e6:.1f} M yearly flyers switch "
       f"({saved_per_yr / 1e6:.2f} Mt/yr saved). Half switching = double the years.")
    kmyr = 52 * 1000 / bored_tube_per_km(3.0)["_weeks"] / 1000
    bored = 2 * (P["urban_km"] + P["hills_km"])
    pr(f"\n   TBM fleet: one 3.0 m machine digs ~{kmyr:.0f} km/yr. Scenario D bores {bored:.0f} tube-km "
       f"= {bored / kmyr:.0f} machine-years (e.g. 8 machines for ~{bored / kmyr / 8:.1f} yr).")

    best = min(res, key=lambda r: r[1])
    pr(f"\n5) Breakdown of cheapest scenario ({best[0]['name'][:2].strip('. ')}), bn AUD:")
    for k, v in sorted(best[4].items(), key=lambda kv: -kv[1]):
        pr(f"   {k:16s} {v / 1000:6.2f}")

    pr("\n6) Sensitivity on cheapest scenario (one knob at a time):")
    knobs = [("region_factor", 0.6), ("region_factor", 1.5), ("contingency", 0.5),
             ("trench_extra_depth_m", 4.0), ("liner", "membrane"), ("trench_pipe", "rcp"),
             ("hole_twin_maud", 1.0), ("steel_pipe_maud_per_t", 0.0065), ("hills_km", 250)]
    bc = best[1]
    for k, v in knobs:
        old = P[k]
        P[k] = v
        c, e, _, _ = route(best[0])
        P[k] = old
        pr(f"   {k} = {v!s:9s} -> {fmt_bn(c)}  ({(c - bc) / bc:+.0%}),  CO2 {e / 1e6:.2f} Mt")

    text = "\n".join(out_lines)
    print(text)
    with open(os.path.join(HERE, "results.txt"), "w") as f:
        f.write(text + "\n")
    with open(os.path.join(HERE, "results.csv"), "w", newline="") as f:
        w = csv.writer(f)
        hdr = ["tube_id_m"]
        for o in opts:
            hdr += [f"{o}_maud_per_route_km", f"{o}_tco2_per_route_km"]
        w.writerow(hdr)
        for r in sweep:
            w.writerow([f"{x:.3f}" for x in r])
        w.writerow([])
        w.writerow(["scenario", "cost_bn_aud", "maud_per_km", "co2_mt"])
        for s, c, e, det, parts in res:
            w.writerow([s["name"], f"{c / 1000:.2f}", f"{c / P['route_km']:.1f}", f"{e / 1e6:.3f}"])
    if make_charts:
        charts(sweep, opts, res)


def charts(sweep, opts, res):
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("\n(matplotlib not installed: skipping charts)")
        return
    cols = ["#257de0", "#f47230", "#00b894", "#6a4ce2"]
    labels = {"twin_tbm": "Twin TBM bores", "single_tbm_wall": "One bore + centre wall",
              "twin_jack": "Pipe jacking (shafts every 1 km)", "trench": "Trench (buried steel pipes)"}
    plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False})

    fig, ax = plt.subplots(figsize=(8, 5))
    xs = [r[0] for r in sweep]
    for i, o in enumerate(opts):
        ys = [r[1 + 2 * i] for r in sweep]
        ax.plot(xs, ys, color=cols[i], lw=2, marker="o", ms=5, label=labels[o])
        ax.annotate(labels[o], (xs[-1], ys[-1]), xytext=(6, 0), textcoords="offset points",
                    va="center", fontsize=9, color="#333333")
    ax.axvline(3.0, color="#999999", lw=1, ls="--")
    ax.text(3.04, ax.get_ylim()[0] + 2, "3.0 m (air model pick)", fontsize=8, color="#666666", va="bottom")
    ax.set_xlabel("Inside diameter of each tube (m)")
    ax.set_ylabel("M AUD per route-km (both directions)")
    ax.set_title("Cost per km vs tube size, farmland, shallow")
    ax.grid(axis="y", color="#e5e5e5")
    ax.set_xlim(2.7, 7.6)
    ax.set_axisbelow(True)
    ax.legend(frameon=False, loc="upper left", bbox_to_anchor=(0.08, 1.0))
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, "1_cost_vs_diameter.png"), dpi=140)
    plt.close(fig)

    fig, axs = plt.subplots(1, 2, figsize=(11, 4.6), sharey=True)
    names = [s["name"][:2].strip(". ") for s, *_ in res]
    full = [s["name"][3:] for s, *_ in res]
    costs = [c / 1000 for _, c, *_ in res]
    co2s = [e / 1e6 for _, _, e, *_ in res]
    yl = [f"{n}. {f}" for n, f in zip(names, full)]
    axs[0].barh(yl, costs, color="#257de0", height=0.6)
    axs[1].barh(yl, co2s, color="#00b894", height=0.6)
    for a, vals, unit in ((axs[0], costs, " bn"), (axs[1], co2s, " Mt")):
        for y, v in enumerate(vals):
            a.text(v, y, f" {v:.0f}{unit}" if unit == " bn" else f" {v:.1f}{unit}", va="center", fontsize=9)
        a.grid(axis="x", color="#e5e5e5")
        a.set_axisbelow(True)
    axs[0].invert_yaxis()   # shared y: invert once
    axs[0].set_title("Construction cost, bn AUD 2025")
    axs[1].set_title("Embodied CO2e, million tonnes")
    fig.suptitle(f"Sydney-Melbourne ({P['route_km']} km) tube options")
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, "2_route_scenarios.png"), dpi=140)
    plt.close(fig)

    best = min(res, key=lambda r: r[1])
    items = sorted(best[4].items(), key=lambda kv: kv[1])
    fig, ax = plt.subplots(figsize=(8, 4.8))
    ax.barh([k.replace("_", " ") for k, _ in items], [v / 1000 for _, v in items], color="#6a4ce2", height=0.6)
    for y, (_, v) in enumerate(items):
        ax.text(v / 1000, y, f" {v / 1000:.1f}", va="center", fontsize=9)
    ax.set_xlabel("bn AUD 2025 (out-turn)")
    ax.set_title(f"Where the money goes: scenario {best[0]['name'][:2].strip('. ')}")
    ax.grid(axis="x", color="#e5e5e5")
    ax.set_axisbelow(True)
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, "3_cheapest_breakdown.png"), dpi=140)
    plt.close(fig)
    print("\nCharts written: 1_cost_vs_diameter.png, 2_route_scenarios.png, 3_cheapest_breakdown.png")


SOURCES = """
EU unit cost study, Annex 13 tunnelling (2018, EUR-2016): TBM single-track 25 M EUR/km, cut&cover double-track 11,
  twin bores ~2x a single double-track bore. ec.europa.eu/regional_policy/sources/studies/assess_unit_cost_rail/annex_13_case_study_tunneling.pdf
HS2 Guide to Tunnelling Costs (2011 prices): 22-25k GBP per twin route-m construction, spoil 3-4.5k GBP/twin m,
  TBM 16-18 M GBP, 400 mm lining on 8.8 m. assets.publishing.service.gov.uk/media/5a819fe740f0b623026984f5/HS2_Guide_to_Tunnelling_Costs.pdf
UK tunnelling benchmarking (IPA 2018): advance 150-200 m/week; diameter and length drive cost.
London Power Tunnels 2: 32.5 km, 3-3.5 m, ~1 bn GBP. en.wikipedia.org/wiki/London_Power_Tunnels
Lee Tunnel: 6.9 km, 7.2 m, ~75 m deep, 635 M GBP. en.wikipedia.org/wiki/Lee_Tunnel
Brenner Base Tunnel: 7.7 bn EUR base (2021), ~230 km tunnel system. bbt-se.com
Las Vegas LVCC Loop: 52.5 M USD, twin 0.8 mile, 12 ft ID. enr.com/articles/51596
Boring Co Prufrock target <5 M USD/mile. boringcompany.com/prufrock
Melbourne Metro Tunnel: ~11 bn AUD for 9 km with 5 stations. transitcosts.com/melbourne-metro-tunnel/
CERN LCA (Arup, 2023): CLIC 5.6 m tunnel 8,050 t CO2e/km. indico.cern.ch (CERN LCA Final Report June 2023)
IStructE 'How to calculate embodied carbon' (ICE V3 factors). istructe.org
"""


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", help="JSON file overriding any PARAMS key")
    ap.add_argument("--dump-config", action="store_true")
    ap.add_argument("--region", type=float, help="shortcut for region_factor")
    ap.add_argument("--no-charts", action="store_true")
    a = ap.parse_args()
    if a.dump_config:
        print(json.dumps(PARAMS, indent=2))
        return
    if a.config:
        with open(a.config) as f:
            P.update(json.load(f))
    if a.region is not None:
        P["region_factor"] = a.region
    run(make_charts=not a.no_charts)


if __name__ == "__main__":
    main()
