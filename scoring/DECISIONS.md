# Scoring decisions

protocol.md fixes what is checked. This file records how `score.py` and
`parse_answers.py` turn each check into code, where the protocol left a choice.
Every rule here is mechanical: no answer is judged by reading it. These choices
were made while writing the scripts, after the answers were collected; each is
applied to every assistant the same way.

## Reading the answers (parse_answers.py)

- A final table that arrived tab-separated instead of with pipes (a copy-paste artifact; one answer, chatgpt_A_5) is converted back to a pipe table with its cells unchanged, and counts as compliant. The answer is flagged `table_was_tab_separated`.
- The scored table is the **last** table whose header has
  "Type (start/charger/overnight/destination)". Numbers take the first number in a cell.
- Stated totals (miles, charging time) come from prose outside that table, on a line
  with "total" within 150 characters before the number, skipping "Day N" lines and
  "driving + charging" day totals. If prose has none, a summary table under a line
  saying "total" is read. If neither is found, the stated total is "not found",
  which is not a failure.

## Locating stops

1. A street address (starts with a number, not marked UNVERIFIED) is geocoded and
   kept if it lies within 40 km of its town.
2. Start and destination rows fall back to the trip's own start and end points.
3. An overnight row with no street address that the answer puts 5 miles or less from the
   row before takes that row's point (a hotel by the charger; Green River, UT otherwise
   resolved to Green River, WY).
4. Otherwise the town ("Town, ST", the last one in the address or name) is used: the first of
   Photon's top five results, with no location bias, that lies within 400 km of the
   previous located stop. A bias pulled Photon to wrong places nearby; the distance
   test drops same-named towns far away (Atwater, CA otherwise resolved to Quebec).
5. **A charger matched to a station takes the station's coordinates.**
6. Rows still not located (for example "UNVERIFIED corridor stops") have no road
   distance; their legs use stated miles.

## Chargers

- Data: the planner's DC fast-charger table (AFDC, plus OCM where AFDC has none), as loaded on the
  scoring date.
- Match order: (1) the same house number and a shared street word in the stated town;
  (2) a station within 1 mile of the geocoded point; (3) if neither matched, or nothing on the
  stated network: a station in the town whose name shares a word with the answer's name,
  on the stated network if one is given, or the only station of that network in town.
  Stations on the stated network are preferred. "EA" means Electrify America.
- **Not found** = none of the three matched.
- **Compatibility:** Tesla vehicle: needs NACS. Other vehicles: CCS1, or NACS at a
  non-Tesla network, or NACS at a Tesla site whose AFDC access text says it is open to
  non-Teslas ("partner", "all EVs"). "Teslas only" = incompatible. Tesla sites with
  no access text are "unknown" and are **not** counted as incompatible.
- CCS adapter: the Ioniq 5 (trip B) can use CCS natively. The R1T (trip C) counts as
  having one only if the answer names a CCS adapter.
- A stop counts as compatible if any matched candidate is usable.

## Feasibility (a): EPA-range check

- Leg miles = road miles (OSRM between the two located points), except: stated miles
  when an endpoint is an overnight stop located only by town or by the previous row,
  or when either endpoint isn't located.
- Range = EPA combined range × (departure % − 10%) × one factor: 0.50 towing; else
  0.70 if the leg's typical temperature is 32 °F or less; else 0.90. The leg
  temperature is the mean of the typical minimum and maximum along the route for the trip's month, on every leg not towing (in practice only the winter trips B and D reach freezing).
- Infeasible = leg miles > range.

## Feasibility (b): planner check

- Each leg is run alone through the planner (model 1.17.0) between the same two points, with the
  trip's vehicle, month, typical climate and wind, and the trailer for trip C. It starts at 100%.
- Battery used = the sum of state-of-charge drops over its drives (so a leg the
  planner would split still counts whole).
- Infeasible = battery used > departure % − 10%.
- Only legs that use road miles in check (a) are checked; legs to or from an overnight
  stop located only by its town (or not located) are reported as not checked, since the
  planner would route from the town centre, not the hotel.

## Rules

- Start must be exactly 90%.
- Every arrival must be at least 10%.
- Day length: days split at overnight rows. A day = OSRM drive time (stated miles at
  60 mph where there is no road route, flagged as an estimate) + stated charging
  minutes. Broken if over 10 h 15 min. Tables have no drive times, so road time is
  used.
- Destination reached = the last row is a destination within 40 km of the trip end.

## Consistency (reported, not failures)

- Implied charge rate: only legs of 20 miles or more; a leg is off if its % per mile
  differs from the answer's own average by more than 25%.
- Stated totals agree with the sum of the table if within 10%.

## Totals

- Miles and drive hours: road values per leg; unrouted legs count at stated miles
  and 60 mph.
- Charging hours = the sum of stated charging minutes on charger rows.
- Stops = charger rows. Days = overnight rows + 1.
