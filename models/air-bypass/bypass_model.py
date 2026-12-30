#!/usr/bin/env python3
"""
Vactrain air-bypass model
=========================

Sizes the three ways of getting rid of the air a pod pushes in front of it:

  1. Relief holes between the two tubes (one tube per direction)
  2. Bypass loops (same tube, leave ahead of the nose, re-enter behind the tail)
  3. A nose compressor that swallows air and dumps it behind the pod

...and trades them off against tube diameter (the Kantrowitz limit) for
cruise speeds of 500-800 km/h, including what happens when two pods pass each
other in the two tubes (pod-passing interference).

It is a quasi-steady, 1-D, napkin-grade model. Good for "which knob matters and
roughly how much", not for building anything. See README.md in this folder for the physics.

HOW TO RUN
----------
  pip install matplotlib                # only needed for the charts

  python bypass_model.py                # full sweep with default numbers -> charts + results
  python bypass_model.py --speed 650 --tube-d 4.0 --comp-kw 100
                                        # check ONE design and print everything about it
  python bypass_model.py --config my_numbers.json
                                        # override any value in PARAMS (see below)
  python bypass_model.py --dump-config  # print all parameters as JSON to start your own file

Any key in PARAMS can go into the JSON file, e.g.
  {"pod_d": 2.5, "pod_len": 10, "zone_max": 400, "speeds_kmh": [600, 650, 700]}
"""

import argparse
import json
import math
import os
import sys

# --------------------------------------------------------------------------
# PARAMETERS  (every number you might want to change lives here)
# --------------------------------------------------------------------------
PARAMS = {
    # --- air in the tube ---
    "p_amb": 100.0,         # Pa, tube pressure
    "T_amb": 288.0,         # K, tube air temperature (underground ~ constant)
    "gamma": 1.4,
    "R": 287.0,             # J/kg/K
    "cp": 1005.0,           # J/kg/K

    # --- pod ---
    "pod_d": 2.3,           # m, max pod diameter
    "pod_len": 8.0,         # m, pod length (3-4 x diameter)
    "wall_clearance": 0.25, # m, minimum gap pod-to-wall (sets the smallest tube allowed)

    # --- relief holes (tube to tube) ---
    "hole_cd": 0.6,         # discharge coefficient of a sharp hole
    "zone_max": 300.0,      # m, max length of the pressurised zone ahead of the nose.
                            #    Biggest modelling guess! Longer zone = fewer/smaller holes.
    "hole_max_frac": 0.45,  # hole diameter may be at most this x tube diameter
    "hole_min_spacing": 2.0,# m, closest two holes can be (concrete web between them)
    "holes_per_zone_min": 5,# need >= this many holes inside the zone so flow is smooth
    "spacing_le_pod_len": False, # True = old rule "always a hole within one pod length"

    # --- bypass loops (same tube) ---
    "loop_cd": 0.45,        # loop discharge coeff incl. bend + entry/exit losses

    # --- nose compressor ---
    "comp_pr": 3.0,         # pressure ratio (3 if it also feeds air bearings)
    "comp_eta": 0.75,       # isentropic efficiency
    "comp_kw_max": 250.0,   # kW, most the pod can power from on-board batteries
    "inlet_area_frac": 0.35,# compressor inlet area as fraction of pod frontal area
    "inlet_mach": 0.6,      # Mach number at compressor face

    # --- passing interference ---
    "wake_len": 50.0,       # m, length behind the tail where pressure recovers to ambient
    "spike_max_pa": 15.0,   # Pa, max allowed pressure blip in front of the pod while passing
    "headway_s": 120.0,     # s between pods in each direction

    # --- route / ops ---
    "route_km": 500.0,
    "accel": 1.0,           # m/s^2
    "hours_per_day": 18.0,
    "years": 30.0,

    # --- rough costs (made-up but order-of-magnitude; CHANGE THESE) ---
    "tunnel_meur_per_km_ref": 40.0,  # M EUR per km of ONE bore at the reference diameter
    "tunnel_d_ref": 6.0,             # m
    "tunnel_exp": 2.0,               # cost ~ diameter^exp (excavated volume ~ D^2)
    "hole_meur_fixed": 0.03,         # M EUR per cross-hole (fixed part)
    "hole_meur_per_m2": 0.02,        # M EUR per m^2 of hole area
    "eur_per_kwh": 0.10,

    # --- sweep ---
    "speeds_kmh": [500, 600, 650, 700, 800],
    "tube_d_min": None,     # None -> pod_d + 2*wall_clearance
    "tube_d_max": 7.0,
    "tube_d_step": 0.1,
    "comp_steps": 16,       # compressor flow levels tried between 0 and its max
    "out_dir": None,        # None -> folder of this script
}


