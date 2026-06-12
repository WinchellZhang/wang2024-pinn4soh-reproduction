# Literature Matrix

筛选标准：优先考虑公开可访问、引用/下载热度高、代码或数据可得、适合做 PINN 与电池多物理场复现的论文。

| Priority | Paper | Venue / Year | DOI / Link | Why it matters | Reproduction status |
|---|---|---:|---|---|---|
| 1 | Physics-informed neural network for lithium-ion battery degradation stable modeling and prognosis | Nature Communications, 2024 | https://doi.org/10.1038/s41467-024-48779-z | 热度高，开放获取；PINN4SOH 提供代码和 Zenodo 数据；适合作为第一复现框架。 | Target framework |
| 2 | A physics-informed neural network for battery degradation diagnostics and prognostics | Journal of Power Sources, 2021 | https://doi.org/10.1016/j.jpowsour.2021.230526 | 较早将电池退化机理与神经网络结合的代表作；适合对比退化约束设计。 | Read and compare |
| 3 | Physics-informed neural networks for battery state estimation and degradation modeling | Batteries, 2023 | https://doi.org/10.3390/batteries9020111 | 综述/方法型材料，适合整理 PINN 在电池场景的约束项、损失设计和数据需求。 | Read |
| 4 | Physics-informed neural networks for thermal modeling of lithium-ion batteries | IEEE / thermal battery PINN line | TBD | 用于多物理场扩展：把热方程或热源项并入 SOH/电压预测。 | Search exact version |
| 5 | Physics-informed machine learning for electrochemical-thermal battery modeling | electrochemical-thermal PINN line | TBD | 用于完整复现后的扩展目标，关注 P2D/SPM + thermal coupling。 | Search exact version |

## Notes

- 主线优先不是一次性复现所有论文，而是先把最可复现、数据最完整的 PINN4SOH 跑通。
- 多物理场扩展将在基线跑通后引入，避免一开始同时处理数据、框架和物理方程三类不确定性。

