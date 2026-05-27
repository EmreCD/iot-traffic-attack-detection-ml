# IoT Traffic Attack Detection with Machine Learning

This repository contains a machine learning pipeline for detecting malicious IoT
network traffic using flow records from the CTU-IoT-23 dataset. The project
trains and evaluates Logistic Regression and Random Forest models on labeled
Zeek/Bro connection logs.

## Repository Structure

```text
.
├── main.py                 # Data loading, preprocessing, training, evaluation
├── docs/
│   └── PROJECT_REPORT.md   # Project report in Markdown format
├── requirements.txt        # Python dependencies
└── .gitignore              # Excludes dataset, virtualenv, and generated files
```

Generated folders such as `data/`, `outputs/`, and `report/` are not committed
to Git. They are created or filled locally when you run the project.

## Dataset

Dataset name: **CTU-IoT-23**

Official source:

```text
https://www.stratosphereips.org/datasets-iot23
```

Download the full dataset archive from the official source. The file used while
developing this project was:

```text
iot_23_datasets_full.tar.gz
```

The full archive is large, so it should not be uploaded to GitHub.

## Preparing the Dataset

After downloading `iot_23_datasets_full.tar.gz`, place it anywhere on your
computer. On Windows, for example:

```powershell
C:\Users\<your-user>\Downloads\iot_23_datasets_full.tar.gz
```

Create the local data folder:

```powershell
New-Item -ItemType Directory -Force -Path data
```

Extract the three flow files used by this project:

```powershell
tar -xzf C:\Users\<your-user>\Downloads\iot_23_datasets_full.tar.gz -C data `
  opt/Malware-Project/BigDataset/IoTScenarios/CTU-IoT-Malware-Capture-20-1/bro/conn.log.labeled `
  opt/Malware-Project/BigDataset/IoTScenarios/CTU-IoT-Malware-Capture-21-1/bro/conn.log.labeled `
  opt/Malware-Project/BigDataset/IoTScenarios/CTU-IoT-Malware-Capture-3-1/bro/conn.log.labeled
```

The training script searches recursively under `data/` for files named
`conn.log.labeled`, so you can add more CTU-IoT-23 scenarios later by extracting
additional `conn.log.labeled` files into the same folder.

## Setup

Create and activate a virtual environment:

```powershell
python -m venv venv
venv\Scripts\activate
```

Install dependencies:

```powershell
pip install -r requirements.txt
```

## Run

Train and evaluate the models:

```powershell
python main.py
```

Or run with the virtual environment Python directly:

```powershell
venv\Scripts\python.exe main.py
```

## Generated Outputs

After running `main.py`, the project creates:

```text
report/dataset_summary.csv
report/model_metrics.csv
report/*_classification_report.txt
outputs/label_distribution.png
outputs/*_confusion_matrix.png
```

These files are generated locally and ignored by Git.

## Current Results

Using the three selected CTU-IoT-23 scenarios:

| Model | Accuracy | Precision | Recall | F1-score |
| --- | ---: | ---: | ---: | ---: |
| Logistic Regression | 0.999975 | 1.000000 | 0.999974 | 0.999987 |
| Random Forest | 0.999975 | 1.000000 | 0.999974 | 0.999987 |

## Notes

- Do not commit `data/`, `outputs/`, `report/`, or `venv/`.
- Do not upload the CTU-IoT-23 archive to GitHub.
- If the dataset path is different on your machine, update the extraction
  command accordingly.
