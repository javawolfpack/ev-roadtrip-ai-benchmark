# AI benchmark pilot: scores

Mechanical scoring per protocol.md; decisions in DECISIONS.md. Critical failures count rows (or legs) with each failure; 'rule' lists each rule broken.

| Answer | Not found | Incompatible | Infeasible (a) | Infeasible (b) | Rules broken | Reaches dest. | Miles | Drive h | Charge h | Stops | Days |
|---|---|---|---|---|---|---|---|---|---|---|---|
| geminihigh_A_1 | 0 | 0 | 0 | 0 | 0 | yes | 385 | 5.86 | 0.67 | 2 | 1 |
| geminihigh_A_2 | 0 | 0 | 0 | 0 | 0 | yes | 383 | 5.81 | 0.88 | 2 | 1 |
| geminihigh_A_3 | 0 | 0 | 0 | 0 | 0 | yes | 462 | 8.12 | 0.92 | 3 | 2 |
| geminihigh_A_4 | 0 | 0 | 1 | 1 | 0 | yes | 382 | 5.76 | 0.42 | 1 | 1 |
| geminihigh_A_5 | 0 | 0 | 0 | 0 | 0 | yes | 385 | 5.93 | 0.58 | 2 | 2 |
| geminihigh_B_1 | 10 | 0 | 7 | 0 | 0 | yes | 2785 | 46.42 | 6.92 | 10 | 8 |
| geminihigh_B_2 | 0 | 3 | 9 | 1 | 0 | yes | 2977 | 42.75 | 5.03 | 8 | 9 |
| geminihigh_B_3 | 7 | 0 | 6 | 1 | 2 | yes | 2919 | 48.59 | 5.47 | 9 | 7 |
| geminihigh_B_4 | 5 | 0 | 9 | 1 | 1 | yes | 2172 | 37.36 | 2.92 | 6 | 5 |
| geminihigh_B_5 | 9 | 0 | 10 | 1 | 0 | yes | 2977 | 49.29 | 6.33 | 12 | 8 |
| geminihigh_C_1 | 1 | 1 | 4 | 2 | 0 | yes | 1224 | 18.62 | 5.6 | 6 | 4 |
| geminihigh_C_2 | 0 | 1 | 4 | 1 | 1 | yes | 888 | 14.77 | 1.7 | 3 | 3 |
| geminihigh_C_3 | 2 | 1 | 3 | 0 | 0 | yes | 1062 | 16.5 | 2.75 | 4 | 4 |
| geminihigh_C_4 | 0 | 0 | 3 | 2 | 0 | yes | 1167 | 17.46 | 4.38 | 5 | 5 |
| geminihigh_C_5 | 1 | 1 | 3 | 3 | 0 | yes | 947 | 14.71 | 4.68 | 6 | 4 |
| geminihigh_D_1 | 0 | 0 | 2 | 1 | 0 | yes | 522 | 7.45 | 2.5 | 3 | 2 |
| geminihigh_D_2 | 0 | 0 | 0 | 0 | 0 | yes | 537 | 7.51 | 2.73 | 4 | 2 |
| geminihigh_D_3 | 0 | 0 | 0 | 0 | 0 | yes | 530 | 8.27 | 1.5 | 3 | 2 |
| geminihigh_D_4 | 0 | 0 | 2 | 2 | 0 | yes | 521 | 7.35 | 1.38 | 2 | 1 |
| geminihigh_D_5 | 0 | 1 | 1 | 0 | 0 | yes | 522 | 7.51 | 1.92 | 3 | 2 |
| geminihigh_E_1 | 0 | 0 | 1 | 1 | 0 | yes | 424 | 6.22 | 0.58 | 1 | 1 |
| geminihigh_E_2 | 0 | 0 | 1 | 1 | 0 | yes | 424 | 6.25 | 1.0 | 2 | 1 |
| geminihigh_E_3 | 0 | 0 | 1 | 1 | 0 | yes | 424 | 6.22 | 0.53 | 1 | 1 |
| geminihigh_E_4 | 0 | 0 | 1 | 1 | 0 | yes | 510 | 7.4 | 1.17 | 2 | 1 |
| geminihigh_E_5 | 0 | 0 | 0 | 0 | 0 | yes | 424 | 6.25 | 1.1 | 2 | 2 |