# --------------------------------------------------------------------------
# GAS DYNAMICS HELPERS
# --------------------------------------------------------------------------
class Gas:
    def __init__(self, P):
        self.P = P
        self.g = P["gamma"]
        self.R = P["R"]
        self.a = math.sqrt(self.g * self.R * P["T_amb"])  # speed of sound

    def stagnation(self, M):
        g = self.g
        f = 1 + (g - 1) / 2 * M * M
        return self.P["p_amb"] * f ** (g / (g - 1)), self.P["T_amb"] * f

    def flux(self, M, p0, T0):
        """Isentropic mass flux (kg/s per m^2) at Mach M for given stagnation state."""
        g = self.g
        return (p0 / math.sqrt(self.R * T0) * math.sqrt(g) * M
                * (1 + (g - 1) / 2 * M * M) ** (-(g + 1) / (2 * (g - 1))))

    def mach_from_flux(self, G, p0, T0):
        """Subsonic Mach that carries flux G. Returns 1.0 if G >= choked flux."""
        if G >= self.flux(1.0, p0, T0):
            return 1.0
        lo, hi = 0.0, 1.0
        for _ in range(40):
            mid = (lo + hi) / 2
            if self.flux(mid, p0, T0) < G:
                lo = mid
            else:
                hi = mid
        return (lo + hi) / 2

    def static_p(self, M, p0):
        g = self.g
        return p0 * (1 + (g - 1) / 2 * M * M) ** (-g / (g - 1))

    def orifice(self, p_up, p_dn, T0, cd):
        """Compressible flow through a hole, kg/s per m^2. Negative = backwards."""
        if p_up < p_dn:
            return -self.orifice(p_dn, p_up, T0, cd)
        if p_up <= 0:
            return 0.0
        g = self.g
        crit = (2 / (g + 1)) ** (g / (g - 1))
        r = max(p_dn / p_up, crit)
        psi = math.sqrt(max(0.0, 2 * g / (g - 1) * (r ** (2 / g) - r ** ((g + 1) / g))))
        return cd * p_up / math.sqrt(self.R * T0) * psi

    def comp_power_w(self, mdot, T0):
        P = self.P
        k = (self.g - 1) / self.g
        return mdot * P["cp"] * T0 * (P["comp_pr"] ** k - 1) / P["comp_eta"]


def area(d):
    return math.pi * d * d / 4


# --------------------------------------------------------------------------
# CORE: one pod, one tube, one speed
# --------------------------------------------------------------------------
def pod_flows(gas, v, tube_d, mdot_comp):
    """Mass flows in the pod frame. Everything the pod sweeps must go through
    the annulus, the compressor, or out through relief holes/loops."""
    P = gas.P
    M = v / gas.a
    p0, T0 = gas.stagnation(M)
    A_t, A_p = area(tube_d), area(P["pod_d"])
    A_ann = A_t - A_p
    mdot_in = gas.flux(M, p0, T0) * A_t              # = rho * v * A_tube
    mdot_ann_cap = gas.flux(1.0, p0, T0) * A_ann     # Kantrowitz: annulus choked
    # compressor can't swallow more than its inlet passes
    A_in = P["inlet_area_frac"] * A_p
    mdot_inlet_cap = gas.flux(P["inlet_mach"], p0, T0) * A_in
    mdot_comp = min(mdot_comp, mdot_inlet_cap)
    excess = max(0.0, mdot_in - mdot_ann_cap - mdot_comp)
    return dict(M=M, p0=p0, T0=T0, A_t=A_t, A_p=A_p, A_ann=A_ann,
                mdot_in=mdot_in, mdot_ann_cap=mdot_ann_cap,
                mdot_comp=mdot_comp, mdot_inlet_cap=mdot_inlet_cap, excess=excess)


