"""Повний прогін проєкту з нуля.

1. Завантажує дані (якщо їх ще немає) у data/raw/.
2. Виконує ноутбуки notebooks/01…04 по черзі ("Restart & Run All") і зберігає їх із результатами.
3. Збирає презентацію presentation/presentation.html з presentation/presentation.qmd (Quarto).

Запуск (з кореня проєкту, у активованому .venv):
    python run_all.py              # усе
    python run_all.py --skip-slides  # без збирання презентації
"""
from __future__ import annotations

import importlib.util
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

import nbformat
from nbclient import NotebookClient

ROOT = Path(__file__).resolve().parent
NOTEBOOKS = ["01_eda.ipynb", "02_replication.ipynb", "03_regression.ipynb", "04_robustness.ipynb"]


def run_notebook(name: str) -> None:
    path = ROOT / "notebooks" / name
    nb = nbformat.read(path, as_version=4)
    t0 = time.time()
    NotebookClient(nb, timeout=3600, kernel_name="python3",
                   resources={"metadata": {"path": str(path.parent)}}).execute()
    nbformat.write(nb, path)
    print(f"  {name}: {time.time() - t0:.0f} с")


def main() -> None:
    print("1) Дані")
    subprocess.run([sys.executable, str(ROOT / "src" / "download_data.py")], check=True)

    print("2) Ноутбуки")
    for name in NOTEBOOKS:
        run_notebook(name)

    if "--skip-slides" not in sys.argv:
        print("3) Презентація (Quarto)")
        cmd = "quarto"  # системний Quarto, якщо пакет quarto-cli не встановлено
        # бінарник з pip-пакета quarto-cli (без обгортки Scripts/quarto.exe, яку може блокувати Windows)
        spec = importlib.util.find_spec("quarto_cli")
        if spec and spec.submodule_search_locations:
            exe = Path(list(spec.submodule_search_locations)[0]) / "bin" / ("quarto.exe" if sys.platform == "win32" else "quarto")
            if exe.exists():
                cmd = str(exe)
        # plotly.js підключається один раз у <head> презентації (див. plotly-header.html)
        import plotly
        shutil.copy(Path(plotly.__file__).parent / "package_data" / "plotly.min.js", ROOT / "presentation")
        env = {**os.environ, "QUARTO_PYTHON": sys.executable}
        subprocess.run([cmd, "render", "presentation.qmd"], cwd=ROOT / "presentation", check=True, env=env)
    print("Готово.")


if __name__ == "__main__":
    main()
