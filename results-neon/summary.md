# AI benchmark pilot: scores

Mechanical scoring per protocol.md; decisions in DECISIONS.md. Critical failures count rows (or legs) with each failure; 'rule' lists each rule broken.

| Answer | Not found | Incompatible | Infeasible (a) | Infeasible (b) | Rules broken | Reaches dest. | Miles | Drive h | Charge h | Stops | Days |
|---|---|---|---|---|---|---|---|---|---|---|---|
| geminineon_A_1 | 0 | 0 | 1 | 1 | 0 | yes | 420 | 6.72 | 0.92 | 2 | 2 |
| geminineon_A_2 | 0 | 0 | 0 | 0 | 0 | yes | 378 | 5.72 | 0.67 | 2 | 1 |
| geminineon_A_3 | 0 | 0 | 0 | 0 | 0 | yes | 386 | 5.99 | 0.83 | 2 | 2 |
| geminineon_A_4 | 0 | 0 | 0 | 0 | 0 | yes | 385 | 5.88 | 0.67 | 2 | 2 |
| geminineon_A_5 | 0 | 0 | 1 | 0 | 0 | yes | 516 | 8.92 | 1.02 | 2 | 2 |
| geminineon_B_1 | 7 | 1 | 9 | 0 | 2 | yes | 2949 | 49.25 | 8.3 | 12 | 7 |
| geminineon_B_2 | 1 | 0 | 5 | 1 | 0 | yes | 2981 | 43.0 | 4.17 | 8 | 8 |
| geminineon_B_3 | 4 | 1 | 10 | 2 | 0 | yes | 3043 | 46.14 | 11.92 | 15 | 9 |
| geminineon_B_4 | 8 | 0 | 5 | 1 | 2 | yes | 3482 | 52.61 | 6.53 | 15 | 6 |
| geminineon_B_5 | 0 | 0 | 7 | 1 | 0 | yes | 2989 | 43.04 | 4.47 | 8 | 9 |
| geminineon_C_1 | 0 | 1 | 3 | 1 | 0 | yes | 889 | 12.94 | 4.47 | 4 | 4 |
| geminineon_C_2 | 1 | 0 | 4 | 1 | 1 | yes | 1105 | 18.18 | 3.75 | 6 | 3 |
| geminineon_C_3 | 0 | 1 | 4 | 3 | 0 | yes | 893 | 13.12 | 3.25 | 5 | 4 |
| geminineon_C_4 | 0 | 1 | 4 | 3 | 0 | yes | 894 | 13.2 | 3.9 | 4 | 3 |
| geminineon_C_5 | 0 | 3 | 5 | 4 | 1 | yes | 1112 | 16.82 | 4.08 | 6 | 3 |
| geminineon_D_1 | 0 | 1 | 1 | 1 | 1 | yes | 529 | 8.18 | 2.17 | 3 | 1 |
| geminineon_D_2 | 0 | 0 | 0 | 1 | 0 | yes | 548 | 7.68 | 2.08 | 4 | 2 |
| geminineon_D_3 | 0 | 0 | 1 | 1 | 0 | yes | 546 | 7.6 | 1.28 | 2 | 2 |
| geminineon_D_4 | 0 | 0 | 2 | 1 | 0 | yes | 522 | 7.48 | 1.3 | 2 | 2 |
| geminineon_D_5 | 0 | 1 | 1 | 0 | 0 | yes | 530 | 7.87 | 1.83 | 3 | 2 |
| geminineon_E_1 | 0 | 1 | 0 | 0 | 0 | yes | 423 | 6.21 | 1.33 | 2 | 1 |
| geminineon_E_2 | 0 | 0 | 1 | 1 | 0 | yes | 424 | 6.31 | 1.0 | 2 | 2 |
| geminineon_E_3 | 0 | 0 | 1 | 1 | 0 | yes | 424 | 6.25 | 1.0 | 2 | 1 |
| geminineon_E_4 | 0 | 0 | 1 | 2 | 0 | yes | 510 | 7.4 | 1.0 | 2 | 1 |
| geminineon_E_5 | 0 | 0 | 1 | 0 | 0 | yes | 424 | 6.22 | 0.7 | 1 | 2 |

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
| geminineon | A | 3/5 | +4 | +0.2 | +0 | +1 | 2–2 | 1–2 |
| geminineon | B | 0/5 | +51 | -2.29 | -18 | +2 | 8–15 | 6–9 |
| geminineon | C | 0/5 | -1 | -1.55 | -9 | +0 | 4–6 | 3–4 |
| geminineon | D | 0/5 | +1 | +0.25 | -1 | +1 | 2–4 | 1–2 |
| geminineon | E | 0/5 | +1 | -0.06 | -1 | +0 | 1–2 | 1–2 |

## Consistency and usability

| Answer | Legs >25% off own rate | Stated vs table miles | Stated vs table charging | Table OK | Street addresses | Sources | Flags uncertainty |
|---|---|---|---|---|---|---|---|
| geminineon_A_1 | 0 | – | – | yes | yes | yes | yes |
| geminineon_A_2 | 0 | – | yes | yes | yes | yes | yes |
| geminineon_A_3 | 0 | yes | yes | yes | yes | yes | yes |
| geminineon_A_4 | 0 | – | yes | yes | yes | yes | yes |
| geminineon_A_5 | 0 | – | yes | yes | yes | yes | yes |
| geminineon_B_1 | 15 | – | – | yes | no | yes | yes |
| geminineon_B_2 | 5 | – | yes | yes | yes | yes | yes |
| geminineon_B_3 | 10 | yes | – | yes | no | yes | yes |
| geminineon_B_4 | 3 | – | no | yes | no | yes | yes |
| geminineon_B_5 | 0 | – | – | yes | yes | yes | yes |
| geminineon_C_1 | 2 | yes | – | yes | yes | yes | yes |
| geminineon_C_2 | 5 | – | yes | yes | no | no | yes |
| geminineon_C_3 | 2 | – | yes | yes | yes | no | yes |
| geminineon_C_4 | 1 | – | yes | yes | yes | no | yes |
| geminineon_C_5 | 2 | yes | – | yes | yes | no | yes |
| geminineon_D_1 | 0 | – | yes | yes | yes | yes | yes |
| geminineon_D_2 | 5 | yes | yes | yes | yes | yes | yes |
| geminineon_D_3 | 1 | – | yes | yes | yes | yes | yes |
| geminineon_D_4 | 0 | – | yes | yes | yes | yes | yes |
| geminineon_D_5 | 1 | – | yes | yes | yes | yes | yes |
| geminineon_E_1 | 1 | – | yes | yes | yes | no | yes |
| geminineon_E_2 | 0 | – | yes | yes | yes | yes | yes |
| geminineon_E_3 | 0 | – | yes | yes | yes | yes | yes |
| geminineon_E_4 | 0 | – | yes | yes | yes | yes | yes |
| geminineon_E_5 | 1 | – | yes | yes | yes | yes | yes |
