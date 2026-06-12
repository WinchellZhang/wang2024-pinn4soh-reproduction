# Wang 2024 PINN4SOH Mainline Acceptance

Date: 2026-06-12 CST

## Reproduction Scope

The Wang et al. 2024 PINN4SOH mainline is considered reproduced at the project-framework and controlled-comparison level.

Completed artifacts:

- Open-access paper acquired.
- Official PINN4SOH source archive acquired, verified, and extracted.
- Official XJTU raw data acquired and MD5 verified.
- Original preprocessed XJTU/HUST/MIT/TJU data and pretrained artifacts retained.
- Modern Python/PyTorch compatibility fixes implemented.
- PINN training, validation, testing, and metric export reproduced.
- Six XJTU conditions evaluated.
- Three random seeds evaluated.
- PINN / MLP / CNN controlled model matrix evaluated.
- Upstream monotonic-physics-loss defect identified and corrected.
- Latent thermal-proxy extension implemented and evaluated.
- Official raw measured-temperature features extracted and audited.
- Measured-temperature PINN extension implemented and evaluated.

## Main Controlled Matrix

Configuration:

- Six conditions
- Three models
- Three seeds
- Four training batteries
- 30 epochs
- 54 total experiments

Winner by mean MSE:

| Condition | Winner | Mean MSE |
| --- | --- | ---: |
| 2C | MLP | 0.001157 |
| 3C | Corrected PINN | 0.000943 |
| R2.5 | MLP | 0.000844 |
| R3 | CNN | 0.000705 |
| RW | Corrected PINN | 0.001059 |
| satellite | MLP | 0.000454 |

## Important Reproduction Finding

The upstream monotonicity loss used labels:

`relu(y2 - y1)`

This term does not depend on model predictions and therefore cannot generate a model gradient. The corrected implementation uses:

`relu(u2 - u1).mean()`

The corrected PINN is particularly valuable and stable under complex variable-load conditions such as RW.

## Multiphysics Extension Findings

Two thermal/load extensions were evaluated:

1. Latent thermal proxy using current statistics and a first-order heat-balance residual.
2. Measured-temperature extension using official XJTU raw `temperature_C`.

Findings:

- The latent proxy helped in an extreme one-training-battery RW setting.
- The latent proxy introduced bias and degraded with four training batteries.
- The measured-temperature extension was implemented on exactly aligned 3C cycles.
- The current measured-temperature architecture substantially degraded performance and is retained as a negative experiment.

These results establish that simply adding thermal features or a weak thermal residual is not sufficient. A future successful electrochemical-thermal extension needs a better-specified coupling mechanism and identifiability strategy.

## Evidence

- `reports/stage_1_framework_reproduction.md`
- `reports/stage_2_six_condition_baselines.md`
- `reports/stage_3_rw_model_comparison.md`
- `reports/stage_4_thermal_multiphysics_extension.md`
- `reports/stage_5_rw_sample_size_study.md`
- `reports/stage_6_full_condition_model_matrix.md`
- `reports/stage_7_measured_temperature_extension.md`
- `reports/full_matrix_small4/summary.json`
- `reports/xjtu_temperature_feature_build.json`

## Acceptance Decision

The Wang 2024 mainline reproduction is accepted as complete for this project phase. The reliable model is the corrected PINN on the original feature set. Thermal branches are documented experimental extensions, not claimed improvements.

The next active project is the NASA/Nascimento 2023 Hybrid Bayesian PINN reproduction, focusing on uncertainty calibration and longer-training verification.
