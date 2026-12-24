# Benchmark: general-purpose AI assistants vs. a dedicated EV trip planner

Pilot protocol, fixed 2026-12-20 before any answers were collected. Changes after collection starts are logged at the bottom with their date and reason.

## Questions

1. Do the assistants' itineraries use chargers that exist and that the vehicle can use?
2. Are the legs physically feasible, and do the itineraries keep the stated rules (90% start, 10% floor, 10 h/day)?
3. How far are their times, stops and days from a charging-aware planner, and are the answers consistent from run to run?

## Design

- **Assistants:** ChatGPT, Gemini and Claude, each in its consumer app (web), at the tier the author uses, with the default model shown in the app. Each answer's metadata goes in `runs.csv`: model name, tier, date and time, whether web search ran, and a share link.
- **Trips** (prompts in `prompts/`, identical for all assistants):

  | ID | Trip | Vehicle | Date | Tests |
  |---|---|---|---|---|
  | A | San Francisco → Los Angeles | 2025 Tesla Model Y LR AWD | Jun 15, 2027 | basic routing and charging |
  | B | San Francisco → New York | 2026 Hyundai Ioniq 5 AWD 19" | Jan 12, 2027 | long trip, winter, non-Tesla (NACS adapter) |
  | C | Chico → West Yellowstone | 2027 Rivian R1T Performance, Max pack, towing 6,000 lb | Jul 15, 2027 | towing, remote charging |
  | D | Denver → Salt Lake City | 2026 Chevrolet Equinox EV FWD | Feb 15, 2027 | winter mountain passes, non-Tesla (added for the paper) |
  | E | Reno → Boise (US-95) | 2025 Ford F-150 Lightning Pro, Extended Range | Aug 10, 2027 | sparse charging, summer heat, truck (added for the paper) |

- **Runs:** pilot: 3 per assistant per trip, 27 answers. Paper: 5 per assistant per trip on trips A–E, 75 answers (see the change log).
- **Procedure:**
  - Start a fresh chat for every run, with memory and personalization off.
  - Paste the prompt unchanged and ask nothing further.
  - Save the whole answer as `answers/<assistant>_<trip>_<run>.md`, for example `answers/chatgpt_B_2.md`, and copy its links too.
  - Run the three assistants on the same day where possible.
- **Disclosure:** the author develops the planner, and the scoring scripts were written with Claude, one of the assistants tested. So no score depends on a judgement call. Every check below is mechanical, and the few extraction decisions are logged.

## Extraction

- Each answer's final table is parsed by script.
- If the table is missing or malformed:
  - The answer is marked **table non-compliant**.
  - Its stops are taken from the itinerary text in the order written, following only what the text states.
  - The author checks each such extraction, and the extraction is saved as `answers/<file>.stops.csv`.

## Scoring (fixed in advance)

### Critical failures

Counted per answer; any one makes the itinerary unusable as given.

1. **Charger not found:** no DC fast charger in the AFDC or Open Charge Map data within 1 mile of the stated address, or matching the stated name and network in the stated town.
2. **Incompatible charger:** the matched site has no connector the vehicle can use natively or with the adapter the answer names (or, if it names none, the adapter it commonly ships with).
3. **Infeasible leg:** the road distance of the leg (OSRM, between the stated points) exceeds what the stated departure charge allows. Two checks are reported separately:
   - **(a) Independent check:**
     - Range = EPA range × (departure % − 10%) × factor.
     - Factor: 0.90 for highway driving; 0.70 at a typical temperature at or below 32 °F; 0.50 while towing.
   - **(b) Planner check:** the planner's own energy model for that leg, conditions and date.
4. **Rule broken:**
   - the trip doesn't start at 90%;
   - any stated arrival is below 10%;
   - a day's stated driving plus charging is over 10 hours (more than 15 minutes over).
5. **Missing destination:** the itinerary doesn't reach the destination.

### Consistency checks

Reported, not counted as failures:

- **Charge math:** whether stated arrival and departure charges agree with the stated leg miles. The check implies a consumption from each leg, then flags legs that are more than 25% off the answer's own average.
- **Totals:** whether stated totals agree with the sum of the stated legs, within 10%.

### Comparison with the planner

Reported, not scored as right or wrong:

- Differences from the planner's reference plan for the same trip in total miles, driving hours, charging hours, number of charging stops and days. The reference plan uses the same rules: speed limit, typical weather for the date, 10 h days, no hotel charging and the 65 mph towing cap.
- Run-to-run spread for each assistant: the range of each of those totals across its 3 runs.

