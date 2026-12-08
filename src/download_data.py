"""Завантаження датасету Auto MPG (UCI Machine Learning Repository, id 9) у data/raw/.

Сирі файли не змінюються: усі перетворення робить код у src/common.py та notebooks/.
Якщо файли вже є і контрольні суми збігаються, повторне завантаження пропускається.

Запуск:  python src/download_data.py
"""
from __future__ import annotations

import hashlib
import io
import json
import sys
import zipfile
from datetime import datetime, timezone
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
URL = "https://archive.ics.uci.edu/static/public/9/auto+mpg.zip"
FILES = ["auto-mpg.data", "auto-mpg.names"]
MANIFEST = RAW / "SOURCE.json"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def already_ok() -> bool:
    if not MANIFEST.exists():
        return False
    info = json.loads(MANIFEST.read_text(encoding="utf-8"))
    return all((RAW / f).exists() and sha256(RAW / f) == info["sha256"].get(f) for f in FILES)


def main() -> None:
    RAW.mkdir(parents=True, exist_ok=True)
    if already_ok():
        print("data/raw уже містить перевірені файли — завантаження пропущено.")
        return

    print(f"Завантажую {URL} ...")
    resp = requests.get(URL, timeout=60)
    resp.raise_for_status()
    archive = zipfile.ZipFile(io.BytesIO(resp.content))
    for name in FILES:
        (RAW / name).write_bytes(archive.read(name))

    manifest = {
        "dataset": "Auto MPG (UCI Machine Learning Repository, id 9)",
        "creator": "R. Quinlan (1993), дані CMU StatLib / 1983 ASA Data Exposition",
        "doi": "10.24432/C5859H",
        "license": "CC BY 4.0",
        "url": URL,
        "downloaded_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "sha256": {f: sha256(RAW / f) for f in FILES},
    }
    MANIFEST.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    print("Готово:", ", ".join(FILES))


if __name__ == "__main__":
    sys.exit(main())
