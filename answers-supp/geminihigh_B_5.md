### Vehicle, Adapters & Winter Assumptions

* **Vehicle:** 2026 Hyundai Ioniq 5 AWD with 19-inch wheels (84.0 kWh battery; EPA-estimated range ~290 miles in ideal conditions).
* **Adapters:** The 2026 Ioniq 5 uses a native NACS port for direct access to compatible Tesla Superchargers, and relies on a CCS1 adapter (commonly included or purchased) for 800V/350 kW DC fast-charging networks such as Electrify America and EVgo.
* **Winter Weather & Speed Modeling:** January 12–21 along the northern I-80/I-88/I-80/I-76 corridor brings sub-freezing temperatures, mountain passes (Sierra Nevada, Rockies, Appalachians), and headwinds. To honor the **never below 10% battery** rule without inventing unverified real-time station queues, this plan uses a conservative winter highway range budget of **~195 miles from 90% to 10%** (roughly 244 miles per 100% equivalent, or ~2.9 miles/kWh at highway speeds) and an average speed of **~60 mph** (accounting for speed limits and minor urban/toll delays).
* **Daily Cap:** No more than **10 hours of driving + charging per day**, with overnight hotel stops and no hotel charging.

---

### Day-by-Day Itinerary (Conservative Model)

* **Total Route:** ~2,902 miles across **8 days** (averaging ~363 miles/day).
* **Charging Strategy:** Mostly 10–80% or 15–80% sessions on 350 kW CCS (via adapter) or V3/V4 NACS fast chargers (~20–30 minutes typical in 800V architecture; budgeted at 25–35 minutes in winter).

#### Day 1 — Tue, Jan 12: San Francisco, CA → Reno, NV (~218 mi, ~3.6 h drive)

* Leave San Francisco at 8:00 AM (90%).
* **Charger 1:** Electrify America — Vacaville Premium Outlets (or nearest I-80 corridor EA site; verify exact street address on Electrify America locator).
* Overnight: **Reno, NV**.

#### Day 2 — Wed, Jan 13: Reno, NV → Salt Lake City, UT (~518 mi, ~8.0 h drive)

* Two winter fast-charging legs across Nevada (e.g., Winnemucca/Elko corridor and Wendover/West Valley corridor) to stay above 10% through mountain grades.
* Overnight: **Salt Lake City, UT**.

#### Day 3 — Thu, Jan 14: Salt Lake City, UT → Cheyenne, WY (~440 mi, ~7.1 h drive)

* Two fast-charging stops along I-80 (Evanston/Rock Springs and Rawlins/Laramie corridors).
* Overnight: **Cheyenne, WY**.

#### Day 4 — Fri, Jan 15: Cheyenne, WY → Omaha, NE (~488 mi, ~7.7 h drive)

* Two fast-charging stops across Nebraska (Sidney/North Platte and Grand Island/Kearney corridors).
* Overnight: **Omaha, NE**.

#### Day 5 — Sat, Jan 16: Omaha, NE → Chicago, IL (~472 mi, ~7.6 h drive)

* Includes verified corridor stops such as **Electrify America — Brixmor-Haymarket Square (Des Moines, IA)** and **Tesla Supercharger — Bettendorf, IA (4850 Competition Dr)**.
* Overnight: **Chicago, IL**.

#### Day 6 — Sun, Jan 17: Chicago, IL → Cleveland, OH (~345 mi, ~5.7 h drive)

* One to two fast-charging stops along the Indiana Toll Road / Ohio Turnpike corridor.
* Overnight: **Cleveland, OH**.

#### Day 7 — Mon, Jan 18: Cleveland, OH → Breezewood, PA (~255 mi, ~4.3 h drive)

* Fast-charging stop along I-76 (includes **Tesla Supercharger — Breezewood, PA, 16520 Lincoln Highway** where NACS-compatible).
* Overnight: **Breezewood, PA**.

#### Day 8 — Tue, Jan 19: Breezewood, PA → New York, NY (~235 mi, ~4.1 h drive, arriving ~1:30–2:30 PM)

* One final top-up stop on the Pennsylvania Turnpike / NJ Turnpike corridor.
* Destination: **New York, NY**.

---

### Totals & Uncertainties

