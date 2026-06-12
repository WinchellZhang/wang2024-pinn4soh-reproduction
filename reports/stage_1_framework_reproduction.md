# Stage 1: PINN4SOH Framework Reproduction

Date: 2026-06-12 CST

## Scope

- Dataset: bundled preprocessed XJTU data
- Condition: `2C`
- Training cells: first available training cell (`small_sample=1`)
- Epochs: 20
- Runtime: project-local Python 3.11, PyTorch 2.12 CPU

## Compatibility Changes

- Created the output directory before upstream logging starts.
- Cast feature columns to floating point before assigning normalized values, required by modern pandas.
- Added a focused runner that avoids the upstream default of 60 full experiments.

## Best Recorded Test Metrics

| Metric | Value |
|---|---:|
| MSE | 0.00292349 |
| MAE | 0.046732 |
| MAPE | 0.048291 |
| RMSE | 0.054069 |

## Interpretation

The complete PINN4SOH framework path is operational: preprocessing, paired-cycle loading, data loss, learned PDE residual loss, monotonic degradation physics loss, validation, test evaluation, and checkpoint saving.

## Next Step

Run all six XJTU conditions with multiple seeds, then compare the PINN against the bundled MLP/CNN baselines. After that, add a thermal or electrochemical state constraint to move from degradation-only physics toward multiphysics modeling.

