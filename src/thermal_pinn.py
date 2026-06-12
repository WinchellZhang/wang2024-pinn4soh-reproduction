import copy
import os

import numpy as np
import torch
import torch.nn as nn
from torch.autograd import grad

from Model.Model import LR_Scheduler, MLP
from utils.util import get_logger


DEVICE = "cuda" if torch.cuda.is_available() else "cpu"


class ThermalPINN(nn.Module):
    """PINN4SOH extension with a latent first-order electro-thermal state."""

    def __init__(self, args):
        super().__init__()
        self.args = args
        os.makedirs(args.save_folder, exist_ok=True)
        self.logger = get_logger(os.path.join(args.save_folder, args.log_dir))
        self.solution = MLP(input_dim=17, output_dim=2, layers_num=3, hidden_dim=60, droupout=0.2).to(DEVICE)
        self.dynamics = MLP(input_dim=36, output_dim=1, layers_num=3, hidden_dim=60, droupout=0.2).to(DEVICE)
        self.log_heat_gain = nn.Parameter(torch.tensor(-2.0, device=DEVICE))
        self.log_cooling = nn.Parameter(torch.tensor(-2.0, device=DEVICE))
        self.optimizer = torch.optim.Adam(self.parameters(), lr=args.warmup_lr)
        self.scheduler = LR_Scheduler(
            self.optimizer, args.warmup_epochs, args.warmup_lr, args.epochs, args.lr, args.final_lr
        )
        self.mse = nn.MSELoss()
        self.relu = nn.ReLU()
        self.best_model = None

    def predict(self, xt):
        return self.solution(xt)[:, :1]

    def forward(self, xt):
        xt.requires_grad_(True)
        x, t = xt[:, :-1], xt[:, -1:]
        state = self.solution(torch.cat((x, t), dim=1))
        soh, theta = state[:, :1], state[:, 1:2]
        soh_t = grad(soh.sum(), t, create_graph=True, only_inputs=True)[0]
        soh_x = grad(soh.sum(), x, create_graph=True, only_inputs=True)[0]
        theta_t = grad(theta.sum(), t, create_graph=True, only_inputs=True)[0]

        # Normalized current mean/std are columns 8 and 9. Their squared magnitude
        # acts as a Joule-heating/load-variability proxy.
        heat_proxy = x[:, 8:9].square() + x[:, 9:10].square()
        heat_gain = torch.nn.functional.softplus(self.log_heat_gain)
        cooling = torch.nn.functional.softplus(self.log_cooling)
        thermal_residual = theta_t - (heat_gain * heat_proxy - cooling * theta)

        degradation_rhs = self.dynamics(torch.cat([xt, soh, soh_x, soh_t, theta], dim=1))
        degradation_residual = soh_t - degradation_rhs
        return soh, theta, degradation_residual, thermal_residual

    def _evaluate(self, loader):
        self.eval()
        true, pred = [], []
        with torch.no_grad():
            for x1, _, y1, _ in loader:
                true.append(y1.numpy())
                pred.append(self.predict(x1.to(DEVICE)).cpu().numpy())
        return np.concatenate(true), np.concatenate(pred)

    def train_model(self, trainloader, validloader, testloader):
        best_valid = float("inf")
        stale = 0
        for epoch in range(1, self.args.epochs + 1):
            self.train()
            totals = []
            for x1, x2, y1, y2 in trainloader:
                x1, x2, y1, y2 = x1.to(DEVICE), x2.to(DEVICE), y1.to(DEVICE), y2.to(DEVICE)
                u1, theta1, f1, thermal1 = self.forward(x1)
                u2, theta2, f2, thermal2 = self.forward(x2)
                data_loss = 0.5 * self.mse(u1, y1) + 0.5 * self.mse(u2, y2)
                pde_loss = 0.5 * f1.square().mean() + 0.5 * f2.square().mean()
                monotonic_loss = self.relu(u2 - u1).mean()
                thermal_loss = 0.5 * thermal1.square().mean() + 0.5 * thermal2.square().mean()
                nonnegative_temp = 0.5 * self.relu(-theta1).mean() + 0.5 * self.relu(-theta2).mean()
                loss = (
                    data_loss
                    + self.args.alpha * pde_loss
                    + self.args.beta * monotonic_loss
                    + self.args.gamma * thermal_loss
                    + self.args.delta * nonnegative_temp
                )
                self.optimizer.zero_grad()
                loss.backward()
                self.optimizer.step()
                totals.append(loss.item())
            self.scheduler.step()
            true_valid, pred_valid = self._evaluate(validloader)
            valid_mse = float(np.mean((true_valid - pred_valid) ** 2))
            self.logger.info("[Train] epoch:%d total loss:%.6f valid MSE:%.8f", epoch, np.mean(totals), valid_mse)
            stale += 1
            if valid_mse < best_valid:
                best_valid = valid_mse
                stale = 0
                self.best_model = copy.deepcopy(self.state_dict())
            if stale > self.args.early_stop:
                break

        self.load_state_dict(self.best_model)
        true, pred = self._evaluate(testloader)
        np.save(os.path.join(self.args.save_folder, "true_label.npy"), true)
        np.save(os.path.join(self.args.save_folder, "pred_label.npy"), pred)
        torch.save(self.best_model, os.path.join(self.args.save_folder, "model.pth"))
        self.logger.handlers.clear()

