import argparse
import json
from pathlib import Path

import numpy as np


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("root")
    parser.add_argument("--out", required=True)
    args = parser.parse_args()

    root = Path(args.root)
    rows = []
    for path in root.rglob("metrics.json"):
        row = json.loads(path.read_text(encoding="utf-8"))
        relative = path.relative_to(root).parts
        row["batch"] = relative[0]
        rows.append(row)

    summary = {}
    for batch in sorted({row["batch"] for row in rows}):
        summary[batch] = {}
        for model in sorted({row["model"] for row in rows if row["batch"] == batch}):
            selected = [row for row in rows if row["batch"] == batch and row["model"] == model]
            summary[batch][model] = {"runs": len(selected)}
            for metric in ["mse", "mae", "mape", "rmse"]:
                values = np.array([row[metric] for row in selected])
                summary[batch][model][metric] = {
                    "mean": float(values.mean()),
                    "std": float(values.std(ddof=0)),
                }
        summary[batch]["winner_by_mse"] = min(
            (model for model in summary[batch] if model != "winner_by_mse"),
            key=lambda model: summary[batch][model]["mse"]["mean"],
        )

    Path(args.out).write_text(json.dumps({"runs": rows, "summary": summary}, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()

