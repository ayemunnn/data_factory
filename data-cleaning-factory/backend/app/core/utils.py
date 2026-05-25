import io
import json
from datetime import datetime
from pathlib import Path

import pandas as pd


def read_csv_upload(file_bytes: bytes) -> pd.DataFrame:
    if not file_bytes:
        raise ValueError("Uploaded file is empty.")
    df = pd.read_csv(io.BytesIO(file_bytes))
    if df.empty:
        raise ValueError("CSV contains no data rows.")
    return df


def save_dataframe_csv(df: pd.DataFrame, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False)


def save_json(data: dict, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, default=str), encoding="utf-8")


def generate_timestamped_filename(prefix: str, extension: str) -> str:
    timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S_%f")
    clean_extension = extension.lstrip(".")
    return f"{prefix}_{timestamp}.{clean_extension}"
