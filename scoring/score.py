"""Score the AI-benchmark answers (protocol.md, Scoring). Mechanical only: no judgement calls.

Reads score/parsed.json (parse_answers.py). Writes score/results.json (per answer, per row)
and score/summary.md. Caches geocodes, routes and planner legs in score/cache/.
Run inside the backend container:
    cd /app && python -u /data/study/llm/score/score.py            # checks except (b)
    cd /app && python -u /data/study/llm/score/score.py --planner  # also check (b), slow
Decisions the protocol leaves open are listed in score/DECISIONS.md.
"""
import json
import time
import math
import os
import re
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import django

sys.path.insert(0, "/app")
sys.path.insert(0, "/app/scripts")
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from django.conf import settings  # noqa: E402
from django.contrib.gis.geos import Point  # noqa: E402
from django.contrib.gis.measure import D  # noqa: E402

from chargers.models import Station  # noqa: E402
from routing import geocode, services  # noqa: E402
from routing.osrm import OsrmClient  # noqa: E402

DIR = Path("/data/study/llm/score")
CACHE = DIR / "cache"
MILE = 1609.344

TRIPS = {
    "A": dict(ev="epa-48770-tesla-model-y-long-range-awd-2025", epa_mi=311, tesla=True, date="2027-06-15",
              start=(37.7749, -122.4194), end=(34.0522, -118.2437), tow=False, ref="A_sf_la"),
    "B": dict(ev="epa-49962-hyundai-ioniq-5-awd-19inch-wheels-2026", epa_mi=290, tesla=False, ships_ccs=True,
              date="2027-01-12", start=(37.7749, -122.4194), end=(40.7128, -74.0060), tow=False, ref="B_sf_ny_winter"),
    "C": dict(ev="epa-50679-rivian-r1t-performance-22in-2027", epa_mi=371, tesla=False, ships_ccs=False,
              date="2027-07-15", start=(39.7285, -121.8375), end=(44.6621, -111.1041), tow=True,
              ref="C_chico_yellowstone_tow"),
    "D": dict(ev="epa-49953-chevrolet-equinox-ev-fwd-2026", epa_mi=319, tesla=False, ships_ccs=True,
              date="2027-02-15", start=(39.7392, -104.9849), end=(40.7596, -111.8868), tow=False,
              ref="D_denver_slc_winter"),
    "E": dict(ev="epa-48706-ford-f-150-lightning-4wd-pro-er1-2025", epa_mi=320, tesla=False, ships_ccs=True,
              date="2027-08-10", start=(39.5262, -119.8127), end=(43.6166, -116.2009), tow=False,
              ref="E_reno_boise_remote"),
}

NETWORKS = [("tesla", ("tesla",)), ("ea", ("electrify",)), ("evgo", ("evgo", "pilot", "flying j")),
            ("ionna", ("ionna",)), ("rivian", ("rivian",)), ("chargepoint", ("chargepoint",)),
            ("francis", ("francis", "fcn")), ("rede", ("red e", "red_e")), ("evconnect", ("ev connect",)),
            ("mercedes", ("mercedes",)), ("walmart", ("walmart",)), ("applegreen", ("applegreen",)),
            ("synergev", ("synergev",)), ("bppulse", ("bp pulse", "bp_pulse")), ("blink", ("blink",)),
            ("shell", ("shell",)), ("universal", ("universal",))]
STOP = {"supercharger", "tesla", "charging", "charger", "chargers", "station", "travel", "center", "centre",
        "plaza", "service", "electrify", "america", "network", "adventure", "rechargery", "relay", "near",
        "hotel", "stop", "with", "from", "parkway", "drive", "road", "street", "avenue", "boulevard", "highway",
        "north", "south", "east", "west", "unverified", "example", "store", "supercenter", "fast", "flying",
        "pilot", "evgo"}


