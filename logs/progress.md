# Progress Log

本文件是项目恢复入口。每次上下文压缩或重新进入任务时，先阅读本文件，再继续下一步。

## 2026-06-11 23:30 CST - 初始化与文献筛选

总结：
- 在 `pinn_battery_repro/` 下建立论文、数据、源码、报告、日志目录，根目录不放散落文件。
- 主复现目标确定为 Wang et al. 2024 Nature Communications 的 PINN4SOH。
- 论文 DOI：`10.1038/s41467-024-48779-z`。
- 数据 DOI：`10.5281/zenodo.10963339`，原始数据约 2.44GB。

下一步：
- 下载论文、代码和数据。
- 优先跑通公开框架，再进行多物理场扩展。

## 2026-06-12 00:08 CST - 代码和论文获取完成

总结：
- 已下载开放获取论文：`papers/Wang_2024_PINN4SOH_Nature_Communications.pdf`。
- 已下载并校验代码归档：`external/PINN4SOH-v1.zip`，大小 107,295,050 bytes，MD5 为 `3ada7988d92d79ed187126bba375c09b`。
- 已解压代码到 `external/PINN4SOH_src/wang-fujin-PINN4SOH-d26bc1f/`。
- 断点续传器 `src/resumable_download.py` 已验证有效。

下一步：
- 检查代码、数据和环境。
- 启动原始数据后台断点续传。

## 2026-06-12 00:25 CST - 框架检查与复现策略

总结：
- 代码归档已包含 XJTU、HUST、MIT、TJU 四套预处理数据、预训练模型和论文结果。
- XJTU 预处理数据包含 55 个 CSV，约 7.48MB；可不等待 2.44GB 原始数据直接复现框架。
- 原作者入口 `main_XJTU.py` 默认运行 6 个工况、每工况 10 次、每次最多 200 epochs，不适合作为第一次冒烟测试。
- 默认系统 Python 为 3.14.5，未安装 PyTorch；机器有 NVIDIA RTX 3060 Ti 8GB。
- 计划用项目内 Python 3.11 环境与现代 PyTorch 运行原代码。
- 用户规则：若后续关键下载或复现再次失败/超时，在同级建立 `pinn_battery_repro_2`，按相同要求切换到另一篇公开资料完整的论文。

下一步：
- 新增单工况、单实验轻量入口并跑冒烟测试。
- 后台下载原始数据并校验。
- 完成首个基线训练，记录指标和兼容性问题。

## 2026-06-12 00:30 CST - 主线一框架复现成功

总结：
- 创建项目内 Python 3.11 `.venv`，安装 PyTorch 2.12 CPU、NumPy、pandas、scikit-learn 等依赖。
- 为现代 pandas 添加最小兼容补丁：归一化前把特征列显式转为浮点。
- 新增 `src/run_xjtu_reproduction.py`，支持单工况、单实验、小样本复现。
- 2-epoch 冒烟测试成功，覆盖数据加载、三项 PINN 损失、训练、验证、测试与模型保存。
- 20-epoch 2C 小样本基线成功；最佳测试结果：MSE 0.00292349、MAE 0.046732、MAPE 0.048291、RMSE 0.054069。
- 原始 XJTU 数据后台续传已开始，`data/raw/Battery_Dataset.zip.part` 正在增长。
- 因首次后台下载和首次包装训练失败，已按用户规则创建同级二号项目 `pinn_battery_repro_2`。

下一步：
- 扩展到 XJTU 六种工况并做多随机种子实验。
- 等待原始数据下载完成后校验 MD5。
- 对比 MLP/CNN，并设计电化学-热耦合扩展。

## 2026-06-12 00:45 CST - 原始数据续传增强

总结：
- 下载器已增加 `OSError`/连接重置重试支持，Zenodo 主动断开时会保留 `.part` 并自动重试。
- 浏览器核验了 Zenodo 文件名、2.4GB 大小、MD5 和官方下载链接，随后关闭页面。
- 原始 XJTU 数据继续后台续传，不阻塞已完成的预处理数据框架复现。

下一步：
- 下载完成后执行大小与 MD5 校验。
- 从原始 `.mat` 数据重建预处理 CSV，与代码归档中的 CSV 对比。

## 2026-06-12 00:55 CST - 当前恢复状态

总结：
- 主线一的 PINN4SOH 框架和 20-epoch 小样本基线已完成。
- 原始 XJTU 2.44GB 数据仍在后台断点续传，下载进程 PID 记录在 `logs/raw_dataset_download.pid`。
- 当前进度可查看 `logs/raw_dataset_download.out.log`；中断后可重复运行下载器继续。
- 二号 NASA 项目已完成公开数据获取、数据加载、预处理、物理 RNN 与混合训练冒烟。

下一步：
- 主线一原始数据完成后校验 MD5 并复现原始数据预处理。
- 主线一运行六工况、多随机种子与 MLP/CNN 对比。
- 二号实现严格 masked loss，并复现完整训练/评估/Bayesian ensemble。

