# Process improvement assessment

Paired simulated orders: 1,000. All numbers are hypothetical; TO-BE is modeled, not deployed.

| Metric | AS-IS | TO-BE (base assumption) |
|---|---:|---:|
| Mean cycle (min) | 132.73 | 84.71 |
| Median cycle (min) | 88.50 | 35.99 |
| P90 cycle (min) | 355.62 | 296.79 |
| Mean touch (min) | 45.52 | 23.34 |
| Within 120 min (%) | 83.50 | 84.70 |
| Stockout (%) | 15.30 | 15.30 |

The modeled mean cycle reduction is **36.2%** under the assumptions. Stockout rate is unchanged by design. External replenishment delays remain in the tail.

## Recommendation
Prioritize validation, stock visibility and automated queue routing; test with a pilot before deploying. Track cycle p50/p90, stockouts, order errors and failed reservation attempts.

## Sensitivity and limitations
Sensitivity.csv varies the assumed queue reduction from 0% to 90%, keeping matched order inputs and other future-process assumptions fixed. No resource contention, inventory competition, real arrival distributions or staffing cost is modeled. The model is a deterministic what-if comparison, not a discrete-event model or causal proof. Real times and rules need confirmation with operational staff.
