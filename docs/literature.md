# Література (етап 2)

Оригінал + роботи, на які він спирається або які перевіряють його складові, + економічний контекст.
Колонка «Перевірено» — що саме я відкрив і прочитав, а не лише бачив у списку посилань.

| # | Робота | Що зроблено | Головний результат | Роль у проєкті | Перевірено |
|---|---|---|---|---|---|
| 1 | Quinlan, J. R. (1993). Combining Instance-Based and Model-Based Learning. *Proc. ICML 1993*, 236–243. DOI 10.1016/B978-1-55860-307-3.50037-X | 8 методів на 6 датасетах, 10-fold CV | auto-mpg: MAE від 6,53 (середнє) до 2,02 (нейромережа); композит «регресія + сусіди» 2,37 < регресія 2,61 | **Оригінал**, таблиці 1–2 | Повний текст (PDF), таблиці 1–2 і опис методів |
| 2 | Kibler, D., Aha, D. W., & Albert, M. K. (1989). Instance-based prediction of real-valued attributes. *Computational Intelligence*, 5(2). DOI 10.1111/j.1467-8640.1989.tb00315.x | Найближчі сусіди для числової цілі | Метод конкурентний з лінійною регресією без апріорних знань | Основа методу «instances» оригіналу | Анотація, препринт UCI TR 88-07 (eScholarship) |
| 3 | Wang, Y., & Witten, I. H. (1997). Inducing model trees for continuous classes. *Poster papers, 9th ECML*, 128–137 | «Раціональна реконструкція» M5 Quinlan (M5′) | M5′ не гірший за M5; описано деталі, яких бракує в оригіналі | Обґрунтування нашого наближення M5 (лінійні моделі у вузлах + згладжування) | Назва й анотація (Univ. of Waikato); чи є там auto-mpg — не перевіряв |
| 4 | Knittel, C. R. (2011). Automobiles on Steroids: Product Attribute Trade-Offs and Technological Progress in the Automobile Sector. *American Economic Review*, 101(7), 3368–3399 | Регресія ln(mpg) на масу, потужність, рік для авто США 1980–2006 | Якби маса й потужність лишились на рівні 1980 р., економність зросла б майже на 60 %, а не на 15 % | Мотивація і порівняння знаку/масштабу для H4–H5 | Анотація (NBER w15162, AER) |
| 5 | Greene, D. L. (1998). Why CAFE worked. *Energy Policy*, 26(8), 595–613. DOI 10.1016/S0301-4215(98)00016-0 | Огляд стандартів CAFE (з 1978 р.) | Стандарти разом із цінами на пальне пояснюють зростання економності нових авто | Альтернативне пояснення H5 (регулювання), перевірка «до / після 1978» | Анотація (RePEc) |

Джерело числа для мотивації: Energy Policy and Conservation Act (1975) вимагав, щоб середня економність нових легкових авто зросла з ~13 mpg (1974) до 27,5 mpg (1985); перший стандарт CAFE — 18 mpg для 1978 модельного року (U.S. Department of Energy, *Fact #870*; U.S. EIA, *Today in Energy*, 2012).

Дані: Quinlan, R. (1993). *Auto MPG* [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5859H (CC BY 4.0). Початково — бібліотека StatLib (Carnegie Mellon University), 1983 ASA Data Exposition.

Методологія курсу: Clemens, M. A. (2017). The meaning of failed replications. *Journal of Economic Surveys*, 31(1), 326–342.
