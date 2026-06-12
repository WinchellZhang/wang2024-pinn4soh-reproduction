# Data and Upstream Resources

Large files are not stored in this Git repository.

## XJTU Battery Dataset

- Official Zenodo record: https://zenodo.org/records/10963339
- Direct download: https://zenodo.org/api/records/10963339/files/Battery%20Dataset.zip/content
- Expected size: `2,438,769,934` bytes
- Expected MD5: `a635cef9678e0de21f9d5c1f78a4342c`
- Local destination: `data/raw/Battery_Dataset.zip`

## PINN4SOH Upstream Archive

- Official Zenodo record: https://zenodo.org/records/11046967
- Direct download: https://zenodo.org/api/records/11046967/files/wang-fujin/PINN4SOH-v1.zip/content
- Expected size: `107,295,050` bytes
- Expected MD5: `3ada7988d92d79ed187126bba375c09b`

The reproduction repository retains the required upstream source files but
excludes the upstream bundled datasets, results, archives, and model weights.

## Paper

- Paper DOI: https://doi.org/10.1038/s41467-024-48779-z
- Open-access PDF: https://www.nature.com/articles/s41467-024-48779-z.pdf

## Automated Download

From PowerShell:

```powershell
.\src\download_resources.ps1 -DownloadLargeDataset
```

Verify the downloaded dataset:

```powershell
Get-FileHash data\raw\Battery_Dataset.zip -Algorithm MD5
```
