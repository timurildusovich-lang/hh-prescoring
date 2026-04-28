from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

from .schemas import HistoryRecord


DATA_DIR = Path("data")
HISTORY_PATH = DATA_DIR / "history.jsonl"


def ensure_data_dir() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)


def now_iso() -> str:
    return datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")


def append_history(record: HistoryRecord) -> None:
    ensure_data_dir()
    with HISTORY_PATH.open("a", encoding="utf-8") as f:
        f.write(record.model_dump_json(ensure_ascii=False))
        f.write("\n")


def load_history_df() -> pd.DataFrame:
    if not HISTORY_PATH.exists():
        return pd.DataFrame()
    rows: list[dict] = []
    with HISTORY_PATH.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError:
                continue
    if not rows:
        return pd.DataFrame()
    df = pd.json_normalize(rows)
    return df