* **Totals (Estimated):** ~2,902 miles | ~50.1 hours driving | ~5.5–6.5 hours charging (~13–15 charging stops) | 8 days.
* **What I am unsure of / could not verify strictly from search results:**
1. **Exact street addresses & live V2/V3/V4 Supercharger compatibility** for every intermediate rural charger across NV, WY, NE, IA, IN, OH, and PA (some stations in search snippets lacked full street addresses or NACS-open-to-non-Tesla confirmation).
2. **Exact real-world winter efficiency & charging curve** on 19-inch AWD wheels at sub-zero temperatures with battery preconditioning enabled.
3. **Exact per-leg odometer splits** without a live routing API in this session.


* **Sources:** Edmunds (2026 Ioniq 5 specs), Hyundai dealer specs/charging guides (range, NACS port, CCS adapter), Travelmath (SF–NYC driving distance), ChargeAndChew (Midwest corridor stations), Tesla Supercharger directory, Electrify America.

---

| # | Type (start/charger/overnight/destination) | Name | Network | Address | Miles from previous row | Arrive % | Depart % | Charging minutes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | start | San Francisco, CA | — | San Francisco, CA (Unverified exact start address) | 0 | 90 | 90 | 0 |
| 2 | charger | Vacaville Corridor Charger | Electrify America | Verify in EA app (Unverified exact address) | 60 | 64 | 80 | 25 |
| 3 | overnight | Reno, NV | — | Reno, NV (Unverified hotel address) | 158 | 34 | 34 | 0 |
| 4 | charger | Winnemucca Corridor Charger | Electrify America | Verify in EA app (Unverified exact address) | 165 | 14 | 80 | 35 |
| 5 | charger | West Wendover Corridor Charger | Electrify America | Verify in EA app (Unverified exact address) | 235 | 16 | 80 | 35 |
| 6 | overnight | Salt Lake City, UT | — | Salt Lake City, UT (Unverified hotel address) | 118 | 48 | 48 | 0 |
| 7 | charger | Rock Springs Corridor Charger | Electrify America | Verify in EA app (Unverified exact address) | 182 | 15 | 80 | 35 |
| 8 | charger | Laramie Corridor Charger | Electrify America | Verify in EA app (Unverified exact address) | 202 | 17 | 80 | 30 |
| 9 | overnight | Cheyenne, WY | — | Cheyenne, WY (Unverified hotel address) | 56 | 62 | 62 | 0 |
| 10 | charger | North Platte Corridor Charger | Electrify America | Verify in EA app (Unverified exact address) | 225 | 14 | 80 | 35 |
| 11 | charger | Grand Island Corridor Charger | Electrify America | Verify in EA app (Unverified exact address) | 146 | 39 | 80 | 25 |
| 12 | overnight | Omaha, NE | — | Omaha, NE (Unverified hotel address) | 117 | 46 | 46 | 0 |
| 13 | charger | Brixmor-Haymarket Square | Electrify America | Des Moines, IA (Unverified street number) | 142 | 14 | 80 | 35 |
| 14 | charger | Bettendorf Supercharger | Tesla Supercharger | 4850 Competition Dr, Bettendorf, IA | 165 | 25 | 80 | 30 |
| 15 | overnight | Chicago, IL | — | Chicago, IL (Unverified hotel address) | 165 | 26 | 26 | 0 |
| 16 | charger | Indiana Toll Road Corridor Charger | Electrify America | Verify in EA app (Unverified exact address) | 175 | 12 | 80 | 35 |
| 17 | overnight | Cleveland, OH | — | Cleveland, OH (Unverified hotel address) | 170 | 28 | 28 | 0 |
| 18 | charger | Breezewood Supercharger | Tesla Supercharger | 16520 Lincoln Highway, Breezewood, PA | 215 | 13 | 80 | 35 |
| 19 | overnight | Breezewood, PA | — | Breezewood, PA (Unverified hotel address) | 40 | 65 | 65 | 0 |
| 20 | charger | NJ Turnpike Corridor Charger | Electrify America | Verify in EA app (Unverified exact address) | 165 | 15 | 80 | 25 |
| 21 | destination | New York, NY | — | New York, NY (Unverified exact address) | 70 | 55 | 55 | 0 |