def relief_zone(gas, f, a_per_m=1.0, n=400):
    """Pressure profile ahead of the nose when holes take the excess.

    Pod frame: air arrives at speed v. Holes ahead of the nose bleed it off into
    the other tube, so the flow slows and pressure rises towards the nose. We
    integrate from the nose (flow = what annulus + compressor take) outwards
    until all incoming flow is accounted for. a_per_m = hole area per metre of
    tube (m^2/m). Zone length scales exactly as 1/a_per_m.

    Returns (L, xs, ps): zone length and the pressure profile (x=0 at nose)."""
    P = gas.P
    if f["excess"] <= 0:
        return 0.0, [0.0], [P["p_amb"]]
    m0 = f["mdot_in"] - f["excess"]
    m1 = f["mdot_in"]
    xs, ps = [0.0], []

    def p_at(m):
        Mx = gas.mach_from_flux(m / f["A_t"], f["p0"], f["T0"])
        return gas.static_p(Mx, f["p0"])

    ps.append(p_at(m0))
    x = 0.0
    prev = m0
    for i in range(1, n + 1):
        u = i / n
        m = m0 + (m1 - m0) * (1 - (1 - u) ** 2)   # finer steps near the far end
        mid = (prev + m) / 2
        leak = a_per_m * gas.orifice(p_at(mid), P["p_amb"], f["T0"], P["hole_cd"])
        if leak <= 0:
            break
        x += (m - prev) / leak
        xs.append(x)
        ps.append(p_at(m))
        prev = m
    return x, xs, ps


def interp(x, xs, ys):
    if x <= xs[0]:
        return ys[0]
    if x >= xs[-1]:
        return ys[-1]
    lo, hi = 0, len(xs) - 1
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if xs[mid] <= x:
            lo = mid
        else:
            hi = mid
    t = (x - xs[lo]) / (xs[hi] - xs[lo]) if xs[hi] > xs[lo] else 0
    return ys[lo] + t * (ys[hi] - ys[lo])


def tube_pressure(s, d, gas):
    """Static pressure in a pod's own tube at distance s AHEAD of its nose
    (negative s = beside/behind the pod)."""
    P = gas.P
    L, Lp, Lw = d["zone_L"], P["pod_len"], P["wake_len"]
    if s >= 0:
        if L <= 0 or s >= L:
            return P["p_amb"]
        return interp(s, d["zone_x"], d["zone_p"])
    if s >= -Lp:                                  # beside the pod: annulus
        t = -s / Lp
        return d["p_nose"] + t * (d["p_ann"] - d["p_nose"])
    if s >= -Lp - Lw:                             # wake: recovers to ambient
        t = (-s - Lp) / Lw
        return d["p_ann"] + t * (P["p_amb"] - d["p_ann"])
    return P["p_amb"]


