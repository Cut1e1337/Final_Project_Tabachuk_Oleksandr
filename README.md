# Фінальний проєкт: реплікація Quinlan (1993) на даних Auto MPG

**Автор:** Табачук Олександр Ігорович, група КН-42 · грудень 2026

## Питання

Чи підтверджується висновок Quinlan (1993), що поєднання моделі з найближчими сусідами прогнозує економність авто точніше, ніж модель сама, і наскільки маса автомобіля пов'язана з витратою пального (л/100 км) для легкових авто 1970–1982 рр. за інших рівних умов (рік моделі, потужність, регіон)?

## Що реплікуємо

Quinlan, J. R. (1993). *Combining Instance-Based and Model-Based Learning.* Proc. 10th International Conference on Machine Learning (ICML), pp. 236–243. DOI 10.1016/B978-1-55860-307-3.50037-X.
**Таблиця 1** (середня абсолютна похибка) і **таблиця 2** (відносна похибка), рядок `auto-mpg`: 8 методів — середнє, 3 сусіди, лінійна регресія, дерева моделей, нейромережа і три композити «модель + сусіди». Плюс переаналіз: OLS з HC3 для витрати в л/100 км.

## Головні результати

| | Результат | Вердикт |
|---|---|---|
| H1 | MAE 5 з 8 методів у межах ±10 % від оригіналу (середнє збіглося точно) | частково |
| H2 | Регресія + сусіди 2,03 < регресія 2,56 mpg, у 20 з 20 розбиттів | підтверджено |
| H3 | Дерева моделей і мережа кращі за сусідів і регресію | підтверджено |
| H4 | +100 кг маси ↔ +0,62 л/100 км [0,53; 0,71] за інших рівних | підтверджено |
| H5 | +1 рік моделі ↔ −0,31 л/100 км [−0,34; −0,27] за тієї ж маси | підтверджено |

Деталі — `docs/report.md`, вердикт — `outputs/tables/verdict.csv`.

## Дані

Auto MPG, UCI Machine Learning Repository, id 9 — https://archive.ics.uci.edu/dataset/9/auto+mpg, DOI 10.24432/C5859H, ліцензія **CC BY 4.0** (вільне використання з посиланням).
`src/download_data.py` завантажує архів, кладе `auto-mpg.data` і `auto-mpg.names` у `data/raw/` і записує `data/raw/SOURCE.json` (URL, дата, SHA-256). Сирі файли не змінюються; очищені дані — `data/processed/auto_mpg_clean.csv`.

## Як запустити

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python run_all.py
```

`run_all.py` по черзі: завантажує дані (якщо їх ще немає) → виконує ноутбуки `01_eda` → `02_replication` → `03_regression` → `04_robustness` (зберігає їх з результатами) → збирає `presentation/presentation.html` (Quarto).
**Час:** ≈ 1 хв на 12-ядерному ноутбуці (ноутбуки ≈ 30 с, презентація ≈ 15 с). `python run_all.py --skip-slides` — без презентації.

Quarto встановлюється разом із пакетом `quarto-cli` з `requirements.txt`; окремо ставити не треба.

## Відтворюваність

- Python 3.12; ключові пакети: pandas 3.1.2, numpy 2.5.5, scikit-learn 1.9.1, statsmodels 0.15.0, scipy 1.18.1, plotly 7.2.0, matplotlib 3.11.2, quarto-cli 1.11.9 (повний список — `requirements.txt`).
- Випадковість: розбиття крос-валідації — `seed = 0…19` (`N_REPEATS = 20`), нейромережа — `random_state = seed`, плацебо і шум — `SEED = 42` (усе в `src/common.py`).
- План аналізу зафіксовано першим комітом git (`docs/analysis_plan.md`) до запуску моделей.

## Структура

```
├── README.md
├── requirements.txt          # pip freeze
├── run_all.py                # повний прогін з нуля
├── data/
│   ├── raw/                  # сирі файли UCI + SOURCE.json (не змінюються)
│   └── processed/            # очищені дані
├── src/
│   ├── download_data.py      # завантаження даних
│   └── common.py             # очищення, методи Quinlan, CV, OLS, збереження таблиць
├── notebooks/
│   ├── 01_eda.ipynb          # паспорт, «Оригінал vs ми», EDA, вади
│   ├── 02_replication.ipynb  # таблиці 1–2 Quinlan, H1–H3, альтернативні пояснення
│   ├── 03_regression.ipynb   # OLS HC3, моделі 1–3, діагностика, VIF
│   └── 04_robustness.ipynb   # стійкість, плацебо, неоднорідність, вердикт
├── outputs/
│   ├── tables/               # усі числа для звіту і слайдів (CSV)
│   └── figures/              # рисунки (PNG)
├── docs/
│   ├── analysis_plan.md      # протокол і гіпотези (до аналізу)
│   ├── literature.md         # література з колонкою «Перевірено»
│   └── report.md             # звіт
└── presentation/
    ├── presentation.qmd      # слайди (Quarto revealjs, числа з outputs/tables)
    ├── presentation.html     # готова презентація (самодостатній файл)
    ├── slides.scss, plotly-header.html
    └── numbers_check.md      # звідки кожне число на слайдах
```

Презентацію відкрити: `presentation/presentation.html` у браузері; **S** — вікно доповідача з нотатками.