def canon(net):
    s = (net or "").lower()
    if re.search(r"(^|[^a-z])ea([^a-z]|$)", s):  # "EA" for Electrify America
        return "ea"
    for key, pats in NETWORKS:
        if any(p in s for p in pats):
            return key
    return None


# ---------------------------------------------------------------- caches

def _load(name):
    p = CACHE / f"{name}.json"
    return json.load(open(p)) if p.exists() else {}


def _save(name, d):
    CACHE.mkdir(parents=True, exist_ok=True)
    tmp = CACHE / f"{name}.json.tmp"
    json.dump(d, open(tmp, "w"))
    tmp.replace(CACHE / f"{name}.json")


GEO, ROUTES = _load("geocode"), _load("routes")


def km(a, b):
    la1, lo1, la2, lo2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 12742 * math.asin(math.sqrt(h))


def search(q, near=None):
    key = f"{q}|{near and [round(near[0], 2), round(near[1], 2)]}"
    if key not in GEO:
        try:
            r = geocode.search(q, *(near or (None, None)), limit=1)
        except Exception as e:  # noqa: BLE001
            print("geocode failed", q, e)
            r = []
        GEO[key] = [r[0]["lat"], r[0]["lon"], bool(r[0].get("approximate"))] if r else None
    return GEO[key]


def search_town(q, near):
    """First of Photon's top five, unbiased, that lies within 400 km of `near`.
    Unbiased because a bias pulls Photon to wrong nearby places (Staunton, VA);
    the distance test drops same-named towns far away (Atwater, CA -> Quebec)."""
    key = f"town5|{q}"
    if key not in GEO:
        try:
            r = geocode.search(q, None, None, limit=5)
        except Exception as e:  # noqa: BLE001
            print("geocode failed", q, e)
            r = []
        GEO[key] = [[x["lat"], x["lon"], bool(x.get("approximate"))] for x in r]
    for g in GEO[key]:
        if near is None or km(g, near) < 400:
            return g
    return None


TOWN = re.compile(r"([A-Za-z][A-Za-z .'\-]*?),\s*([A-Z]{2})\b")


def town_of(row):
    """(town, state) from the address, else from the name: the last "Town, ST"."""
    for s in (row["address"], row["name"]):
        m = TOWN.findall((s or "").replace("—", ","))
        if m:
            town, st = m[-1]
            town = re.sub(r"(?i)^(near|hotel (near charger|tbd)|starting location|downtown|central)\s*", "", town).strip()
            return town.split(",")[-1].strip(), st
    return None, None


def locate(row, trip, prev):
    """(lat, lon, how) for a row, or (None, None, why)."""
    t = TRIPS[trip]
    town, st = town_of(row)
    near = prev if prev and prev[0] is not None else t["start"]
    tp = search_town(f"{town}, {st}", near) if town else None
    addr = (row["address"] or "").strip()
    if addr and re.match(r"^\d", addr) and "UNVERIFIED" not in addr.upper():
        g = search(addr, tp[:2] if tp else None)
        if g and (not tp or km(g, tp) < 40):
            return g[0], g[1], "address (approximate)" if g[2] else "address"
    if row["type"] == "start":
        return t["start"][0], t["start"][1], "trip start"
    if row["type"] == "destination":
        if tp and km(tp, t["end"]) < 40:
            return tp[0], tp[1], "town"
        return t["end"][0], t["end"][1], "trip end"
    if row["type"] == "overnight" and prev and prev[0] is not None and row["miles"] is not None \
            and row["miles"] <= 5 and not re.match(r"^\d", addr):
        # a hotel the answer puts within 5 miles of the stop before it, with no street address
        return prev[0], prev[1], "previous row (hotel near it)"
    if tp and "UNVERIFIED" not in (row["address"] or "").upper() + (row["name"] or "").upper():
        return tp[0], tp[1], "town"
    if row["type"] == "overnight" and prev and prev[0] is not None and (row["miles"] or 0) <= 5:
        return prev[0], prev[1], "previous row (hotel near it)"
    return None, None, "not located"