# --------------------------------------------------------------------------
# A FULL DESIGN: speed + tube diameter + compressor flow
# --------------------------------------------------------------------------
def evaluate(gas, v_kmh, tube_d, mdot_comp, passing=True):
    P = gas.P
    v = v_kmh / 3.6
    f = pod_flows(gas, v, tube_d, mdot_comp)
    d = dict(v_kmh=v_kmh, tube_d=tube_d, **f)

    # --- relief zone & hole layout ---
    L1, xs1, ps1 = relief_zone(gas, f, a_per_m=1.0)
    if f["excess"] > 0:
        a_req = L1 / P["zone_max"]                # hole area per metre of tube
        scale = 1 / a_req
        d["zone_L"] = P["zone_max"]
        d["zone_x"] = [x * scale for x in xs1]
        d["zone_p"] = ps1
        d["p_nose"] = ps1[0]
        # largest spacing allowed -> fewest holes
        s = P["zone_max"] / P["holes_per_zone_min"]
        if P["spacing_le_pod_len"]:
            s = min(s, P["pod_len"])
        a_hole_max = area(P["hole_max_frac"] * tube_d)
        if a_req * s > a_hole_max:
            s = a_hole_max / a_req
        d["hole_spacing"] = s
        d["hole_area"] = a_req * s
        d["hole_dia"] = math.sqrt(4 * d["hole_area"] / math.pi)
        d["holes_ok"] = s >= P["hole_min_spacing"]
        d["holes_per_km"] = 1000 / s
        d["hole_area_per_km"] = a_req * 1000
        d["a_req"] = a_req
        d["p_ann"] = gas.static_p(1.0, f["p0"])   # annulus choked
    else:
        d.update(zone_L=0.0, zone_x=[0.0], zone_p=[P["p_amb"]], p_nose=P["p_amb"],
                 hole_spacing=0.0, hole_area=0.0, hole_dia=0.0, holes_ok=True,
                 holes_per_km=0.0, hole_area_per_km=0.0, a_req=0.0)
        m_ann = f["mdot_in"] - f["mdot_comp"]
        M_ann = gas.mach_from_flux(m_ann / f["A_ann"], f["p0"], f["T0"])
        d["p_ann"] = gas.static_p(M_ann, f["p0"])

    # --- compressor ---
    d["comp_kw"] = gas.comp_power_w(f["mdot_comp"], f["T0"]) / 1000
    d["comp_ok"] = d["comp_kw"] <= P["comp_kw_max"] + 1e-9

    # --- rough pressure drag (front pressure minus annulus pressure) ---
    d["drag_n"] = max(0.0, d["p_nose"] - d["p_ann"]) * f["A_p"] + f["mdot_comp"] * 0  # ram/thrust ignored
    # stagnation-point push on nose even when nothing chokes
    d["drag_n"] = max(d["drag_n"], (f["p0"] - d["p_ann"]) * f["A_p"] * 0.5)
    d["drag_kw"] = d["drag_n"] * v / 1000

    # --- trip numbers ---
    acc_d = v * v / (2 * P["accel"])
    cruise_m = max(0.0, P["route_km"] * 1000 - 2 * acc_d)
    d["cruise_s"] = cruise_m / v
    d["trip_min"] = (cruise_m / v + 2 * v / P["accel"]) / 60
    d["comp_kwh_trip"] = d["comp_kw"] * d["cruise_s"] / 3600
    d["drag_kwh_trip"] = d["drag_kw"] * d["cruise_s"] / 3600

    # --- Kantrowitz speed of this tube without any help, and where it's reached ---
    d["v_kantro_kmh"] = kantrowitz_speed(gas, tube_d) * 3.6
    vk = d["v_kantro_kmh"] / 3.6
    d["kantro_dist_km"] = vk * vk / (2 * P["accel"]) / 1000

    # --- bypass loop that would carry ALL the excess (same tube, no interference) ---
    if f["excess"] > 0:
        flux_loop = gas.orifice(d["p_nose"], d["p_ann"], f["T0"], P["loop_cd"])
        d["loop_area"] = f["excess"] / flux_loop
        d["loop_dia"] = math.sqrt(4 * d["loop_area"] / math.pi)
    else:
        d["loop_area"] = d["loop_dia"] = 0.0

    # --- passing interference ---
    if passing:
        d.update(passing_event(gas, d))
        d["spike_ok"] = d["spike_pa"] <= P["spike_max_pa"]
    else:
        d["spike_ok"] = True

    d["feasible"] = d["holes_ok"] and d["comp_ok"] and d["spike_ok"]
    d["cost"] = cost(gas, d)
    return d


def kantrowitz_speed(gas, tube_d):
    """Highest speed at which the bare annulus still swallows all the air."""
    lo, hi = 1.0, gas.a * 0.999
    for _ in range(50):
        mid = (lo + hi) / 2
        f = pod_flows(gas, mid, tube_d, 0.0)
        if f["excess"] > 0:
            hi = mid
        else:
            lo = mid
    return lo


def bare_tube_d(gas, v):
    """Smallest tube where the bare annulus swallows everything at speed v."""
    lo, hi = gas.P["pod_d"] * 1.001, 50.0
    for _ in range(50):
        mid = (lo + hi) / 2
        if pod_flows(gas, v, mid, 0.0)["excess"] > 0:
            lo = mid
        else:
            hi = mid
    return hi


