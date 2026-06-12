# Stage 2: Six-Condition XJTU Small-Sample Baselines

Date: 2026-06-12 CST

Configuration:

- One training battery per condition
- 20 epochs
- PINN4SOH data, PDE residual, and monotonic degradation losses
- Project-local Python 3.11 / PyTorch 2.12 CPU

| Condition | MSE | MAE | MAPE | RMSE |
|---|---:|---:|---:|---:|
| 2C | 0.00292349 | 0.046732 | 0.048291 | 0.054069 |
| 3C | 0.04325604 | 0.122012 | 0.270701 | 0.207981 |
| R2.5 | 0.00217528 | 0.032787 | 0.037222 | 0.046640 |
| R3 | 0.00892328 | 0.070894 | 0.084615 | 0.094463 |
| RW | 0.09729425 | 0.200904 | 0.567174 | 0.311920 |
| satellite | 0.00697209 | 0.066172 | 0.072549 | 0.083499 |

## Observation

The random-walk condition is substantially harder than the fixed-rate and satellite conditions. It is the strongest candidate for testing a multiphysics extension that includes load dynamics and thermal-state constraints.

## Next Step

Run multiple seeds and MLP/CNN comparisons, then introduce a temperature-aware constraint for the random-walk condition.