## 2026-06-12 01:00 CST - 六工况小样本基线完成

总结：
- 完成 XJTU 六种工况各 20 epochs、单训练电池的小样本基线。
- MSE：2C 0.00292349；3C 0.04325604；R2.5 0.00217528；R3 0.00892328；RW 0.09729425；satellite 0.00697209。
- RW 随机工况最困难，适合作为后续热-负载动态多物理场约束的重点。
- 详细结果：`reports/stage_2_six_condition_baselines.md`。

下一步：
- 多随机种子复现与 MLP/CNN 对比。
- 优先针对 RW 工况设计温度感知或负载动态物理约束。
- 等待原始数据完成并校验。

## 2026-06-12 01:10 CST - RW 多种子模型对比与物理损失缺陷

总结：
- 完成 RW 工况、种子 0/1/2、PINN/MLP/CNN 共 9 次对比实验。
- MSE 均值：MLP 0.032451；原 PINN 0.114190；CNN 0.243297。
- 发现原代码单调性 physics loss 使用标签 `relu(y2-y1)`，不依赖模型预测，因此不会产生模型梯度。
- 已将单调性约束修正为归一化预测惩罚 `relu(u2-u1).mean()`。
- 原始对比结果保存在 `reports/stage_3_rw_model_comparison.md` 和 `reports/rw_compare/summary.json`。

下一步：
- 用相同三个种子验证修正后的 PINN。
- 基于修正模型加入热-负载动态约束。
- 保持原始数据续传并完成校验。

## 2026-06-12 01:20 CST - 热-负载多物理场扩展首轮完成

总结：
- 修正 PINN 三种子 RW MSE 均值为 0.105810，较原 PINN 0.114190 小幅改善。
- 实现潜在热状态耦合 PINN：电流均值/标准差构成焦耳热代理，一阶热平衡残差约束潜在温升，退化动力学显式接收温升状态。
- Thermal PINN 三种子 RW MSE 均值为 0.065033，较修正 PINN 改善约 38.5%，较原 PINN 改善约 43.0%。
- Thermal PINN 仍未超过 MLP 的 0.032451，且种子方差较高。
- 详细报告：`reports/stage_4_thermal_multiphysics_extension.md`。

下一步：
- 扫描热损失权重并检查潜在温升轨迹。
- 原始 XJTU 数据完成后使用实测温度替代热代理。
- 完成 MLP/CNN/PINN/Thermal PINN 的更大样本对比。

## 2026-06-12 01:35 CST - RW 样本量研究完成

总结：
- 完成 RW 工况、4 个训练电池、30 epochs、3 个种子的 MLP/修正 PINN/Thermal PINN 对比。
- 修正 PINN MSE 均值 0.001059、标准差 0.000048，优于 MLP 的 0.006224，并显著更稳定。
- 当前 Thermal PINN MSE 均值 0.050107，在更多训练电池下明显退化。
- 结论：热代理在极小样本下具有正则化作用，但数据充分时引入偏差；不能宣称当前热扩展普遍改进。
- 详细报告：`reports/stage_5_rw_sample_size_study.md`。

下一步：
- 将修正 PINN 作为可靠主线，扩展六工况的多种子实验。
- 等待原始数据中的实测温度后重新设计热耦合模型。
- 二号 NASA 项目继续完善 masked loss 和完整评估。

## 2026-06-12 01:25 CST - 六工况三模型完整矩阵完成

总结：
- 完成 6 工况 × 3 模型 × 3 种子，共 54 次实验；每次使用 4 个训练电池、30 epochs。
- 修正 PINN 在 3C 与 RW 工况胜出；MLP 在 2C、R2.5、satellite 胜出；CNN 在 R3 胜出。
- 修正 PINN 在 RW 上优势最明显且最稳定：MSE 均值 0.001059、标准差 0.000048。
- 物理约束并非所有工况都占优，但在复杂/变载工况中价值更明显。
- 详细报告：`reports/stage_6_full_condition_model_matrix.md`；原始汇总：`reports/full_matrix_small4/summary.json`。

下一步：
- 完成原始 XJTU 数据下载、MD5 校验和预处理对照。
- 使用实测温度重新设计热耦合模型。
- 二号 NASA 连接 qMax/R0 与 Bayesian ensemble。

## 2026-06-12 01:30 CST - 原始数据下载进程识别修正

总结：
- 起初将两个 Python 进程误判为并发下载，并删除了约 222MB 残片。
- 后续通过 ParentProcessId 确认：两个进程实际是 uv `.venv` 启动器与其实际 Python 子进程，属于同一个下载任务，并非并发写入。
- 已如实记录此次误判并重新启动下载。
- 新增并修正 `src/start_raw_dataset_download.ps1`：仅检测 `.venv` 启动器进程，避免再次误判父子进程。

