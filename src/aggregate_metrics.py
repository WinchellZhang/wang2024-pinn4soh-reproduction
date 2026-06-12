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
    rows = [json.loads(path.read_text(encoding="utf-8")) for path in root.rglob("metrics.json")]
    models = sorted({row["model"] for row in rows})
    summary = {}
    for model in models:
        selected = [row for row in rows if row["model"] == model]
        summary[model] = {"runs": len(selected)}
        for metric in ["mse", "mae", "mape", "rmse"]:
            values = np.array([row[metric] for row in selected])
            summary[model][metric] = {
                "mean": float(values.mean()),
                "std": float(values.std(ddof=0)),
            }
    Path(args.out).write_text(json.dumps({"runs": rows, "summary": summary}, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()

