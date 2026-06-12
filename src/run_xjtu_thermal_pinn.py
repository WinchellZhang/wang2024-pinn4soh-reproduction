import argparse
import json
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
UPSTREAM_ROOT = PROJECT_ROOT / "external" / "PINN4SOH_src" / "wang-fujin-PINN4SOH-d26bc1f"
sys.path.insert(0, str(UPSTREAM_ROOT))
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from run_xjtu_reproduction import build_loaders, save_metrics, set_seed  # noqa: E402
from thermal_pinn import ThermalPINN  # noqa: E402


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--batch", default="RW")
    parser.add_argument("--epochs", type=int, default=20)
    parser.add_argument("--early_stop", type=int, default=10)
    parser.add_argument("--warmup_epochs", type=int, default=1)
    parser.add_argument("--batch_size", type=int, default=256)
    parser.add_argument("--small_sample", type=int, default=1)
    parser.add_argument("--normalization_method", default="min-max")
    parser.add_argument("--warmup_lr", type=float, default=0.002)
    parser.add_argument("--lr", type=float, default=0.01)
    parser.add_argument("--final_lr", type=float, default=0.0002)
    parser.add_argument("--alpha", type=float, default=0.7)
    parser.add_argument("--beta", type=float, default=20)
    parser.add_argument("--gamma", type=float, default=1.0)
    parser.add_argument("--delta", type=float, default=0.1)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--save_folder", required=True)
    parser.add_argument("--log_dir", default="training.log")
    args = parser.parse_args()

    set_seed(args.seed)
    Path(args.save_folder).mkdir(parents=True, exist_ok=True)
    train, valid, test = build_loaders(args)
    model = ThermalPINN(args)
    model.train_model(train, valid, test)
    result = save_metrics(args.save_folder, args.seed, "THERMAL_PINN")
    print(json.dumps(result))


if __name__ == "__main__":
    main()

