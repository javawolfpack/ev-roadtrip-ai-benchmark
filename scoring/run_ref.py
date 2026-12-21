"""Planner reference plans for the AI benchmark pilot (protocol.md): same rules as the prompts.
Output /data/study/llm/reference/<trip>.json."""
import json, sys, time
sys.path.insert(0, "/app/scripts"); sys.path.insert(0, "/data/study/parks")
import ev_vs_gas as m
from parks_run import days

TRIPS = {
    "A_sf_la": dict(ev="epa-48770-tesla-model-y-long-range-awd-2025", date="2027-06-15",
                    pts=[("San Francisco, CA", 37.7749, -122.4194), ("Los Angeles, CA", 34.0522, -118.2437)]),
    "B_sf_ny_winter": dict(ev="epa-49962-hyundai-ioniq-5-awd-19inch-wheels-2026", date="2027-01-12",
                           pts=[("San Francisco, CA", 37.7749, -122.4194), ("New York, NY", 40.7128, -74.0060)]),
    "C_chico_yellowstone_tow": dict(ev="epa-50679-rivian-r1t-performance-22in-2027", date="2027-07-15", tow=True,
                                    pts=[("Chico, CA", 39.7285, -121.8375), ("West Yellowstone, MT", 44.6621, -111.1041)]),
    # Added 2026-12-20 for the expanded study (protocol.md change log).
    "D_denver_slc_winter": dict(ev="epa-49953-chevrolet-equinox-ev-fwd-2026", date="2027-02-15",
                                pts=[("Denver, CO", 39.7392, -104.9849), ("Salt Lake City, UT", 40.7596, -111.8868)]),
    "E_reno_boise_remote": dict(ev="epa-48706-ford-f-150-lightning-4wd-pro-er1-2025", date="2027-08-10",
                                pts=[("Reno, NV", 39.5262, -119.8127), ("Boise, ID", 43.6166, -116.2009)]),
}
ONLY = [x for x in __import__("os").environ.get("ONLY", "").split(",") if x]


def main():
    from django.contrib.auth import get_user_model
    user = get_user_model().objects.filter(is_staff=True).first()
    for k, t in TRIPS.items():
        if ONLY and k not in ONLY:
            continue
        v = m.VehicleProfile.objects.get(slug=t["ev"])
        tow = t.get("tow")
        body = m.PlanIn(vehicle=t["ev"], adapters=list(v.adapter_connectors), advanced_energy=True, ambient_temp_c=20.0,
                        speed_offset_kmh=0.0, start_soc_pct=90.0, climate="typical", climate_month=int(t["date"][5:7]),
                        wind="typical", start_date=t["date"], depart_time="08:00", day_limit_h=10, day_limit_charging=True,
                        trailer="travel" if tow else "none", trailer_kg=2721.6 if tow else None,
                        tow_max_kmh=65 * 1.609344 if tow else None,
                        waypoints=[{"lat": a, "lon": b, "name": n} for n, a, b in t["pts"]])
        t0 = time.time()
        vehicle, w, kw = m.prepare(body, user)
        r = m.services.plan(vehicle, w, **kw)
        st = r["steps"]
        dr = [s for s in st if s["type"] == "drive"]; ch = [s for s in st if s["type"] == "charge"]
        nd, el = days(st, 8.0, 10)
        at = lambda s: s.get("at") or {}
        out = {"trip": k, "vehicle": v.name, "adapters": list(v.adapter_connectors), "miles": round(sum(s["distance_m"] for s in dr) / 1609.344),
               "drive_h": round(sum(s["duration_s"] for s in dr) / 3600, 2), "charge_h": round(sum(s["duration_s"] for s in ch) / 3600, 2),
               "stops": len(ch), "days": nd, "elapsed_h": el, "min_soc": round(min(s["soc_end_pct"] for s in dr), 1),
               "charges": [{"name": at(c).get("name"), "lat": at(c).get("lat"), "lon": at(c).get("lon"), "networks": at(c).get("networks"),
                            "arrive": c.get("arrive_soc_pct"), "depart": c.get("depart_soc_pct"), "min": round(c["duration_s"] / 60)} for c in ch],
               "plan_s": round(time.time() - t0)}
        from planner.version import MODEL_VERSION
        out.update(model_version=MODEL_VERSION, run_at=time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime()))
        json.dump(out, open(f"/data/study/llm/reference/{k}.json", "w"), indent=1)
        print(k, {x: out[x] for x in ("miles", "drive_h", "charge_h", "stops", "days", "min_soc", "plan_s")}, flush=True)


if __name__ == "__main__":
    main()
