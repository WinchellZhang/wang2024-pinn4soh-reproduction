import argparse
import json
import os
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
UPSTREAM_ROOT = PROJECT_ROOT / "external" / "PINN4SOH_src" / "wang-fujin-PINN4SOH-d26bc1f"
sys.path.insert(0, str(UPSTREAM_ROOT))
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from dataloader.dataloader import XJTUdata  # noqa: E402
from measured_temperature_pinn import MeasuredTemperaturePINN  # noqa: E402
from run_xjtu_reproduction import save_metrics, set_seed  # noqa: E402


def build_loaders(args):
    root = PROJECT_ROOT / "data" / "processed" / "xjtu_temperature_features"
    data = XJTUdata(root=str(root), args=args)
    train_files = []
    test_files = []
    for filename in os.listdir(root):
        if args.batch in filename:
            path = str(root / filename)
            if "4" in filename or "8" in filename:
                test_files.append(path)
            else:
                train_files.append(path)
    if args.small_sample:
        train_files = train_files[: args.small_sample]
    train = data.read_all(specific_path_list=train_files)
    test = data.read_all(specific_path_list=test_files)
    return train["train_2"], train["valid_2"], test["test_3"]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--batch", default="3C", choices=["2C", "3C", "R2.5", "R3", "RW", "satellite"])
    parser.add_argument("--epochs", type=int, default=30)
    parser.add_argument("--early_stop", type=int, default=10)
    parser.add_argument("--warmup_epochs", type=int, default=1)
    parser.add_argument("--batch_size", type=int, default=256)
    parser.add_argument("--small_sample", type=int, default=4)
    parser.add_argument("--normalization_method", default="min-max")
    parser.add_argument("--warmup_lr", type=float, default=0.002)
    parser.add_argument("--lr", type=float, default=0.01)
    parser.add_argument("--final_lr", type=float, default=0.0002)
    parser.add_argument("--alpha", type=float, default=0.7)
    parser.add_argument("--beta", type=float, default=20.0)
    parser.add_argument("--gamma", type=float, default=0.1)
    parser.add_argument("--delta", type=float, default=0.01)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--save_folder", required=True)
    parser.add_argument("--log_dir", default="training.log")
    args = parser.parse_args()

    set_seed(args.seed)
    Path(args.save_folder).mkdir(parents=True, exist_ok=True)
    train, valid, test = build_loaders(args)
    input_dim = next(iter(train))[0].shape[1]
    model = MeasuredTemperaturePINN(args, input_dim=input_dim)
    model.train_model(train, valid, test)
    result = save_metrics(args.save_folder, args.seed, "MEASURED_TEMPERATURE_PINN")
    result["batch"] = args.batch
    result["input_dim"] = input_dim
    Path(args.save_folder, "metrics.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result))


if __name__ == "__main__":
    main()
