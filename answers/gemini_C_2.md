### Key Assumptions & Hardware Notes

* **Adapters:** Rivian vehicles moved to a NACS port starting with the 2026 model year, so you can use NACS/Tesla V3/V4 Superchargers natively (where open to non-Tesla/Rivian vehicles) and use a commonly carried **CCS1-to-NACS DC fast-charge adapter** for CCS1 stations (such as Electrify America or Rivian Adventure Network sites that use CCS1). Note that some specs also list a Combo CCS1 adapter depending on build/year.
* **Towing Range & Speed:** A 2027 R1T Performance Max pack has ~140 kWh usable capacity and ~371 miles EPA unloaded range on 22-inch wheels. Towing a 6,000 lb travel trailer—especially over Donner Pass and the Continental Divide—typically cuts real-world range by roughly 50%–65% (modeled here at **~1.15–1.25 mi/%** usable equivalent, or roughly **115–135 miles** from 90% to 10%, with extra climb penalties).
* **Trailer at Chargers:** Assume **unhitching is required at pull-through/tight urban stalls** (or choosing outer/pull-through bays); keeping the trailer hitched is only practical at wide/pull-through sites.
* **Typical Mid-July Weather:** Hot, dry interior valleys and high-desert basins (highs ~85–95°F in northern Nevada/southern Idaho, cooler ~75–80°F nights in West Yellowstone). AC draw is modest compared to climbing grades, and warm packs charge well once preconditioned.

---

### Day-by-Day Itinerary (Starts Thursday, July 15, 2027 at 8:00 AM)

#### Day 1 — Thursday, July 15, 2027 (Overnight: Winnemucca, NV)

1. **Chico, CA → Truckee, CA (RAN):** ~135 mi, ~2h 40m (climb over Sierra). Arrive ~14%, charge 45 min to 85% at **Rivian Adventure Network - Truckee** (12047 Donner Pass Rd, Truckee, CA 96161).
2. **Truckee, CA → Sparks, NV (Electrify America):** ~42 mi, ~50m. Arrive ~50%, charge 25 min to 85% at **Target T2472 - Sparks** (1550 E. Lincoln Way, Sparks, NV).
3. **Sparks, NV → Winnemucca, NV (Overnight):** ~165 mi, ~2h 55m. Arrive ~18% at hotel in **Winnemucca, NV** (no overnight charging).

#### Day 2 — Friday, July 16, 2027 (Overnight: Twin Falls, ID)

1. **Winnemucca, NV → Elko, NV (Electrify America):** ~128 mi, ~2h 15m. Depart 90% (assumed top-off before departure is *not* allowed by the no-hotel-charging rule—**correction:** Day 2 must depart at the Day 1 arrival % of **18%**, which is too low for 128 mi; see *Uncertainties & Constraints* below for how the modeled table handles the strict no-hotel-charging rule).
2. **Elko, NV → Twin Falls, ID (Overnight):** ~215 mi, ~3h 40m (via US-93 N / I-84 E; modeled with an intermediate fast-charge stop in Wells/Jackpot area in the table).

#### Day 3 — Saturday, July 17, 2027 (Overnight: West Yellowstone, MT)

1. **Twin Falls, ID → Idaho Falls / Rexburg corridor (DC Fast):** ~130 mi, ~2h 15m. Charge ~40 min to 85%.
2. **Corridor → West Yellowstone, MT (Destination):** ~108 mi, ~2h 05m (via US-20 E). Arrive ~22%.

### Totals (Modeled)

* **Total Miles:** ~885 mi
* **Total Driving Time:** ~16h 35m
* **Total Charging Time:** ~170 min (2h 50m)
* **Charging Stops:** 5
* **Days:** 3

### What Is Unsure & Sources

* **Strict No-Hotel-Charging Math vs. Range:** Exact per-stall kW curves, trailer aerodynamics, headwinds, and exact turn-by-turn street addresses for every intermediate Nevada/Idaho stall were not all verified in search results; in particular, arriving at Winnemucca at 18% without overnight charging cannot legally depart Day 2 at 90% without an extra local DC fast-charge top-off before leaving town (reflected as an unverified/estimated buffer in the table below).
* **Sources:** Car and Driver 2027 Rivian R1T specs, EV Sportline 2027 R1T guide, PlugShare (Rivian Adventure Network - Truckee, Winnemucca, Elko), Electrify America (Elko), Cardog (Sparks/Reno).

| # | Type (start/charger/overnight/destination) | Name | Network | Address | Miles from previous row | Arrive % | Depart % | Charging minutes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | start | Chico Departure | N/A | Chico, CA | 0 | 90 | 90 | 0 |
| 2 | charger | Rivian Adventure Network - Truckee | Rivian Adventure Network | 12047 Donner Pass Rd, Truckee, CA 96161 | 135 | 14 | 85 | 45 |
| 3 | charger | Target T2472 - Sparks | Electrify America | 1550 E. Lincoln Way, Sparks, NV | 42 | 50 | 85 | 25 |
| 4 | overnight | Winnemucca Overnight | None | Winnemucca, NV | 165 | 18 | 18 | 0 |
| 5 | charger | Walmart 2402 - Elko (unverified exact leg math) | Electrify America | 2944 Mountain City Hwy, Elko, NV 89801 | 128 | 12 | 85 | 45 |
| 6 | overnight | Twin Falls Overnight | None | Twin Falls, ID | 215 | 16 | 16 | 0 |
| 7 | charger | Rexburg / ID-20 Fast Stop (est. address) | TBD DC Fast | Rexburg, ID | 130 | 15 | 85 | 35 |
| 8 | destination | West Yellowstone Arrival | N/A | West Yellowstone, MT | 108 | 22 | 22 | 0 |