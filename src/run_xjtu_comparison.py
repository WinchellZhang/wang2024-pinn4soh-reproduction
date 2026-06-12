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

from Model.Compare_Models import CNN, MLP  # noqa: E402
from Model.Model import LR_Scheduler  # noqa: E402
from dataloader.dataloader import XJTUdata  # noqa: E402


def set_seed(seed):
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)


def build_loaders(args):
    root = UPSTREAM_ROOT / "data" / "XJTU data"
    data = XJTUdata(root=str(root), args=args)
    train_files, test_files = [], []
    for filename in os.listdir(root):
        if args.batch in filename:
            path = str(root / filename)
            (test_files if "4" in filename or "8" in filename else train_files).append(path)
    if args.small_sample:
        train_files = train_files[: args.small_sample]
    train = data.read_all(specific_path_list=train_files)
    test = data.read_all(specific_path_list=test_files)
    return train["train_2"], train["valid_2"], test["test_3"]


def evaluate(model, loader, device):
    model.eval()
    true, pred = [], []
    with torch.no_grad():
        for x1, _, y1, _ in loader:
            true.append(y1.numpy())
            pred.append(model(x1.to(device)).cpu().numpy())
    true = np.concatenate(true)
    pred = np.concatenate(pred)
    return true, pred


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", choices=["MLP", "CNN"], required=True)
    parser.add_argument("--batch", default="RW", choices=["2C", "3C", "R2.5", "R3", "RW", "satellite"])
    parser.add_argument("--epochs", type=int, default=20)
    parser.add_argument("--early_stop", type=int, default=10)
    parser.add_argument("--warmup_epochs", type=int, default=1)
    parser.add_argument("--batch_size", type=int, default=256)
    parser.add_argument("--small_sample", type=int, default=1)
    parser.add_argument("--normalization_method", default="min-max")
    parser.add_argument("--warmup_lr", type=float, default=0.002)
    parser.add_argument("--lr", type=float, default=0.01)
    parser.add_argument("--final_lr", type=float, default=0.0002)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--save_folder", required=True)
    parser.add_argument("--log_dir", default="training.log")
    args = parser.parse_args()

    set_seed(args.seed)
    output = Path(args.save_folder)
    output.mkdir(parents=True, exist_ok=True)
    train, valid, test = build_loaders(args)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = (MLP() if args.model == "MLP" else CNN()).to(device)
    optimizer = torch.optim.Adam(model.parameters(), lr=args.warmup_lr)
    scheduler = LR_Scheduler(optimizer, args.warmup_epochs, args.warmup_lr, args.epochs, args.lr, args.final_lr)
    loss_fn = torch.nn.MSELoss()
    best_state, best_valid, stale = None, float("inf"), 0

    for _epoch in range(1, args.epochs + 1):
        model.train()
        for x1, _, y1, _ in train:
            optimizer.zero_grad()
            loss = loss_fn(model(x1.to(device)), y1.to(device))
            loss.backward()
            optimizer.step()
        scheduler.step()
        true_valid, pred_valid = evaluate(model, valid, device)
        valid_mse = metrics.mean_squared_error(true_valid, pred_valid)
        stale += 1
        if valid_mse < best_valid:
            best_valid = valid_mse
            best_state = {key: value.detach().cpu().clone() for key, value in model.state_dict().items()}
            stale = 0
        if stale > args.early_stop:
            break

    model.load_state_dict(best_state)
    true, pred = evaluate(model, test, device)
    np.save(output / "true_label.npy", true)
    np.save(output / "pred_label.npy", pred)
    torch.save(best_state, output / "model.pth")
    result = {
        "model": args.model,
        "batch": args.batch,
        "seed": args.seed,
        "mse": float(metrics.mean_squared_error(true, pred)),
        "mae": float(metrics.mean_absolute_error(true, pred)),
        "mape": float(metrics.mean_absolute_percentage_error(true, pred)),
        "rmse": float(np.sqrt(metrics.mean_squared_error(true, pred))),
    }
    (output / "metrics.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result))


if __name__ == "__main__":
    main()

