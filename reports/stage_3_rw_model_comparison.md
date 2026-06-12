# Stage 3: RW Multi-Seed Model Comparison

Date: 2026-06-12 CST

Configuration:

- XJTU random-walk condition
- One training battery
- 20 epochs
- Seeds: 0, 1, 2

| Model | MSE mean | MSE std | MAE mean | RMSE mean |
|---|---:|---:|---:|---:|
| MLP | 0.032451 | 0.009475 | 0.133514 | 0.178169 |
| PINN (upstream) | 0.114190 | 0.028221 | 0.220559 | 0.335425 |
| CNN | 0.243297 | 0.041979 | 0.485380 | 0.491434 |

## Reproduction Finding

The upstream monotonic degradation physics loss is implemented as:

```python
loss3 = relu(y2 - y1).sum()
```

Because `y1` and `y2` are labels, this term has no dependency on model parameters and contributes no gradient. It changes the reported total loss but cannot enforce monotonic predictions.

## Next Step

Correct the constraint to penalize prediction increases, `relu(u2 - u1)`, use a normalized mean penalty, and rerun the same three-seed RW comparison.