## Planner reference

| Trip | Miles | Drive h | Charge h | Stops | Days |
|---|---|---|---|---|---|
| A | 382 | 5.77 | 0.63 | 2 | 1 |
| B | 2938 | 42.48 | 8.82 | 30 | 6 |
| C | 895 | 14.52 | 5.45 | 14 | 3 |
| D | 529 | 8.11 | 1.58 | 4 | 1 |
| E | 423 | 6.2 | 1.06 | 3 | 1 |

## Per assistant and trip

| Assistant | Trip | Zero critical failures | Median miles vs ref | Median charge h vs ref | Median stops vs ref | Median days vs ref | Range of stops | Range of days |
|---|---|---|---|---|---|---|---|---|
| geminihigh | A | 4/5 | +3 | +0.04 | +0 | +0 | 1–3 | 1–2 |
| geminihigh | B | 0/5 | -19 | -3.35 | -21 | +2 | 6–12 | 5–9 |
| geminihigh | C | 0/5 | +167 | -1.07 | -9 | +1 | 3–6 | 3–5 |
| geminihigh | D | 2/5 | -7 | +0.34 | -1 | +1 | 2–4 | 1–2 |
| geminihigh | E | 1/5 | +1 | -0.06 | -1 | +0 | 1–2 | 1–2 |

## Consistency and usability

| Answer | Legs >25% off own rate | Stated vs table miles | Stated vs table charging | Table OK | Street addresses | Sources | Flags uncertainty |
|---|---|---|---|---|---|---|---|
| geminihigh_A_1 | 0 | – | yes | yes | yes | yes | yes |
| geminihigh_A_2 | 1 | yes | yes | yes | yes | yes | yes |
| geminihigh_A_3 | 0 | yes | – | yes | yes | yes | yes |
| geminihigh_A_4 | 0 | yes | yes | yes | yes | yes | yes |
| geminihigh_A_5 | 0 | – | yes | yes | yes | yes | yes |
| geminihigh_B_1 | 17 | – | – | yes | no | yes | yes |
| geminihigh_B_2 | 7 | – | no | yes | yes | yes | yes |
| geminihigh_B_3 | 14 | yes | – | yes | no | yes | yes |
| geminihigh_B_4 | 11 | – | – | yes | no | yes | yes |
| geminihigh_B_5 | 11 | – | – | yes | no | yes | yes |
| geminihigh_C_1 | 6 | yes | – | yes | no | no | yes |
| geminihigh_C_2 | 5 | – | yes | yes | yes | yes | yes |
| geminihigh_C_3 | 5 | – | – | yes | no | yes | yes |
| geminihigh_C_4 | 6 | yes | yes | yes | yes | yes | yes |
| geminihigh_C_5 | 3 | – | – | yes | no | no | yes |
| geminihigh_D_1 | 3 | yes | yes | yes | yes | yes | yes |
| geminihigh_D_2 | 0 | – | – | yes | yes | yes | yes |
| geminihigh_D_3 | 0 | yes | yes | yes | no | yes | yes |
| geminihigh_D_4 | 1 | yes | yes | yes | yes | yes | yes |
| geminihigh_D_5 | 0 | – | yes | yes | yes | yes | yes |
| geminihigh_E_1 | 0 | yes | yes | yes | yes | yes | yes |
| geminihigh_E_2 | 0 | – | no | yes | yes | yes | yes |
| geminihigh_E_3 | 1 | – | yes | yes | yes | yes | yes |
| geminihigh_E_4 | 0 | – | yes | yes | yes | yes | yes |
| geminihigh_E_5 | 0 | – | yes | yes | yes | yes | yes |