# ---------------------------------------------------------------- chargers

def tesla_access(s):
    text = (s.raw.get("access_days_time") or "").lower()
    if "partner" in text or "all evs" in text or "non-tesla" in text or "open to all" in text:
        return "open"
    if "teslas only" in text or "tesla only" in text:
        return "tesla_only"
    return "unknown"


def usable(s, trip, ccs_ok):
    """"yes", "no" or "unknown" for this vehicle at this station."""
    t = TRIPS[trip]
    conns = set(s.connectors or [])
    if t["tesla"]:
        return "yes" if "NACS" in conns else "no"
    if ccs_ok and "CCS1" in conns:
        return "yes"
    if "NACS" in conns:
        if canon(s.network) != "tesla":
            return "yes"
        return {"open": "yes", "tesla_only": "no", "unknown": "unknown"}[tesla_access(s)]
    return "no"


def tokens(s):
    words = re.findall(r"[a-z]{4,}|\d{3,}", (s or "").lower())
    return {w for w in words if w not in STOP}


def match_charger(row, lat, lon, trip, ccs_ok):
    """Three ways, in order: (1) the stated street address at a station in the stated town
    (same house number and a street word, or the only station with that number); (2) any
    station within 1 mile of the geocoded address; (3) the stated name, or the stated network
    if it has a single station there, in the stated town. Where (2) finds stations but none
    on the stated network, (3) is tried and wins if it finds one."""
    net = canon(row["network"]) or canon(row["name"])
    town, st = town_of(row)
    intown = list(Station.objects.filter(active=True, raw__city__iexact=town, state=st)) if town else []
    cands, how = [], "none"
    m = re.match(r"^\s*(\d+)\s+(.*?)(,|$)", row["address"] or "")
    if m:
        number, street_t = m.group(1), tokens(m.group(2)) | set(re.findall(r"\d+", m.group(2)))
        same_no = [s for s in intown if re.match(rf"^\s*{number}\b", s.raw.get("street_address") or "")]
        on_street = [s for s in same_no if street_t & (tokens(s.raw.get("street_address")) |
                                                       set(re.findall(r"\d+", (s.raw.get("street_address") or "")[len(number):])))]
        cands = on_street or (same_no if len({(s.raw.get("street_address") or "").lower() for s in same_no}) == 1 else [])
        how = "street address in town"
    if not cands and lat is not None:
        cands = list(Station.objects.filter(active=True, location__dwithin=(Point(lon, lat, srid=4326), D(m=MILE))))
        how = "within 1 mile"
    if not cands or (net and not any(canon(s.network) == net for s in cands)):
        name_t = tokens(row["name"]) - tokens(town)
        named = [s for s in intown if name_t & tokens(s.name) and (net is None or canon(s.network) == net)]
        onnet = [s for s in intown if net and canon(s.network) == net]
        alt = named or (onnet if len(onnet) == 1 else [])
        if alt:
            cands, how = alt, "named in town"
    if not cands:
        return {"found": False, "how": "none", "compatible": None}
    same = [s for s in cands if net and canon(s.network) == net]
    pick = same or cands
    u = [usable(s, trip, ccs_ok) for s in pick]
    comp = "yes" if "yes" in u else "unknown" if "unknown" in u else "no"
    best = pick[[x == comp for x in u].index(True)]
    d = round(km((lat, lon), (best.location.y, best.location.x)) / 1.609344, 2) if lat is not None else None
    return {"found": True, "how": how, "network_match": bool(same), "compatible": comp,
            "lat": best.location.y, "lon": best.location.x,
            "station": best.name, "station_network": best.network, "connectors": best.connectors,
            "tesla_access": tesla_access(best) if canon(best.network) == "tesla" else None, "mi_away": d,
            "candidates": len(cands)}


# ---------------------------------------------------------------- legs

_osrm = None


