from __future__ import annotations

import ipaddress
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent
Path(ROOT / "outputs" / ".matplotlib").mkdir(parents=True, exist_ok=True)
os.environ.setdefault("MPLBACKEND", "Agg")
os.environ.setdefault("MPLCONFIGDIR", str(ROOT / "outputs" / ".matplotlib"))

import matplotlib.pyplot as plt
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    ConfusionMatrixDisplay,
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler


DATA_DIR = ROOT / "data"
OUTPUT_DIR = ROOT / "outputs"
REPORT_DIR = ROOT / "report"

FIELDS = [
    "ts",
    "uid",
    "id.orig_h",
    "id.orig_p",
    "id.resp_h",
    "id.resp_p",
    "proto",
    "service",
    "duration",
    "orig_bytes",
    "resp_bytes",
    "conn_state",
    "local_orig",
    "local_resp",
    "missed_bytes",
    "history",
    "orig_pkts",
    "orig_ip_bytes",
    "resp_pkts",
    "resp_ip_bytes",
    "tunnel_parents",
    "label",
    "detailed_label",
]

NUMERIC_COLUMNS = [
    "duration",
    "orig_bytes",
    "resp_bytes",
    "missed_bytes",
    "orig_pkts",
    "orig_ip_bytes",
    "resp_pkts",
    "resp_ip_bytes",
    "id.orig_p",
    "id.resp_p",
    "hour",
    "orig_is_private",
    "resp_is_private",
]

CATEGORICAL_COLUMNS = ["proto", "service", "conn_state", "history"]
FEATURE_COLUMNS = NUMERIC_COLUMNS + CATEGORICAL_COLUMNS


def find_conn_logs() -> list[Path]:
    return sorted(DATA_DIR.rglob("conn.log.labeled"))


def scenario_name(path: Path) -> str:
    try:
        return path.parents[1].name
    except IndexError:
        return "unknown"


def is_private_ip(value: object) -> int:
    try:
        return int(ipaddress.ip_address(str(value)).is_private)
    except ValueError:
        return 0


def load_conn_log(path: Path) -> pd.DataFrame:
    df = pd.read_csv(
        path,
        comment="#",
        sep=r"\s+",
        names=FIELDS,
        na_values=["-", "(empty)"],
        engine="python",
    )
    df["scenario"] = scenario_name(path)
    return df


def load_dataset() -> pd.DataFrame:
    logs = find_conn_logs()
    if not logs:
        raise FileNotFoundError(
            "data klasorunde conn.log.labeled bulunamadi. Once IoT-23 loglarini cikarin."
        )

    frames = [load_conn_log(path) for path in logs]
    df = pd.concat(frames, ignore_index=True)
    return df


def prepare_dataset(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.Series]:
    df = df.copy()
    df["label"] = df["label"].astype(str).str.strip()
    df = df[df["label"].isin(["Benign", "Malicious"])]

    numeric_like = NUMERIC_COLUMNS[:10]
    for column in numeric_like:
        df[column] = pd.to_numeric(df[column], errors="coerce")

    df["ts"] = pd.to_numeric(df["ts"], errors="coerce")
    df["hour"] = pd.to_datetime(df["ts"], unit="s", errors="coerce").dt.hour
    df["orig_is_private"] = df["id.orig_h"].apply(is_private_ip)
    df["resp_is_private"] = df["id.resp_h"].apply(is_private_ip)

    for column in CATEGORICAL_COLUMNS:
        df[column] = df[column].fillna("unknown").astype(str)

    x = df[FEATURE_COLUMNS]
    y = (df["label"] == "Malicious").astype(int)
    return x, y


def make_preprocessor() -> ColumnTransformer:
    numeric_pipe = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler()),
        ]
    )
    categorical_pipe = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="most_frequent")),
            ("onehot", OneHotEncoder(handle_unknown="ignore")),
        ]
    )
    return ColumnTransformer(
        transformers=[
            ("num", numeric_pipe, NUMERIC_COLUMNS),
            ("cat", categorical_pipe, CATEGORICAL_COLUMNS),
        ]
    )