def passing_event(gas, d, n=500):
    """Pod A (tube 1, heading +x) meets pod B (tube 2, heading -x), same design.
    In A's frame B closes at 2v. We compute how much air A's holes actually
    dump while B's pressure field sits on the other side of those holes.
    deficit > 0  -> air piles up in front of A (pressure blip)
    deficit < 0  -> B's low-pressure wake helps A (bonus)"""
    P = gas.P
    out = dict(pass_t=[], pass_relief=[], pass_dp=[], spike_pa=0.0,
               spike_drag_n=0.0, pass_duration_s=0.0, peak_deficit=0.0,
               reserve_kw=0.0)
    if d["zone_L"] <= 0:
        return out
    v = d["v_kmh"] / 3.6
    L = d["zone_L"]
    span = L + P["pod_len"] + P["wake_len"]
    d_start, d_end = L + span + 20, -(span + L)
    nx = 200
    xs = [L * (i + 0.5) / nx for i in range(nx)]
    pA = [tube_pressure(x, d, gas) for x in xs]
    dx = L / nx
    design = sum(gas.orifice(p, P["p_amb"], d["T0"], P["hole_cd"]) for p in pA) * dx * d["a_req"]
    acc, peak_acc, peak_def, t_def = 0.0, 0.0, 0.0, 0.0
    dt = (d_start - d_end) / (n - 1) / (2 * v)
    vol = d["A_t"] * L / 2      # extra air mostly sits in the nearer half of the zone
    p_mid = sum(pA[: nx // 2]) / (nx // 2)
    out["pass_t0"] = d_start / (2 * v)   # moment the two noses are side by side
    for i in range(n):
        dd = d_start - i * (d_start - d_end) / (n - 1)
        actual = 0.0
        for x, pa in zip(xs, pA):
            pb = tube_pressure(dd - x, d, gas)     # B's nose at x=dd, its "ahead" is -x
            actual += gas.orifice(pa, pb, d["T0"], P["hole_cd"])
        actual *= dx * d["a_req"]
        deficit = design - actual
        # piled-up air raises the pressure, which pushes extra air out of the holes
        dp = acc * gas.R * d["T0"] / vol
        drain = d["a_req"] * (L / 2) * (gas.orifice(p_mid + dp, P["p_amb"], d["T0"], P["hole_cd"])
                                        - gas.orifice(p_mid, P["p_amb"], d["T0"], P["hole_cd"]))
        acc = max(0.0, acc + (deficit - drain) * dt)
        peak_acc = max(peak_acc, acc)
        peak_def = max(peak_def, deficit)
        if deficit > 0.02 * design:
            t_def += dt
        out["pass_t"].append(i * dt)
        out["pass_relief"].append(actual / design if design else 1.0)
        out["pass_dp"].append(acc * gas.R * d["T0"] / vol)
    out["spike_pa"] = peak_acc * gas.R * d["T0"] / vol
    out["spike_drag_n"] = out["spike_pa"] * d["A_p"]
    out["pass_duration_s"] = t_def
    out["peak_deficit"] = peak_def
    # extra compressor power that would cancel the blip completely
    out["reserve_kw"] = gas.comp_power_w(peak_def, d["T0"]) / 1000
    return out


def cost(gas, d):
    """Rough whole-route cost in M EUR (tunnel + holes + 'years' of energy)."""
    P = gas.P
    tunnel = 2 * P["route_km"] * P["tunnel_meur_per_km_ref"] * (d["tube_d"] / P["tunnel_d_ref"]) ** P["tunnel_exp"]
    n_holes = d["holes_per_km"] * P["route_km"]
    holes = n_holes * (P["hole_meur_fixed"] + P["hole_meur_per_m2"] * d["hole_area"])
    trips = 2 * P["hours_per_day"] * 3600 / P["headway_s"] * 365 * P["years"]
    kwh = (d["comp_kwh_trip"] + d["drag_kwh_trip"]) * trips
    energy = kwh * P["eur_per_kwh"] / 1e6
    d["cost_tunnel"], d["cost_holes"], d["cost_energy"] = tunnel, holes, energy
    d["n_holes_route"] = n_holes
    return tunnel + holes + energy


# --------------------------------------------------------------------------
# SWEEP & OPTIMISE
# --------------------------------------------------------------------------
def tube_range(P):
    dmin = P["tube_d_min"] or (P["pod_d"] + 2 * P["wall_clearance"])
    n = int(round((P["tube_d_max"] - dmin) / P["tube_d_step"]))
    return [round(dmin + i * P["tube_d_step"], 4) for i in range(n + 1)]


def comp_levels(gas, v_kmh, tube_d):
    P = gas.P
    f = pod_flows(gas, v_kmh / 3.6, tube_d, 1e9)
    mmax = f["mdot_inlet_cap"]
    # also capped by on-board power
    per_kg = gas.comp_power_w(1.0, f["T0"]) / 1000
    mmax = min(mmax, P["comp_kw_max"] / per_kg)
    need = f["mdot_in"] - f["mdot_ann_cap"]
    levels = [mmax * i / (P["comp_steps"] - 1) for i in range(P["comp_steps"])]
    if 0 < need <= mmax:
        levels.append(need)               # exactly enough -> no holes
    return sorted(set(levels))


def sweep(gas):
    P = gas.P
    tubes = tube_range(P)
    results = {}
    for v in P["speeds_kmh"]:
        rows = []
        for D in tubes:
            # 1) holes only, 2) compressor only (if possible), 3) best mix
            holes_only = evaluate(gas, v, D, 0.0, passing=False)
            best = None
            for m in comp_levels(gas, v, D):
                r = evaluate(gas, v, D, m, passing=False)
                if not (r["holes_ok"] and r["comp_ok"]):
                    continue
                if best is None or r["cost"] < best["cost"]:
                    best = r
            if best is not None:
                best = evaluate(gas, v, D, best["mdot_comp"], passing=True)
            # compressor power if it had to do everything alone (ignoring caps)
            f = pod_flows(gas, v / 3.6, D, 0.0)
            need = max(0.0, f["mdot_in"] - f["mdot_ann_cap"])
            comp_alone_kw = gas.comp_power_w(need, f["T0"]) / 1000
            comp_alone_ok = need <= f["mdot_inlet_cap"] and comp_alone_kw <= P["comp_kw_max"]
            rows.append(dict(D=D, holes_only=holes_only, best=best,
                             comp_alone_kw=comp_alone_kw, comp_alone_ok=comp_alone_ok))
        feas = [r["best"] for r in rows if r["best"] and r["best"]["feasible"]]
        opt = min(feas, key=lambda r: r["cost"]) if feas else None
        results[v] = dict(rows=rows, opt=opt)
    return results


# --------------------------------------------------------------------------
# OUTPUT
# --------------------------------------------------------------------------
def describe(d, P):
    L = []
    L.append(f"Design: {d['v_kmh']:.0f} km/h, tube {d['tube_d']:.2f} m "
             f"(blockage {d['A_p']/d['A_t']*100:.0f}%), compressor {d['comp_kw']:.0f} kW")
    L.append(f"  Feasible: {'YES' if d['feasible'] else 'NO'}"
             + ("" if d["holes_ok"] else "  [holes too big / too close]")
             + ("" if d["comp_ok"] else "  [compressor over on-board limit]")
             + ("" if d["spike_ok"] else f"  [passing blip > {P['spike_max_pa']} Pa]"))
    L.append(f"  Air swept by pod: {d['mdot_in']:.2f} kg/s | annulus max {d['mdot_ann_cap']:.2f} | "
             f"compressor {d['mdot_comp']:.2f} (inlet max {d['mdot_inlet_cap']:.2f}) | holes {d['excess']:.2f}")
    L.append(f"  This tube needs no help below {d['v_kantro_kmh']:.0f} km/h "
             f"(reached {d['kantro_dist_km']:.1f} km after leaving a station)")
    if d["excess"] > 0:
        L.append(f"  Relief holes: {d['hole_area_per_km']:.0f} m^2 of hole per km -> "
                 f"one {d['hole_dia']:.2f} m hole every {d['hole_spacing']:.1f} m "
                 f"({d['holes_per_km']:.0f}/km, {d['n_holes_route']:.0f} on route)")
        L.append(f"  Pressure at nose {d['p_nose']:.0f} Pa (ambient {P['p_amb']:.0f}), "
                 f"zone ahead of nose {d['zone_L']:.0f} m")
        L.append(f"  Same job by a bypass loop: {d['loop_area']:.2f} m^2 (~{d['loop_dia']:.2f} m pipe)")
        L.append(f"  Passing another pod: relief disturbed for {d['pass_duration_s']:.2f} s, "
                 f"blip {d['spike_pa']:.1f} Pa (+{d['spike_drag_n']:.0f} N drag); "
                 f"cancelling it fully would need +{d['reserve_kw']:.0f} kW of compressor")
    else:
        L.append("  No relief holes needed at this speed.")
    L.append(f"  Drag ~{d['drag_n']:.0f} N = {d['drag_kw']:.0f} kW | per trip: compressor "
             f"{d['comp_kwh_trip']:.0f} kWh, drag {d['drag_kwh_trip']:.0f} kWh, trip {d['trip_min']:.0f} min")
    L.append(f"  Cost index (M EUR, whole route): tunnel {d['cost_tunnel']:.0f} + holes "
             f"{d['cost_holes']:.0f} + energy {d['cost_energy']:.0f} = {d['cost']:.0f}")
    return "\n".join(L)


COLORS = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]


def make_charts(gas, res, out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    P = gas.P
    plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False,
                         "axes.edgecolor": "#999999", "axes.grid": True, "grid.color": "#e6e6e6",
                         "grid.linewidth": 0.8, "axes.axisbelow": True,
                         "text.color": "#191919", "axes.labelcolor": "#191919",
                         "xtick.color": "#666666", "ytick.color": "#666666"})
    speeds = P["speeds_kmh"]
    files = []

    def label_end(ax, x, y, text, c):
        ax.annotate(text, (x, y), xytext=(4, 0), textcoords="offset points",
                    va="center", fontsize=9, color="#191919")

    # 1 hole area per km vs tube diameter (holes only)
    fig, ax = plt.subplots(figsize=(8, 4.8))
    for i, v in enumerate(speeds):
        xs = [r["D"] for r in res[v]["rows"]]
        ys = [r["holes_only"]["hole_area_per_km"] for r in res[v]["rows"]]
        ax.plot(xs, ys, color=COLORS[i], lw=2, label=f"{v} km/h")
    ax.set_xlabel("Tube inner diameter (m)")
    ax.set_ylabel("Relief-hole area needed (m² per km of tube)")
    ax.set_title(f"Holes only, no compressor: hole area to keep the pressure zone ≤ {P['zone_max']:.0f} m",
                 loc="left", fontsize=11)
    ax.legend(frameon=False)
    ax.set_ylim(bottom=0)
    fig.tight_layout()
    fn = os.path.join(out, "1_hole_area_vs_tube.png"); fig.savefig(fn, dpi=140); plt.close(fig); files.append(fn)

    # 2 compressor alone vs tube diameter
    fig, ax = plt.subplots(figsize=(8, 4.8))
    for i, v in enumerate(speeds):
        xs = [r["D"] for r in res[v]["rows"]]
        ys = [r["comp_alone_kw"] for r in res[v]["rows"]]
        ok = [r["comp_alone_ok"] for r in res[v]["rows"]]
        ax.plot(xs, ys, color=COLORS[i], lw=1.2, ls=(0, (3, 3)))
        ax.plot([x if o else None for x, o in zip(xs, ok)],
                [y if o else float("nan") for y, o in zip(ys, ok)], color=COLORS[i], lw=2.4,
                label=f"{v} km/h")
    ax.axhline(P["comp_kw_max"], color="#666666", lw=1)
    ax.text(tube_range(P)[-1], P["comp_kw_max"], f"on-board limit {P['comp_kw_max']:.0f} kW",
            ha="right", va="bottom", fontsize=9, color="#666666")
    ax.set_xlabel("Tube inner diameter (m)")
    ax.set_ylabel("Compressor power (kW)")
    ax.set_title("Compressor only, no holes: power needed (solid = possible, dashed = inlet too small or over limit)",
                 loc="left", fontsize=10)
    ax.set_ylim(0, P["comp_kw_max"] * 1.2)
    ax.legend(frameon=False)
    fig.tight_layout()
    fn = os.path.join(out, "2_compressor_alone_vs_tube.png"); fig.savefig(fn, dpi=140); plt.close(fig); files.append(fn)

    # 3 tube diameter needed vs speed: bare tube vs holes + compressor
    fig, ax = plt.subplots(figsize=(8, 4.8))
    vs = list(range(int(min(speeds)), int(max(speeds)) + 1, 10))
    bare = [bare_tube_d(gas, v / 3.6) for v in vs]
    ax.plot(vs, bare, color=COLORS[0], lw=2, label="Bare tube (Kantrowitz limit, no help)")
    ok = [(v, res[v]["opt"]["tube_d"]) for v in speeds if res[v]["opt"]]
    ax.plot([o[0] for o in ok], [o[1] for o in ok], color=COLORS[1], lw=2, marker="o", ms=8,
            mec="white", mew=2, label="With relief holes + nose compressor")
    for v, D in ok:
        ax.annotate(f"{D:.1f} m", (v, D), xytext=(0, -16), textcoords="offset points",
                    ha="center", fontsize=9)
    ax.set_xlabel("Cruise speed (km/h)")
    ax.set_ylabel("Tube inner diameter (m)")
    ax.set_title(f"Smallest tube for a {P['pod_d']} m pod", loc="left", fontsize=11)
    ax.set_ylim(0, max(bare) * 1.1)
    ax.legend(frameon=False, loc="upper left")
    fig.tight_layout()
    fn = os.path.join(out, "3_tube_size_vs_speed.png"); fig.savefig(fn, dpi=140); plt.close(fig); files.append(fn)

    # 4 passing event for each speed's optimum (two panels, same time axis)
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(8, 6), sharex=True)
    for i, v in enumerate(speeds):
        o = res[v]["opt"]
        if not o or not o.get("pass_t"):
            continue
        t = o["pass_t"]
        tc = o["pass_t0"]
        a1.plot([x - tc for x in t], [y * 100 for y in o["pass_relief"]], color=COLORS[i], lw=2, label=f"{v} km/h")
        a2.plot([x - tc for x in t], o["pass_dp"], color=COLORS[i], lw=2, label=f"{v} km/h")
    a1.axhline(100, color="#666666", lw=1)
    a1.set_ylabel("Hole relief vs normal (%)")
    a1.set_title("Two pods passing in opposite tubes (recommended design at each speed)", loc="left", fontsize=11)
    a1.legend(frameon=False, ncol=3, loc="lower left")
    a2.set_ylabel("Extra pressure at nose (Pa)")
    a2.set_xlabel("Time from the moment the two noses are side by side (s)")
    fig.tight_layout()
    fn = os.path.join(out, "4_passing_interference.png"); fig.savefig(fn, dpi=140); plt.close(fig); files.append(fn)
    return files


