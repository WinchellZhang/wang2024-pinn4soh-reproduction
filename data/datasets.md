# Dataset Inventory

## XJTU / PINN4SOH battery dataset

- Zenodo record: https://zenodo.org/records/10963339
- DOI: https://doi.org/10.5281/zenodo.10963339
- Paper: https://doi.org/10.1038/s41467-024-48779-z
- File: `Battery Dataset.zip`
- Size: 2,438,769,934 bytes
- Checksum: `md5:a635cef9678e0de21f9d5c1f78a4342c`
- Chemistry: 18650 NCM, LiNi0.5Co0.2Mn0.3O2
- Cells: 55
- Protocols: 6 charging/discharging strategies
- Sampling: 1 Hz

下载策略：
- 先保留元数据与下载脚本。
- 完整 zip 放入 `data/raw/`，不解压到根目录。
- 下载后先校验 MD5，再抽取必要小样本用于框架冒烟测试。

