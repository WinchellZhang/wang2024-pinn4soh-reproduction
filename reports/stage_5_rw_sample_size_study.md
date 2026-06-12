# Stage 5: RW Sample-Size Study

Date: 2026-06-12 CST

## Four-Training-Battery Configuration

- XJTU random-walk condition
- Four training batteries
- 30 epochs
- Seeds: 0, 1, 2

| Model | MSE mean | MSE std | RMSE mean |
|---|---:|---:|---:|
| Corrected PINN | 0.001059 | 0.000048 | 0.032540 |
| MLP | 0.006224 | 0.007160 | 0.065221 |
| Thermal PINN | 0.050107 | 0.014097 | 0.221380 |

## Finding

With four training batteries, the corrected PINN becomes both more accurate and substantially more stable than the MLP. The current latent thermal proxy degrades performance, indicating that the current-statistics heat proxy is misspecified when more data are available.

This contrasts with the one-battery experiment, where the thermal constraint improved the PINN. The likely interpretation is that the latent thermal residual acts as a regularizer under extreme data scarcity but introduces bias once the degradation dynamics are identifiable from more batteries.

## Decision

- Use the corrected PINN as the reliable main model.
- Retain the thermal PINN as an evaluated prototype, not a claimed improvement.
- Wait for raw measured temperature data before designing the next electro-thermal model.