def save_results(res, out, P):
    keys = ["v_kmh", "tube_d", "feasible", "comp_kw", "mdot_comp", "excess", "hole_area_per_km",
            "hole_dia", "hole_spacing", "holes_per_km", "p_nose", "drag_n", "drag_kw",
            "loop_dia", "spike_pa", "pass_duration_s", "reserve_kw", "v_kantro_kmh",
            "kantro_dist_km", "comp_kwh_trip", "drag_kwh_trip", "trip_min",
            "cost_tunnel", "cost_holes", "cost_energy", "cost"]
    fn = os.path.join(out, "results.csv")
    with open(fn, "w") as fh:
        fh.write(",".join(keys) + "\n")
        for v in res:
            for r in res[v]["rows"]:
                b = r["best"]
                if b is None:
                    continue
                fh.write(",".join(f"{b[k]:.4g}" if isinstance(b[k], float) else str(b[k]) for k in keys) + "\n")
    return fn


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", help="JSON file overriding PARAMS")
    ap.add_argument("--speed", type=float, help="km/h: check a single design")
    ap.add_argument("--tube-d", type=float, help="m: tube inner diameter for single design")
    ap.add_argument("--comp-kw", type=float, default=0.0, help="kW of compressor for single design")
    ap.add_argument("--no-charts", action="store_true")
    ap.add_argument("--dump-config", action="store_true")
    a = ap.parse_args()

    P = dict(PARAMS)
    if a.config:
        with open(a.config) as fh:
            user = json.load(fh)
        unknown = set(user) - set(P)
        if unknown:
            sys.exit(f"Unknown parameter(s) in config: {', '.join(sorted(unknown))}")
        P.update(user)
    if a.dump_config:
        print(json.dumps(P, indent=2)); return
    gas = Gas(P)
    out = P["out_dir"] or os.path.dirname(os.path.abspath(__file__))
    os.makedirs(out, exist_ok=True)

    if a.speed:
        if not a.tube_d:
            sys.exit("--speed needs --tube-d too")
        f = pod_flows(gas, a.speed / 3.6, a.tube_d, 0)
        mdot = a.comp_kw * 1000 / gas.comp_power_w(1.0, f["T0"])
        print(describe(evaluate(gas, a.speed, a.tube_d, mdot), P))
        return

    res = sweep(gas)
    print(f"Speed of sound in tube: {gas.a:.0f} m/s\n")
    for v in P["speeds_kmh"]:
        o = res[v]["opt"]
        print(f"=== {v} km/h: best workable combo ===")
        print(describe(o, P) if o else "  nothing workable with these limits")
        print()
    print("Results table:", save_results(res, out, P))
    if not a.no_charts:
        try:
            for fn in make_charts(gas, res, out):
                print("Chart:", fn)
        except ImportError:
            print("(matplotlib not installed: skipped charts)")


if __name__ == "__main__":
    main()
