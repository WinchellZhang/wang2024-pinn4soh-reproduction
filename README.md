# Wang 2024 PINN4SOH Reproduction

Controlled reproduction of Wang et al. (2024), *Physics-informed neural
network for lithium-ion battery degradation stable modeling and prognosis*.

## Status

- PINN4SOH training, validation, testing, and metric export reproduced.
- Six XJTU operating conditions evaluated.
- PINN, MLP, and CNN compared across three random seeds (54 runs).
- Upstream monotonic-loss defect identified and corrected.
- Latent thermal-proxy and measured-temperature extensions evaluated.

This is a framework and controlled-experiment reproduction. It is not an
exact recreation of every training budget, table, and figure in the paper.

## Data

Large datasets, downloaded archives, papers, model weights, and generated
arrays are intentionally excluded from Git. See [DATA_DOWNLOADS.md](DATA_DOWNLOADS.md).

## Environment

The validated local environment uses Python 3.11 and a compatible current
PyTorch stack. Install dependencies with:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## Minimal Run

Download the PINN4SOH source archive/data as described in
`DATA_DOWNLOADS.md`, then run:

```powershell
.\.venv\Scripts\python.exe src\run_xjtu_reproduction.py --batch 2C --epochs 2 --small_sample 1
```

See `reports/stage_8_wang2024_mainline_acceptance.md` and
`reports/completion_audit_professional_zh.md` for the acceptance scope and
known limitations.
