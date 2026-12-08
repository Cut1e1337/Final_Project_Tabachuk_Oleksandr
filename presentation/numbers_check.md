# Перевірка чисел у презентації

Числа на слайдах підставляються кодом з `outputs/tables/*.csv` (inline `{python}` у `presentation.qmd`) — вручну не вписано жодного числа результатів. Числа в нотатках доповідача і `speech.md` написано текстом, тому їх звірено з тими самими таблицями нижче (після останнього прогону `run_all.py`).

| Число | Слайд | Файл → поле |
|---|---|---|
| 12,9 → 27,5 mpg; 18 mpg (1978) | 1 | facts.csv → mpg_1974_us_fleet, cafe_1985, cafe_1978 |
| 17,7 → 31,7 mpg; 1530 → 1113 кг | 1 | facts.csv → data_mpg_1970/1982, data_kg_1970/1982 |
| ~60 % і 15 % (Knittel) | 1 | facts.csv → knittel_counterfactual, knittel_actual |
| 2,61 / 2,37 і вся табл. 1 оригіналу | 2 | replication_table1.csv → mae_original |
| R² 0,69 і 0,78 | 5 | corr.csv → (weight_kg, mpg)², (weight_kg, l100)² |
| 5 з 8; 6,53 vs 6,53; 2,35 vs 2,72 (−14 %) | 7 | replication_table1.csv → within_10pct, mae, mae_original, diff_pct |
| 6 з 7 поза діапазоном | 7 (нотатки) | replication_table1.csv → orig_in_range |
| 2,56 / 2,35 / 2,20 / 2,03; 20 з 20; виграш 0,53 | 8 | h2_alternative_average.csv; h2_summary.csv → n_better, n_significant, mean_diff |
| −0,02 (0 з 20), −0,13 (10 з 20) | 8 (нотатки) | h2_summary.csv → mean_diff, n_significant |
| 2,18; 2,02; 1,98; ~65 %; 0,21 | 9 | h3_alternative_l100.csv; replication_table1.csv; h3_order.csv |
| 0,90 / 0,80 / 0,62; −0,33 / −0,31; 0,19; R² 0,784 / 0,874 / 0,884 | 10 | reg_main.csv, reg_main_wide.csv |
| ≈ 92 л на рік; −3,7 л/100 км | 10 | reg_practical.csv |
| −4,8; −3,9; −0,2; −0,54; −0,32 | 11 | reg_origin_path.csv |
| 0,57–0,66; еластичність 0,78; 9 з 9 | 12 | robustness.csv → coef, sign_ok, ci_excludes_0 |
| 0,07; 0,62; 0,000; p = 0,95; 2,56 → 2,56 | 13 | placebo_permutation.csv; placebo_noise.csv |
| вердикти H1–H5 | 14 | verdict.csv |
| VIF ≤ 4,9; Бройш–Паган p < 0,001 | B3 | vif.csv; reg_diagnostics.csv |
| 0,66 / 0,41 / 0,45; −0,10; −0,11; p = 0,37 і 0,25 | B4 | heterogeneity_by_origin.csv; heterogeneity.csv |
| відносна похибка (табл. 2) | B2 | replication_table2.csv |

Як перевірити: `python run_all.py` перераховує всі таблиці й перезбирає слайди; числа на слайдах оновляться автоматично.
