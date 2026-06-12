# Stage 4: Latent Electro-Thermal PINN Extension

Date: 2026-06-12 CST

## Model

The extension adds a latent normalized temperature state coupled to SOH degradation dynamics.

- Heat proxy: squared normalized current mean plus squared normalized current standard deviation.
- Thermal residual: latent temperature rate minus heat generation plus cooling.
- Degradation dynamics: learned PDE right-hand side receives latent temperature as an input.
- Additional constraints: nonnegative latent temperature and monotonic predicted SOH.

## RW Three-Seed Results

| Model | MSE mean | MSE std | RMSE mean |
|---|---:|---:|---:|
| MLP | 0.032451 | 0.009475 | 0.178169 |
| Thermal PINN | 0.065033 | 0.040371 | 0.243023 |
| Corrected PINN | 0.105810 | 0.038449 | 0.320292 |
| Upstream PINN | 0.114190 | 0.028221 | 0.335425 |
| CNN | 0.243297 | 0.041979 | 0.491434 |

## Finding

The latent electro-thermal constraint reduces mean MSE by approximately 38.5% relative to the corrected PINN and approximately 43.0% relative to the upstream PINN. It does not yet outperform the unconstrained MLP and has higher seed variance.

## Next Step

Tune the thermal-loss weight, inspect latent-temperature trajectories, and replace the current-statistics heat proxy with measured temperature once the raw XJTU data download is complete.

