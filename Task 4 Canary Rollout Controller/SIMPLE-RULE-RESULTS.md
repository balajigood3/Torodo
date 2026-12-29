# Threshold comparison — Task 4

The stop rule evaluates each minute, aggregates all routes for the same run/minute, and requires the canary request floor. Exact duplicate source rows are removed before aggregation.

| Variant | Rule | Bad caught | Bad missed | Good false rollbacks | Good allowed |
|---|---|---:|---:|---:|---:|
| A_2x_200 | canary 5xx share > 2× baseline; canary requests ≥ 200 | 9/10 | 1/10 | 27/30 | 3/30 |
| B_1_5x_200 | canary 5xx share > 1.5× baseline; canary requests ≥ 200 | 9/10 | 1/10 | 27/30 | 3/30 |
| C_2x_300 | canary 5xx share > 2× baseline; canary requests ≥ 300 | 9/10 | 1/10 | 27/30 | 3/30 |
| D_2x_200_plus_0_5pp | canary 5xx share > 2× baseline and uplift ≥ 0.5 pp; canary requests ≥ 200 | 5/10 | 5/10 | 1/30 | 29/30 |

## Interpretation

The requested 2×/200 rule catches 9 of 10 bad releases but falsely rolls back 27 of 30 good releases. Reducing the ratio to 1.5× or raising the volume floor to 300 did not reduce false rollbacks in this data. Adding a 0.5 percentage-point absolute uplift reduces false rollbacks to 1, but also misses 5 bad releases. A relative ratio alone is noisy when baseline error share is zero or close to zero.
