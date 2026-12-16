"""Write scraped records to CSV or JSON."""
from __future__ import annotations

import csv
import json
from pathlib import Path


def to_json(records: list[dict], path: str | Path) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8")
    return path


def to_csv(records: list[dict], path: str | Path) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fields = sorted({k for r in records for k in r})
    with path.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        for r in records:
            w.writerow({k: "|".join(v) if isinstance(v, list) else v for k, v in r.items()})
    return path


def export(records: list[dict], path: str | Path) -> Path:
    suffix = Path(path).suffix.lower()
    if suffix == ".json":
        return to_json(records, path)
    if suffix == ".csv":
        return to_csv(records, path)
    raise ValueError(f"unsupported export format: {suffix} (use .csv or .json)")