下一步：
- 单进程重新下载，完成后执行大小与 MD5 校验。
- 不再手动重复启动下载器，统一使用启动脚本。

## 2026-06-12 10:15 CST - 原始数据续传机制再次增强

总结：
- 原始 XJTU 数据片段保留在 `data/raw/Battery_Dataset.zip.part`，当前约 50.3 MB，未删除已有内容。
- 桌面环境会回收由短命令启动的后台下载进程，因此改用前台长时续传作为下一阶段策略。
- `src/start_raw_dataset_download.ps1` 已增加 PID 文件回退，并可在无 CIM 权限时工作。
- 下载器继续保留 Range 续传、1000 次重试、期望大小和最终 MD5 校验。

下一步：
- 使用长时前台任务从 50.3 MB 继续下载。
- 下载完成后验证大小 2438769934 bytes 与 MD5 `a635cef9678e0de21f9d5c1f78a4342c`。
- 解压原始数据并定位实测温度字段，重建热耦合实验。

## 2026-06-12 10:35 CST - 根目录 XJTU 数据接管完成

总结：
- 在工作区根目录发现 `XJTU/Battery Dataset.zip`，大小为 2438769934 bytes，正是主项目所需的 XJTU 官方原始数据。
- 已执行 MD5 校验，结果为 `A635CEF9678E0DE21F9D5C1F78A4342C`，与官方记录完全一致。
- 已将完整数据移动到 `data/raw/Battery_Dataset.zip`。
- 根目录中的 XJTU 下载日志已移动到 `data/raw/xjtu_download_logs/`。
- 旧的 50.3 MB 断点片段已移动为 `data/raw/xjtu_download_logs/abandoned_Battery_Dataset.zip.part`，不再作为待下载数据。
- 根目录现在只保留 `pinn_battery_repro` 与 `pinn_battery_repro_2` 两个项目文件夹。

下一步：
- 解压 `data/raw/Battery_Dataset.zip` 并检查原始字段，尤其是温度、电流、电压与循环索引。
- 将原始数据预处理结果与 PINN4SOH 仓库自带 CSV 对照。
- 用实测温度替代当前热代理量，重做热-负载多物理场扩展。

## 2026-06-12 18:10 CST - 实测温度扩展完成并判定为负面结果

总结：
- 已将项目目录重命名为 `wang2024_pinn4soh_repro`，二号项目重命名为 `nascimento2023_hybrid_bayesian_pinn_repro`。
- 从官方 XJTU 原始 `.mat` 文件中读取到循环级 `temperature_C`，并生成 55 个带实测温度统计的新 CSV。
- 新 CSV 保留作者 16 个特征，并在 `capacity` 标签前追加 `temperature mean/std/max/rise` 与 `thermal load mean`，保证 dataloader 仍以最后一列为标签。
- 通过容量序列动态对齐原始循环与作者 CSV：2C、3C、R2.5 为精确匹配；R3/RW 有小误差；satellite 误差过大，不用于温度扩展结论。
- 选择 3C 作为简单可信的实测温度扩展工况，因为其对齐误差为 0 且 corrected PINN 在该工况胜出。
- 3C 实测温度 PINN 的最佳 gamma 扫描结果仍显著差于 corrected PINN：MSE 0.066689 vs corrected PINN seed0 MSE 0.001126、三种子均值 0.000943。
- 结论：实测温度扩展已实现和评估，但当前“温度特征 + 潜在温度观测残差”结构不是有效改进，应作为负面实验记录，不采纳为主线模型。
- 详细报告：`reports/stage_7_measured_temperature_extension.md`。

下一步：
- 汇总 Wang 2024 主线完成状态，形成主线验收报告。
- 保留 corrected PINN 作为 Wang 2024 的可靠复现模型。
- 回到 `nascimento2023_hybrid_bayesian_pinn_repro`，完善 Bayesian 路径的校准和长训练实验。

## 2026-06-12 18:20 CST - Wang 2024 主线阶段验收完成

总结：
- 已形成 `reports/stage_8_wang2024_mainline_acceptance.md`。
- Wang 2024 主线已覆盖论文、官方代码、官方 XJTU 原始数据、MD5 校验、框架训练、六工况、三模型、三随机种子、54 次矩阵实验、物理损失缺陷修正与两类热扩展。
- 可靠主模型确定为原始特征上的 corrected PINN；其在复杂 3C 与 RW 工况胜出。
- 潜在热代理与实测温度扩展均已实现和评估，但未证明普遍改进，作为负面/边界实验保留。
- 按“先完成简单复现，再做另一个”的新顺序，Wang 2024 主线现进入阶段完成状态。

下一步：
- 转入 `nascimento2023_hybrid_bayesian_pinn_repro`。
- 优先处理 Bayesian 预测区间过宽问题，开展 prior scale 与训练预算扫描。
- 评估校准覆盖率、区间宽度、MAE/RMSE，并形成 NASA 主线验收报告。
