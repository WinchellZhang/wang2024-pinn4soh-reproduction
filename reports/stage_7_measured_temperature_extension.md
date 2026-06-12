# Stage 7: Measured-Temperature Extension

Date: 2026-06-12 CST

## Goal

Use the official XJTU raw `.mat` files to replace the earlier current-only thermal proxy with measured temperature features, then evaluate whether a temperature-aware PINN improves the Wang 2024 PINN4SOH reproduction.

## Raw Data Verification

- Raw archive: `data/raw/Battery_Dataset.zip`
- Size: 2,438,769,934 bytes
- MD5: `A635CEF9678E0DE21F9D5C1F78A4342C`
- The raw `.mat` cycle records include:
  - `voltage_V`
  - `current_A`
  - `capacity_Ah`
  - `power_Wh`
  - `temperature_C`

## Feature Construction

Generated 55 processed XJTU CSV files under:

- `data/processed/xjtu_temperature_features/`

Each file preserves the original PINN4SOH 16 features and appends measured thermal features before the capacity label:

- `temperature mean`
- `temperature std`
- `temperature max`
- `temperature rise`
- `thermal load mean`

The final column remains `capacity`, so the original dataloader target contract is preserved.

## Alignment Audit

The raw cycle count is larger than the author-provided CSV row count because the original preprocessing filters cycles. A chronological dynamic-programming alignment was implemented between the author CSV capacity sequence and raw `charge_capacity_Ah` / `discharge_capacity_Ah`.

- Total files: 55
- Exact capacity-aligned files: 31
- Selected `discharge_capacity_Ah`: 37 files
- Selected `charge_capacity_Ah`: 18 files
- Temperature mean range across processed files: 18.01 C to 35.16 C

Important limitation:

- `2C`, `3C`, and `R2.5` align exactly.
- `R3` and `RW` have small but nonzero alignment errors.
- `satellite` has large alignment errors, up to 0.8176 Ah, so it is not used for measured-temperature training claims.

## 3C Temperature-Aware PINN Evaluation

The 3C condition was selected because:

- It has exact temperature-cycle alignment.
- The corrected PINN already wins the 3C model matrix, making it a meaningful stress test.

Configuration:

- Condition: 3C
- Training batteries: 4
- Epochs: 30
- Seed: 0
- Input dimension: 22
- Compared gamma values: 0, 0.001, 0.01, plus an initial smoke at 0.1

| Model / Setting | Seed | MSE | MAE | RMSE |
| --- | ---: | ---: | ---: | ---: |
| Corrected PINN, original features | 0 | 0.001126 | 0.026969 | 0.033553 |
| Corrected PINN, 3-seed mean | 0-2 | 0.000943 | 0.023841 | 0.030491 |
| Measured-temp PINN, gamma 0 | 0 | 0.074920 | 0.257674 | 0.273716 |
| Measured-temp PINN, gamma 0.001 | 0 | 0.074081 | 0.256050 | 0.272177 |
| Measured-temp PINN, gamma 0.01 | 0 | 0.066689 | 0.234502 | 0.258243 |
| Measured-temp PINN, gamma 0.1 smoke | 0 | 0.097633 | 0.270996 | 0.312463 |

## Conclusion

The measured-temperature extension is now implemented and evaluated on a condition with exact raw-cycle alignment, but the current architecture is not a successful improvement. The extra temperature features and simple latent-temperature observation residual destabilize the otherwise strong corrected PINN.

The robust Wang 2024 reproduction result remains the corrected PINN on the original feature set. The measured-temperature branch should be treated as a negative extension experiment and not as a claimed improvement.

## Next Step

Finish Wang 2024 by documenting the completed main reproduction and the failed-but-informative measured-temperature extension, then move back to the NASA Hybrid Bayesian PINN project for calibration/longer-training cleanup.