def build_models() -> dict[str, Pipeline]:
    return {
        "logistic_regression": Pipeline(
            steps=[
                ("preprocess", make_preprocessor()),
                (
                    "model",
                    LogisticRegression(
                        class_weight="balanced",
                        max_iter=1000,
                        random_state=42,
                    ),
                ),
            ]
        ),
        "random_forest": Pipeline(
            steps=[
                ("preprocess", make_preprocessor()),
                (
                    "model",
                    RandomForestClassifier(
                        class_weight="balanced",
                        n_estimators=120,
                        max_depth=16,
                        n_jobs=-1,
                        random_state=42,
                    ),
                ),
            ]
        ),
    }


def evaluate_model(name: str, model: Pipeline, x_test: pd.DataFrame, y_test: pd.Series) -> dict[str, float]:
    predictions = model.predict(x_test)
    report_text = classification_report(
        y_test,
        predictions,
        target_names=["Benign", "Malicious"],
        zero_division=0,
    )
    (REPORT_DIR / f"{name}_classification_report.txt").write_text(report_text, encoding="utf-8")

    cm = confusion_matrix(y_test, predictions)
    disp = ConfusionMatrixDisplay(cm, display_labels=["Benign", "Malicious"])
    disp.plot(cmap="Blues", values_format="d")
    plt.title(f"{name} confusion matrix")
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / f"{name}_confusion_matrix.png", dpi=150)
    plt.close()

    return {
        "model": name,
        "accuracy": accuracy_score(y_test, predictions),
        "precision": precision_score(y_test, predictions, zero_division=0),
        "recall": recall_score(y_test, predictions, zero_division=0),
        "f1": f1_score(y_test, predictions, zero_division=0),
    }


def save_dataset_summary(df: pd.DataFrame) -> None:
    summary = (
        df.groupby(["scenario", "label"], dropna=False)
        .size()
        .reset_index(name="count")
        .sort_values(["scenario", "label"])
    )
    summary.to_csv(REPORT_DIR / "dataset_summary.csv", index=False)

    label_counts = df["label"].value_counts()
    label_counts.plot(kind="bar", color=["#2f6f73", "#b4443f"])
    plt.title("Label distribution")
    plt.xlabel("Label")
    plt.ylabel("Connection count")
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / "label_distribution.png", dpi=150)
    plt.close()


def main() -> None:
    OUTPUT_DIR.mkdir(exist_ok=True)
    REPORT_DIR.mkdir(exist_ok=True)

    print("IoT-23 conn.log.labeled dosyalari okunuyor...")
    df = load_dataset()
    save_dataset_summary(df)

    x, y = prepare_dataset(df)
    if y.nunique() < 2:
        raise ValueError("Model egitmek icin hem Benign hem Malicious kayitlari gerekli.")

    x_train, x_test, y_train, y_test = train_test_split(
        x,
        y,
        test_size=0.25,
        stratify=y,
        random_state=42,
    )

    results = []
    for name, model in build_models().items():
        print(f"{name} egitiliyor...")
        model.fit(x_train, y_train)
        results.append(evaluate_model(name, model, x_test, y_test))

    metrics = pd.DataFrame(results).sort_values("f1", ascending=False)
    metrics.to_csv(REPORT_DIR / "model_metrics.csv", index=False)

    best = metrics.iloc[0]
    print("\nEgitim tamamlandi.")
    print(metrics.to_string(index=False))
    print(f"\nEn iyi model: {best['model']} (F1={best['f1']:.4f})")
    print(f"Ciktilar: {OUTPUT_DIR}")
    print(f"Rapor dosyalari: {REPORT_DIR}")


if __name__ == "__main__":
    main()
