import argparse
import json
import re
import sys
import zipfile
from io import BytesIO
from pathlib import Path

import numpy as np
import pandas as pd
import scipy.io as sio


PROJECT_ROOT = Path(__file__).resolve().parents[1]
UPSTREAM_XJTU = (
    PROJECT_ROOT
    / "external"
    / "PINN4SOH_src"
    / "wang-fujin-PINN4SOH-d26bc1f"
    / "data"
    / "XJTU data"
)


def batch_for_name(name):
    if name.startswith("2C_"):
        return "Batch-1"
    if name.startswith("3C_"):
        return "Batch-2"
    if name.startswith("R2.5_"):
        return "Batch-3"
    if name.startswith("R3_"):
        return "Batch-4"
    if name.startswith("RW_"):
        return "Batch-5"
    if name.startswith("Sim_satellite_"):
        return "Batch-6"
    raise ValueError(f"Cannot infer batch for {name}")


def raw_mat_path(csv_name):
    stem = csv_name.removesuffix(".csv")
    return f"Battery Dataset/{batch_for_name(csv_name)}/{stem}.mat"


def safe_stat(values, fn, default=0.0):
    values = np.asarray(values, dtype=float)
    values = values[np.isfinite(values)]
    return float(fn(values)) if values.size else default


def cycle_temperature_features(cycle):
    temperature = np.asarray(cycle["temperature_C"], dtype=float)
    current = np.asarray(cycle["current_A"], dtype=float)
    valid = np.isfinite(temperature)
    if not valid.any():
        temperature = np.array([np.nan])
        current = np.array([np.nan])
    return {
        "temperature mean": safe_stat(temperature, np.nanmean),
        "temperature std": safe_stat(temperature, np.nanstd),
        "temperature max": safe_stat(temperature, np.nanmax),
        "temperature rise": safe_stat(temperature, np.nanmax) - safe_stat(temperature, np.nanmin),
        "thermal load mean": safe_stat(np.square(current) * temperature, np.nanmean),
    }


def match_cycles(source_capacity, raw_capacity):
    """Align filtered CSV capacity to raw cycles while preserving chronological order."""
    source = np.asarray(source_capacity, dtype=float)
    raw = np.asarray(raw_capacity, dtype=float)
    rows, cols = len(source), len(raw)
    cost = np.empty((rows + 1, cols + 1), dtype=float)
    take = np.zeros((rows + 1, cols + 1), dtype=bool)
    cost[0, :] = 0.0
    cost[1:, 0] = np.inf
    for i in range(1, rows + 1):
        match_cost = cost[i - 1, :-1] + np.abs(source[i - 1] - raw)
        row = np.minimum.accumulate(match_cost)
        cost[i, 1:] = row
        cost[i, 0] = np.inf
        take[i, 1:] = match_cost <= np.r_[np.inf, row[:-1]]
    indices = []
    i, j = rows, cols
    while i:
        if take[i, j]:
            indices.append(j - 1)
            i -= 1
            j -= 1
        else:
            j -= 1
        if j < 0:
            raise ValueError("Capacity sequence alignment failed")
    return list(reversed(indices))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--zip", default=str(PROJECT_ROOT / "data" / "raw" / "Battery_Dataset.zip"))
    parser.add_argument("--out", default=str(PROJECT_ROOT / "data" / "processed" / "xjtu_temperature_features"))
    args = parser.parse_args()

    output_root = Path(args.out)
    output_root.mkdir(parents=True, exist_ok=True)
    report = []
    with zipfile.ZipFile(args.zip) as archive:
        for csv_path in sorted(UPSTREAM_XJTU.glob("*.csv")):
            entry = raw_mat_path(csv_path.name)
            raw = sio.loadmat(BytesIO(archive.read(entry)), simplify_cells=True)
            cycles = raw["data"]
            source = pd.read_csv(csv_path)
            capacity_candidates = {
                key: np.asarray(raw["summary"][key], dtype=float)
                for key in ("charge_capacity_Ah", "discharge_capacity_Ah")
            }
            alignments = {}
            for key, candidate in capacity_candidates.items():
                indices = match_cycles(source["capacity"], candidate)
                errors = np.abs(candidate[indices] - source["capacity"].to_numpy())
                alignments[key] = (float(errors.mean()), indices, errors)
            capacity_source, (_, matched_indices, matching_error) = min(
                alignments.items(), key=lambda item: item[1][0]
            )
            matched_cycles = [cycles[index] for index in matched_indices]
            features = pd.DataFrame([cycle_temperature_features(cycle) for cycle in matched_cycles])
            source = source.reset_index(drop=True)
            merged = pd.concat([source.iloc[:, :-1], features, source.iloc[:, -1:]], axis=1)
            merged.to_csv(output_root / csv_path.name, index=False)
            report.append(
                {
                    "file": csv_path.name,
                    "raw_cycles": len(cycles),
                    "source_rows": int(len(source)),
                    "written_rows": int(len(merged)),
                    "first_matched_cycle": int(matched_indices[0]),
                    "last_matched_cycle": int(matched_indices[-1]),
                    "capacity_source": capacity_source,
                    "max_capacity_match_error": float(matching_error.max()),
                    "mean_capacity_match_error": float(matching_error.mean()),
                    "temperature_mean_min": float(features["temperature mean"].min()),
                    "temperature_mean_max": float(features["temperature mean"].max()),
                }
            )

    report_path = PROJECT_ROOT / "reports" / "xjtu_temperature_feature_build.json"
    report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps({"files": len(report), "output": str(output_root), "report": str(report_path)}))


if __name__ == "__main__":
    main()
