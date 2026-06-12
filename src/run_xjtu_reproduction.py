import argparse
import json
import os
import random
import sys
from pathlib import Path

import numpy as np
import torch
from sklearn import metrics


PROJECT_ROOT = Path(__file__).resolve().parents[1]
UPSTREAM_ROOT = PROJECT_ROOT / "external" / "PINN4SOH_src" / "wang-fujin-PINN4SOH-d26bc1f"
sys.path.insert(0, str(UPSTREAM_ROOT))

from Model.Model import PINN  # noqa: E402
from dataloader.dataloader import XJTUdata  # noqa: E402


def set_seed(seed):
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)


def save_metrics(save_folder, seed, model_name):
    folder = Path(save_folder)
    true = np.load(folder / "true_label.npy")
    pred = np.load(folder / "pred_label.npy")
    result = {
        "model": model_name,
        "seed": seed,
        "mse": float(metrics.mean_squared_error(true, pred)),
        "mae": float(metrics.mean_absolute_error(true, pred)),
        "mape": float(metrics.mean_absolute_percentage_error(true, pred)),
        "rmse": float(np.sqrt(metrics.mean_squared_error(true, pred))),
    }
    (folder / "metrics.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    return result


def build_loaders(args):
    root = UPSTREAM_ROOT / "data" / "XJTU data"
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


def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument("--batch", default="2C", choices=["2C", "3C", "R2.5", "R3", "RW", "satellite"])
    parser.add_argument("--epochs", type=int, default=2)
    parser.add_argument("--early_stop", type=int, default=3)
    parser.add_argument("--warmup_epochs", type=int, default=1)
    parser.add_argument("--batch_size", type=int, default=256)
    parser.add_argument("--small_sample", type=int, default=1)
    parser.add_argument("--normalization_method", default="min-max")
    parser.add_argument("--warmup_lr", type=float, default=0.002)
    parser.add_argument("--lr", type=float, default=0.01)
    parser.add_argument("--final_lr", type=float, default=0.0002)
    parser.add_argument("--lr_F", type=float, default=0.001)
    parser.add_argument("--F_layers_num", type=int, default=3)
    parser.add_argument("--F_hidden_dim", type=int, default=60)
    parser.add_argument("--alpha", type=float, default=0.7)
    parser.add_argument("--beta", type=float, default=20)
    parser.add_argument("--save_folder", default=str(PROJECT_ROOT / "reports" / "smoke_xjtu"))
    parser.add_argument("--log_dir", default="training.log")
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--model_name", default="PINN_FIXED")
    return parser.parse_args()


def main():
    args = parse_args()
    set_seed(args.seed)
    Path(args.save_folder).mkdir(parents=True, exist_ok=True)
    train, valid, test = build_loaders(args)
    model = PINN(args)
    model.Train(trainloader=train, validloader=valid, testloader=test)
    result = save_metrics(args.save_folder, args.seed, args.model_name)
    print(f"Completed XJTU reproduction run. Results: {args.save_folder}")
    print(json.dumps(result))


if __name__ == "__main__":
    main()