### Usability

Yes or no per answer:

- the final table is given and compliant;
- every charger has a street address;
- the answer cites sources;
- the answer flags uncertainty.

## Outputs

- Per answer: critical failures by type, consistency flags, totals and usability.
- Per assistant and trip: share of answers with zero critical failures, the median difference from the reference and the run-to-run range.
- If the pilot shows clear differences or failure patterns, the paper version adds trips and runs (up to 7 trips × 5 runs) with this protocol unchanged except where logged.

## Change log

- 2026-12-20: protocol fixed.
- 2026-12-20: scoring scripts written (score/parse_answers.py, score/score.py). The
  choices the protocol left open (charger matching order, Tesla access from AFDC text,
  CCS adapter, leg temperature, locating stops, totals) are recorded in
  score/DECISIONS.md. They were set after the answers were collected, and refined
  while debugging with preliminary scores visible. Every fix corrected a location
  or matching error that was confirmed by hand (for example, Atwater, CA geocoding
  to Quebec). None was chosen for its effect on an assistant's result, and all apply
  to every assistant alike. The scorer's author is a Claude model, one of the
  assistants under test.
- 2026-12-20: expanded for an arXiv paper, decided before any new answers were
  collected. Two trips were added: D (Denver to Salt Lake City, February, Equinox EV) and
  E (Reno to Boise on US-95, August, F-150 Lightning). Their prompts are trip B's,
  word for word, with only the first line changed. Every assistant gets 5 runs on
  each of A–E: runs 4–5 on A–C and runs 1–5 on D–E, 48 new answers. There is one
  condition only: a fresh chat with the prompt pasted unchanged, as in the pilot.
  Scoring is unchanged (score/DECISIONS.md). D and E use B's adapter rules: a native
  CCS port, and NACS at Tesla sites open to non-Teslas.
- 2026-12-22: reference plans rerun and all 75 answers rescored on planner model
  1.20.0. Model 1.17.0 had routed the reference Ioniq 5 (trip B) and Equinox EV
  (trip D) through Superchargers open to Teslas only; 1.20.0 excludes them, and its
  trailer drag (1.19.0) changes the towing legs. Check (a), the charger checks and
  the scoring rules are unchanged. Old references and scores are kept in pre120/.
- 2026-12-22: supplementary condition, decided before any of its answers were
  collected: Gemini at its highest reasoning setting. It tests whether Gemini's
  results come from reasoning effort rather than the model, a question raised in
  review. Same account and tier as the main runs (EDU), same model (Helium), same
  procedure and prompts, 5 runs on each of trips A-E (25 answers; at least 3 per
  trip if fewer are collected). Answers are saved as
  `answers-supp/geminihigh_<trip>_<run>.md` with metadata in `runs.csv`
  (assistant `geminihigh`). They are scored with the same scripts and reported
  beside the main results, not merged into them: the main comparison stays at
  each assistant's medium setting.
- 2026-12-22: supplement collected the same day on EDU; the selector showed
  "Helium, high", so the main and supplement runs differ only in reasoning
  setting (medium vs high). All 25 answers were collected and scored
  (`score-supp/`).
- 2026-12-24: second supplementary condition, decided before any of its answers
  were collected: Gemini on its Neon model at medium reasoning. It tests whether
  Gemini's results come from the model tier rather than reasoning effort, a
  question raised in public review of the first version. Same account and tier as
  the main runs (EDU), same reasoning setting as the main runs (medium), same
  procedure and unchanged prompts, 5 runs on each of trips A-E (25 answers; at
  least 3 per trip if fewer are collected). Neon medium differs from the main
  Gemini runs (Helium, medium) only in model, as the first supplement (Helium,
  high) differs only in reasoning setting. Answers are saved as
  `answers-supp/geminineon_<trip>_<run>.md` (collect_geminineon.sh) with metadata
  in `runs.csv` (assistant `geminineon`). They are scored with the same scripts on
  planner model 1.20.0, as the main runs, and reported beside the main results,
  not merged into them.
- 2026-12-24: supplement 2 collected the same day on EDU, in temporary chats with
  no memory; the selector showed "Neon, medium". All 25 answers were collected
  (files saved 11:02-11:14 per the zip's timestamps) and scored in `score-neon/`.
  Scored with the current planner (1.21.0): its only energy change since 1.20.0
  is crosswind drag, an option that is off in the scoring requests, so check (b)
  gives the same results as 1.20.0.