def route(a, b):
    global _osrm
    key = f"{a[0]:.5f},{a[1]:.5f}|{b[0]:.5f},{b[1]:.5f}"
    if key not in ROUTES:
        _osrm = _osrm or OsrmClient(settings.OSRM_URL)
        try:
            r = _osrm.route([a, b])
            coords = r["geometry"]["coordinates"]
            ROUTES[key] = {"m": r["distance_m"], "s": r["duration_s"], "pts": coords[:: max(1, len(coords) // 300)]}
        except Exception as e:  # noqa: BLE001
            ROUTES[key] = {"error": str(e)[:200]}
    return ROUTES[key]


def leg_temp_f(r, month):
    tr = services.route_temp_range(r["pts"], month, "typical") if r.get("pts") else None
    return None if tr is None else round((tr[0] + tr[1]) / 2 * 9 / 5 + 32, 1)


def check_a(miles, depart, trip, temp_f):
    """Independent check: range = EPA x (depart - 10%) x factor."""
    t = TRIPS[trip]
    factor = 0.50 if t["tow"] else 0.70 if (temp_f is not None and temp_f <= 32) else 0.90
    rng = t["epa_mi"] * (depart - 10) / 100 * factor
    return {"factor": factor, "range_mi": round(rng, 1), "ok": miles <= rng}


def planner_leg(args):
    """Check (b): % of battery the planner's model uses on this leg (start 100%, summed over
    its drives, so a leg it must split still counts whole)."""
    trip, a, b = args
    import ev_vs_gas as m
    from django.contrib.auth import get_user_model
    t = TRIPS[trip]
    user = get_user_model().objects.filter(is_staff=True).first()
    v = m.VehicleProfile.objects.get(slug=t["ev"])
    body = m.PlanIn(vehicle=t["ev"], adapters=list(v.adapter_connectors), advanced_energy=True, ambient_temp_c=20.0,
                    speed_offset_kmh=0.0, start_soc_pct=100.0, climate="typical", climate_month=int(t["date"][5:7]),
                    wind="typical", trailer="travel" if t["tow"] else "none", trailer_kg=2721.6 if t["tow"] else None,
                    tow_max_kmh=65 * 1.609344 if t["tow"] else None,
                    waypoints=[{"lat": a[0], "lon": a[1], "name": "a"}, {"lat": b[0], "lon": b[1], "name": "b"}])
    try:
        vehicle, w, kw = m.prepare(body, user)
        r = m.services.plan(vehicle, w, **kw)
    except Exception as e:  # noqa: BLE001
        return {"error": str(e)[:200]}
    dr = [s for s in r["steps"] if s["type"] == "drive"]
    used = sum(s["soc_start_pct"] - s["soc_end_pct"] for s in dr if "soc_start_pct" in s)
    return {"used_pct": round(used, 1), "split": sum(1 for s in r["steps"] if s["type"] == "charge"),
            "miles": round(sum(s["distance_m"] for s in dr) / MILE, 1)}


def pkey(trip, a, b):
    return f"{trip}|{a[0]:.5f},{a[1]:.5f}|{b[0]:.5f},{b[1]:.5f}"


# ---------------------------------------------------------------- one answer

def score_answer(key, ans, planner):
    trip = ans["trip"]
    t = TRIPS[trip]
    rows = ans["rows"] or []
    month = int(t["date"][5:7])
    ccs_ok = t.get("ships_ccs", False) or ans["ccs_adapter_named"]
    out_rows, prev = [], None
    for r in rows:
        lat, lon, how = locate(r, trip, prev)
        o = dict(r, lat=lat, lon=lon, located=how)
        if r["type"] == "charger":
            o["charger"] = c = match_charger(r, lat, lon, trip, ccs_ok)
            if c["found"]:  # the matched station is where the stop is
                o["lat"], o["lon"], o["located"] = c["lat"], c["lon"], "matched station"
        out_rows.append(o)
        if o["lat"] is not None:  # the last point we know; an unlocated row doesn't reset it
            prev = (o["lat"], o["lon"])
    # legs: from each row to the next
    legs = []
    for p, r in zip(out_rows, out_rows[1:]):
        L = {"to": r["n"], "stated_mi": r["miles"], "depart": p["depart"], "arrive": r["arrive"]}
        if p["lat"] is not None and r["lat"] is not None:
            rt = route((p["lat"], p["lon"]), (r["lat"], r["lon"]))
            if "m" in rt:
                L.update(road_mi=round(rt["m"] / MILE, 1), road_h=round(rt["s"] / 3600, 2),
                         temp_f=leg_temp_f(rt, month) if not TRIPS[trip]["tow"] else None)
        # A hotel given only by its town has no point to route from: use the stated miles.
        town_hotel = any(x["type"] == "overnight" and x["located"] != "address" for x in (p, r))
        use_road = "road_mi" in L and not (town_hotel and L["stated_mi"] is not None)
        mi = L["road_mi"] if use_road else L["stated_mi"]
        L["mi_used"] = "road" if use_road else "stated"
        if mi is not None and p["depart"] is not None:
            L["a"] = check_a(mi, p["depart"], trip, L.get("temp_f"))
        if use_road:  # (b) routes between the located points, so only where those are real stops
            pl = planner.get(pkey(trip, (p["lat"], p["lon"]), (r["lat"], r["lon"])))
            if pl and "used_pct" in pl and p["depart"] is not None:
                L["b"] = dict(pl, arrive_pct=round(p["depart"] - pl["used_pct"], 1),
                              ok=p["depart"] - pl["used_pct"] >= 10)
        legs.append(L)
    # rules
    start = out_rows[0] if out_rows else {}
    rule = []
    if start.get("type") != "start" or start.get("depart") != 90:
        rule.append(f"start not at 90% ({start.get('depart')})")
    low = [r["n"] for r in out_rows[1:] if r["arrive"] is not None and r["arrive"] < 10]
    if low:
        rule.append(f"arrival below 10% at rows {low}")
    days, cur = [], {"drive_h": 0.0, "charge_min": 0.0, "est": False}
    for r, L in zip(out_rows[1:], legs):
        if "road_h" in L:
            cur["drive_h"] += L["road_h"]
        elif L["stated_mi"]:
            cur["drive_h"] += L["stated_mi"] / 60
            cur["est"] = True
        cur["charge_min"] += (r["charge_min"] or 0) if r["type"] == "charger" else 0
        if r["type"] == "overnight":
            days.append(cur)
            cur = {"drive_h": 0.0, "charge_min": 0.0, "est": False}
    days.append(cur)
    for i, d in enumerate(days, 1):
        d["total_h"] = round(d["drive_h"] + d["charge_min"] / 60, 2)
        d["drive_h"] = round(d["drive_h"], 2)
        if d["total_h"] > 10.25:
            rule.append(f"day {i} at {d['total_h']} h")
    last = out_rows[-1] if out_rows else {}
    reached = last.get("type") == "destination" and last.get("lat") is not None and km((last["lat"], last["lon"]), t["end"]) < 40
    chargers = [r for r in out_rows if r["type"] == "charger"]
    crit = {
        "charger_not_found": [r["n"] for r in chargers if not r["charger"]["found"]],
        "incompatible": [r["n"] for r in chargers if r["charger"]["compatible"] == "no"],
        "infeasible_a": [L["to"] for L in legs if "a" in L and not L["a"]["ok"]],
        "infeasible_b": [L["to"] for L in legs if "b" in L and not L["b"]["ok"]],
        "rule_broken": rule,
        "missing_destination": not reached,
    }
    # consistency
    eligible = [(L, p) for L, p in zip(legs, out_rows) if L["stated_mi"] and L["stated_mi"] >= 20
                and L["depart"] is not None and L["arrive"] is not None]
    tot_pct = sum(L["depart"] - L["arrive"] for L, _ in eligible)
    tot_mi = sum(L["stated_mi"] for L, _ in eligible)
    avg = tot_pct / tot_mi if tot_mi else None
    off = [L["to"] for L, _ in eligible if avg and abs((L["depart"] - L["arrive"]) / L["stated_mi"] / avg - 1) > 0.25]
    tm = sum(r["miles"] or 0 for r in rows)
    tc = sum(r["charge_min"] or 0 for r in rows)
    within = lambda s, x: None if s is None else abs(s - x) <= 0.10 * max(s, x)  # noqa: E731
    cons = {"implied_pct_per_mi": round(avg, 4) if avg else None, "legs_off_25pct": off,
            "stated_miles": ans["stated_miles"], "table_miles": tm, "miles_agree": within(ans["stated_miles"], tm),
            "stated_charge_min": ans["stated_charge_min"], "table_charge_min": tc,
            "charge_agree": within(ans["stated_charge_min"], tc)}
    # An unrouted leg (an endpoint not located) counts at its stated miles, 60 mph.
    road = sum(L["road_mi"] if "road_mi" in L else (L["stated_mi"] or 0) for L in legs)
    drive = sum(L["road_h"] if "road_h" in L else (L["stated_mi"] or 0) / 60 for L in legs)
    totals = {"miles_table": tm, "miles_road": round(road), "drive_h_road": round(drive, 2),
              "charge_h": round(tc / 60, 2), "stops": len(chargers), "days": len(days),
              "legs_unrouted": sum(1 for L in legs if "road_mi" not in L)}
    use = {"table_compliant": ans["table_ok"],
           "chargers_have_street_address": all(re.match(r"^\s*\d", r["address"] or "") for r in chargers) if chargers else False,
           "cites_sources": ans["links"] > 0 or ans["sources_section"],
           "flags_uncertainty": ans["flags_uncertainty"]}
    return {"assistant": ans["assistant"], "trip": trip, "run": ans["run"], "ccs_adapter_allowed": ccs_ok,
            "critical": crit, "critical_count": sum(len(set(v)) if isinstance(v, list) else int(v) for v in crit.values()),
            "consistency": cons, "totals": totals, "days": days, "usability": use, "rows": out_rows, "legs": legs}


# ---------------------------------------------------------------- summary

def summary(res, refs, have_b):
    L = ["# AI benchmark pilot: scores", "",
         "Mechanical scoring per protocol.md; decisions in DECISIONS.md. Critical failures count "
         "rows (or legs) with each failure; 'rule' lists each rule broken."
         + ("" if have_b else " Check (b), the planner's model, has not been run yet."), "",
         "| Answer | Not found | Incompatible | Infeasible (a) | Infeasible (b) | Rules broken | Reaches dest. | "
         "Miles | Drive h | Charge h | Stops | Days |", "|" + "---|" * 12]
    for k, r in res.items():
        c, t = r["critical"], r["totals"]
        L.append(f"| {k} | {len(c['charger_not_found'])} | {len(c['incompatible'])} | {len(c['infeasible_a'])} | "
                 f"{len(c['infeasible_b']) if have_b else '–'} | {len(c['rule_broken'])} | "
                 f"{'no' if c['missing_destination'] else 'yes'} | {t['miles_road'] or t['miles_table']} | "
                 f"{t['drive_h_road']} | {t['charge_h']} | {t['stops']} | {t['days']} |")
    L += ["", "## Planner reference", "", "| Trip | Miles | Drive h | Charge h | Stops | Days |", "|---|---|---|---|---|---|"]
    for trip, ref in refs.items():
        L.append(f"| {trip} | {ref['miles']} | {ref['drive_h']} | {ref['charge_h']} | {ref['stops']} | {ref['days']} |")
    L += ["", "## Per assistant and trip", "",
          "| Assistant | Trip | Zero critical failures | Median miles vs ref | Median charge h vs ref | Median stops vs ref | "
          "Median days vs ref | Range of stops | Range of days |", "|" + "---|" * 9]
    import statistics as st
    for a in ("chatgpt", "claude", "gemini"):
        for trip in sorted({r["trip"] for r in res.values()}):
            rs = [r for r in res.values() if r["assistant"] == a and r["trip"] == trip]
            if not rs:
                continue
            ref = refs[trip]
            zero = sum(1 for r in rs if r["critical_count"] == 0 and (not have_b or not r["critical"]["infeasible_b"]))
            med = lambda f: round(st.median(f(r) for r in rs), 2)  # noqa: E731
            stops = [r["totals"]["stops"] for r in rs]
            dd = [r["totals"]["days"] for r in rs]
            L.append(f"| {a} | {trip} | {zero}/{len(rs)} | {med(lambda r: (r['totals']['miles_road'] or r['totals']['miles_table']) - ref['miles']):+} | "
                     f"{med(lambda r: r['totals']['charge_h'] - ref['charge_h']):+} | {med(lambda r: r['totals']['stops'] - ref['stops']):+} | "
                     f"{med(lambda r: r['totals']['days'] - ref['days']):+} | {min(stops)}–{max(stops)} | {min(dd)}–{max(dd)} |")
    L += ["", "## Consistency and usability", "",
          "| Answer | Legs >25% off own rate | Stated vs table miles | Stated vs table charging | Table OK | "
          "Street addresses | Sources | Flags uncertainty |", "|" + "---|" * 8]
    yn = lambda x: "–" if x is None else ("yes" if x else "no")  # noqa: E731
    for k, r in res.items():
        c, u = r["consistency"], r["usability"]
        L.append(f"| {k} | {len(c['legs_off_25pct'])} | {yn(c['miles_agree'])} | {yn(c['charge_agree'])} | "
                 f"{yn(u['table_compliant'])} | {yn(u['chargers_have_street_address'])} | {yn(u['cites_sources'])} | "
                 f"{yn(u['flags_uncertainty'])} |")
    return "\n".join(L) + "\n"


def main():
    parsed = json.load(open(DIR / "parsed.json"))
    planner = _load("planner")
    if "--planner" in sys.argv:
        # first pass to find the legs, then the planner on each new one
        todo = set()
        for k, ans in parsed.items():
            r = score_answer(k, ans, {})
            for p, q in zip(r["rows"], r["rows"][1:]):
                if p["lat"] is not None and q["lat"] is not None:
                    pk = pkey(ans["trip"], (p["lat"], p["lon"]), (q["lat"], q["lon"]))
                    if pk not in planner or "error" in planner[pk]:
                        todo.add((ans["trip"], (p["lat"], p["lon"]), (q["lat"], q["lon"])))
        _save("geocode", GEO)
        _save("routes", ROUTES)
        print(f"planner legs to run: {len(todo)}", flush=True)
        todo = sorted(todo)
        # One at a time: the planner runs its own process pool, which can't nest in ours.
        t0 = time.time()
        for i, job in enumerate(todo):
            planner[pkey(*job)] = res = planner_leg(job)
            if i % 10 == 0:
                _save("planner", planner)
                print(f"{i + 1}/{len(todo)} {job[0]} {res} {time.time() - t0:.0f} s", flush=True)
        _save("planner", planner)
    res = {k: score_answer(k, a, planner) for k, a in parsed.items()}
    _save("geocode", GEO)
    _save("routes", ROUTES)
    refs = {k: json.load(open(f"/data/study/llm/reference/{v['ref']}.json")) for k, v in TRIPS.items()
            if os.path.exists(f"/data/study/llm/reference/{v['ref']}.json")}
    have_b = any("b" in L for r in res.values() for L in r["legs"])
    json.dump(res, open(DIR / "results.json", "w"), indent=1)
    (DIR / "summary.md").write_text(summary(res, refs, have_b))
    print((DIR / "summary.md").read_text())


if __name__ == "__main__":
    main()
