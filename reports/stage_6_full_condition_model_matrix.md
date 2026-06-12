# Stage 6: Full Six-Condition, Three-Model Matrix

Date: 2026-06-12 CST

Configuration:

- Four training batteries per XJTU condition
- 30 epochs
- Seeds: 0, 1, 2
- Models: corrected PINN, MLP, CNN

| Condition | PINN MSE mean | MLP MSE mean | CNN MSE mean | Winner |
|---|---:|---:|---:|---|
| 2C | 0.002070 | 0.001157 | 0.002240 | MLP |
| 3C | 0.000943 | 0.001461 | 0.003406 | Corrected PINN |
| R2.5 | 0.001834 | 0.000844 | 0.000904 | MLP |
| R3 | 0.001979 | 0.000920 | 0.000705 | CNN |
| RW | 0.001059 | 0.006224 | 0.003967 | Corrected PINN |
| satellite | 0.001252 | 0.000454 | 0.000822 | MLP |

## Findings

- The corrected PINN wins on 3C and RW.
- Its strongest advantage is RW, where it is also exceptionally stable across seeds (MSE standard deviation 0.000048).
- The PINN does not dominate every condition. MLP wins three conditions and CNN wins R3.
- Physics constraints appear most useful under variable or difficult operating conditions, while unconstrained models can fit simpler protocols more accurately.

## Reproduction Note

The result matrix is a controlled local reproduction with four training batteries and 30 epochs. It is not a direct recreation of every training count and hyperparameter in the published table.

