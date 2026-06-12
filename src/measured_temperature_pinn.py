import copy
import os

import numpy as np
import torch
import torch.nn as nn
from torch.autograd import grad

from Model.Model import LR_Scheduler, MLP
from utils.util import get_logger


DEVICE = "cuda" if torch.cuda.is_available() else "cpu"


class MeasuredTemperaturePINN(nn.Module):
    """PINN4SOH extension that uses measured XJTU temperature-cycle features."""

    def __init__(self, args, input_dim):
        super().__init__()
        self.args = args
        self.input_dim = input_dim
        os.makedirs(args.save_folder, exist_ok=True)
        self.logger = get_logger(os.path.join(args.save_folder, args.log_dir))
        self.solution = MLP(input_dim=input_dim, output_dim=2, layers_num=3, hidden_dim=60, droupout=0.2).to(DEVICE)
        self.dynamics = MLP(input_dim=2 * input_dim + 2, output_dim=1, layers_num=3, hidden_dim=60, droupout=0.2).to(DEVICE)
        self.temp_gain = nn.Parameter(torch.tensor(0.0, device=DEVICE))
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

        # Processed CSV layout: 16 original features, 5 measured thermal features,
        # then cycle index as the PINN time coordinate.
        temp_mean = x[:, 16:17]
        temp_rise = x[:, 19:20]
        thermal_load = x[:, 20:21]
        observed_theta = temp_mean + torch.tanh(self.temp_gain) * (0.25 * temp_rise + 0.1 * thermal_load)
        thermal_observation_residual = theta - observed_theta
        thermal_smoothness_residual = theta_t

        degradation_rhs = self.dynamics(torch.cat([xt, soh, soh_x, soh_t, theta], dim=1))
        degradation_residual = soh_t - degradation_rhs
        return soh, theta, degradation_residual, thermal_observation_residual, thermal_smoothness_residual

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
                u1, _, f1, to1, ts1 = self.forward(x1)
                u2, _, f2, to2, ts2 = self.forward(x2)
                data_loss = 0.5 * self.mse(u1, y1) + 0.5 * self.mse(u2, y2)
                pde_loss = 0.5 * f1.square().mean() + 0.5 * f2.square().mean()
                monotonic_loss = self.relu(u2 - u1).mean()
                temp_obs_loss = 0.5 * to1.square().mean() + 0.5 * to2.square().mean()
                temp_smooth_loss = 0.5 * ts1.square().mean() + 0.5 * ts2.square().mean()
                loss = (
                    data_loss
                    + self.args.alpha * pde_loss
                    + self.args.beta * monotonic_loss
                    + self.args.gamma * temp_obs_loss
                    + self.args.delta * temp_smooth_loss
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
