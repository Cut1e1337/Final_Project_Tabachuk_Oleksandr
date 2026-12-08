"""Спільні функції: шляхи, завантаження й очищення даних, методи Quinlan (1993), метрики, OLS.

Усі ноутбуки імпортують цей модуль, тому підготовка даних і методи однакові всюди.
"""
from __future__ import annotations

import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from scipy import stats
from sklearn.compose import TransformedTargetRegressor
from sklearn.exceptions import ConvergenceWarning
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.neural_network import MLPRegressor
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeRegressor

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"
TABLES = ROOT / "outputs" / "tables"
FIGURES = ROOT / "outputs" / "figures"

SEED = 42        # одиничні випадкові операції (плацебо, шум)
N_REPEATS = 20   # повтори 10-кратної крос-валідації (seed = 0..19)
N_FOLDS = 10
LB_PER_KG = 2.20462262
L100_FACTOR = 235.214583  # л/100 км = 235,21 / mpg (галон США, миля)

COLS = ["mpg", "cylinders", "displacement", "horsepower", "weight",
        "acceleration", "model_year", "origin", "car_name"]
# Атрибути, які бачать методи Quinlan (car_name — ні)
ATTRS = ["cylinders", "displacement", "horsepower", "weight", "acceleration", "model_year", "origin"]
DISCRETE = ["cylinders", "model_year", "origin"]   # «3 multi-valued discrete» в оригіналі
ORIGIN = {1: "США", 2: "Європа", 3: "Японія"}

# Виправлення помилок у назвах марок (як у лабораторній 2)
BRAND_FIX = {"chevroelt": "chevrolet", "chevy": "chevrolet", "maxda": "mazda",
             "toyouta": "toyota", "vokswagen": "volkswagen", "vw": "volkswagen",
             "mercedes": "mercedes-benz", "capri": "ford"}
DIESEL_NAMES = {"mercedes benz 300d", "mercedes-benz 240d"}

# Quinlan (1993), табл. 1 (average absolute error) і табл. 2 (relative error, %), рядок auto-mpg
ORIGINAL = pd.DataFrame(
    [
        ("default", "Середнє (default)", 6.53, np.nan),
        ("instances", "Сусіди (3-NN)", 2.72, 23.0),
        ("regression", "Лінійна регресія", 2.61, 19.4),
        ("regression+inst", "Регресія + сусіди", 2.37, 17.3),
        ("model_trees", "Дерева моделей", 2.11, 14.7),
        ("model_trees+inst", "Дерева моделей + сусіди", 2.18, 16.0),
        ("neural_nets", "Нейромережа", 2.02, 12.5),
        ("neural_nets+inst", "Нейромережа + сусіди", 2.06, 13.4),
    ],
    columns=["method", "label", "mae_original", "rel_error_original"],
)


# ----------------------------------------------------------------- дані
def load_raw() -> pd.DataFrame:
    """Сирий файл: пробіли як роздільник, '?' — пропуск, назва в лапках."""
    return pd.read_csv(RAW / "auto-mpg.data", sep=r"\s+", header=None, names=COLS,
                       na_values="?", quotechar='"')


def prepare(raw: pd.DataFrame | None = None) -> pd.DataFrame:
    """Очищені дані для всіх ноутбуків.

    * 6 пропусків `horsepower` заповнюються медіаною в групі циліндри × регіон (прапорець `hp_imputed`);
    * `l100` — витрата, л/100 км; `weight_kg`, `w100` (маса в сотнях кг), `year` (1970…1982);
    * `brand` з виправленими помилками, `diesel` — дизельні моделі.
    """
    df = (load_raw() if raw is None else raw).copy()
    df["hp_imputed"] = df["horsepower"].isna().astype(int)
    med = df.groupby(["cylinders", "origin"])["horsepower"].transform("median")
    df["horsepower"] = df["horsepower"].fillna(med)
    df["year"] = 1900 + df["model_year"]
    df["l100"] = L100_FACTOR / df["mpg"]
    df["weight_kg"] = df["weight"] / LB_PER_KG
    df["w100"] = df["weight_kg"] / 100
    df["origin_name"] = df["origin"].map(ORIGIN)
    first = df["car_name"].str.split().str[0]
    df["brand"] = first.replace(BRAND_FIX)
    df["diesel"] = (df["car_name"].str.contains("diesel") | df["car_name"].isin(DIESEL_NAMES)).astype(int)
    return df


# ----------------------------------------------------------------- крос-валідація
def stratified_folds(y: np.ndarray, n_folds: int = N_FOLDS, seed: int = 0) -> np.ndarray:
    """Блоки майже однакового розміру й розподілу цілі (як в оригіналі).

    Спостереження сортуються за y (нічиї — випадково), кожні n_folds поспіль
    розкладаються по різних блоках у випадковому порядку.
    """
    rng = np.random.default_rng(seed)
    n = len(y)
    order = np.lexsort((rng.random(n), np.asarray(y)))
    folds = np.empty(n, dtype=int)
    for start in range(0, n, n_folds):
        idx = order[start:start + n_folds]
        folds[idx] = rng.permutation(n_folds)[: len(idx)]
    return folds


# ----------------------------------------------------------------- методи Quinlan (1993)
def dissimilarity(Xa: np.ndarray, Xb: np.ndarray, ranges: np.ndarray, discrete: np.ndarray) -> np.ndarray:
    """Матриця несхожості: сума по атрибутах; дискретні — 0/1, неперервні — |різниця| / розмах."""
    diff = np.abs(Xa[:, None, :] - Xb[None, :, :])
    cont = diff / np.where(ranges > 0, ranges, 1.0)
    disc = (diff > 0).astype(float)
    return np.where(discrete[None, None, :], disc, cont).sum(axis=2)


class Default:
    """Прогноз — середнє навчальної вибірки."""
    def fit(self, X, y):
        self.mean_ = float(np.mean(y)); return self

    def predict(self, X):
        return np.full(len(X), self.mean_)


class Instances:
    """3 найближчих сусіди, прогноз — середнє їхніх значень (ibl)."""
    def __init__(self, k: int = 3):
        self.k = k

    def fit(self, X, y):
        self.X_, self.y_ = np.asarray(X, float), np.asarray(y, float)
        self.ranges_ = self.X_.max(0) - self.X_.min(0)
        self.discrete_ = np.array([c in DISCRETE for c in ATTRS])
        return self

    def neighbours(self, X):
        d = dissimilarity(np.asarray(X, float), self.X_, self.ranges_, self.discrete_)
        return np.argsort(d, axis=1, kind="stable")[:, : self.k]

    def predict(self, X):
        return self.y_[self.neighbours(X)].mean(axis=1)


class ModelTree:
    """Наближення M5: дерево регресії з лінійними моделями (Ridge) у вузлах і згладжуванням k = 15.

    Python-реалізації M5 немає; тут — та сама ідея (Quinlan, 1992): лінійна модель у листі,
    прогноз згладжується моделями батьківських вузлів: p' = (n·p + k·q) / (n + k).
    """
    def __init__(self, min_samples_leaf: int = 20, k: float = 15.0, alpha: float = 1.0):
        self.min_samples_leaf, self.k, self.alpha = min_samples_leaf, k, alpha

    def fit(self, X, y):
        X, y = np.asarray(X, float), np.asarray(y, float)
        self.scaler_ = StandardScaler().fit(X)
        Xs = self.scaler_.transform(X)
        self.tree_ = DecisionTreeRegressor(min_samples_leaf=self.min_samples_leaf, random_state=0).fit(X, y)
        path = self.tree_.decision_path(X).tocsc()
        self.models_, self.n_ = [], []
        for node in range(self.tree_.tree_.node_count):
            rows = path[:, node].nonzero()[0]
            self.n_.append(len(rows))
            self.models_.append(Ridge(alpha=self.alpha).fit(Xs[rows], y[rows]))
        return self

    def predict(self, X):
        X = np.asarray(X, float)
        Xs = self.scaler_.transform(X)
        node_pred = np.vstack([m.predict(Xs) for m in self.models_])  # вузли × рядки
        path = self.tree_.decision_path(X)
        out = np.empty(len(X))
        for i in range(len(X)):
            nodes = path.indices[path.indptr[i]: path.indptr[i + 1]]  # від кореня до листа
            p = node_pred[nodes[-1], i]
            for child, parent in zip(nodes[::-1][:-1], nodes[::-1][1:]):
                n = self.n_[child]
                p = (n * p + self.k * node_pred[parent, i]) / (n + self.k)
            out[i] = p
        return out


def NeuralNet(seed: int = 0):
    """Один прихований логістичний шар (10 нейронів), weight decay (L2, alpha = 1)."""
    mlp = MLPRegressor(hidden_layer_sizes=(10,), activation="logistic", solver="lbfgs",
                       alpha=1.0, max_iter=5000, random_state=seed)
    return TransformedTargetRegressor(regressor=make_pipeline(StandardScaler(), mlp),
                                      transformer=StandardScaler())


class Composite:
    """Модель + сусіди (Quinlan, 1993): прогноз = середнє по 3 сусідах P від V(P) − (M(P) − M(U))."""
    def __init__(self, model, k: int = 3):
        self.model, self.k = model, k

    def fit(self, X, y):
        self.model.fit(X, y)
        self.inst_ = Instances(self.k).fit(X, y)
        self.m_train_ = self.model.predict(np.asarray(X, float))
        return self

    def predict(self, X):
        X = np.asarray(X, float)
        nb = self.inst_.neighbours(X)
        m_u = self.model.predict(X)
        adj = self.inst_.y_[nb] - (self.m_train_[nb] - m_u[:, None])
        return adj.mean(axis=1)


def make_methods(seed: int = 0) -> dict:
    """Вісім методів таблиці 1 оригіналу."""
    return {
        "default": Default(),
        "instances": Instances(3),
        "regression": LinearRegression(),
        "regression+inst": Composite(LinearRegression()),
        "model_trees": ModelTree(),
        "model_trees+inst": Composite(ModelTree()),
        "neural_nets": NeuralNet(seed),
        "neural_nets+inst": Composite(NeuralNet(seed)),
    }


def cross_val_predict_all(X: np.ndarray, y: np.ndarray, seed: int, methods=None) -> pd.DataFrame:
    """Прогнози поза вибіркою для всіх методів на одному розбитті (seed). Довгий формат."""
    folds = stratified_folds(y, N_FOLDS, seed)
    rows = []
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", ConvergenceWarning)
        for f in range(N_FOLDS):
            tr, te = folds != f, folds == f
            for name, model in (methods or make_methods)(seed).items():
                pred = model.fit(X[tr], y[tr]).predict(X[te])
                rows.append(pd.DataFrame({"repeat": seed, "fold": f, "method": name,
                                          "row": np.where(te)[0], "y": y[te], "pred": pred}))
    return pd.concat(rows, ignore_index=True)


# ----------------------------------------------------------------- метрики, OLS, таблиці
def mae(y, yhat) -> float:
    return float(np.mean(np.abs(np.asarray(y) - np.asarray(yhat))))


def rel_error(y, yhat) -> float:
    """Відносна похибка Quinlan: дисперсія залишків / дисперсія цілі, %."""
    y, yhat = np.asarray(y), np.asarray(yhat)
    return float(100 * np.var(y - yhat) / np.var(y))


def mean_ci(values) -> tuple[float, float]:
    """Середнє і півширина 95 % t-інтервалу."""
    v = np.asarray(values, dtype=float)
    if len(v) < 2 or np.allclose(v, v[0]):
        return float(v.mean()), 0.0
    return float(v.mean()), float(stats.t.ppf(0.975, len(v) - 1) * v.std(ddof=1) / np.sqrt(len(v)))


def ols(formula: str, data: pd.DataFrame):
    """OLS з робастними до гетероскедастичності похибками HC3."""
    return smf.ols(formula, data=data).fit(cov_type="HC3")


def tidy(res, model: str = "") -> pd.DataFrame:
    ci = res.conf_int()
    return pd.DataFrame({
        "model": model, "term": res.params.index, "coef": res.params.values,
        "se_hc3": res.bse.values, "ci_low": ci[0].values, "ci_high": ci[1].values,
        "p_value": res.pvalues.values, "n": int(res.nobs), "r2": res.rsquared,
    })


def save_table(df: pd.DataFrame, name: str) -> Path:
    TABLES.mkdir(parents=True, exist_ok=True)
    path = TABLES / f"{name}.csv"
    df.to_csv(path, index=False, encoding="utf-8")
    return path


def save_fig(fig, name: str) -> Path:
    FIGURES.mkdir(parents=True, exist_ok=True)
    path = FIGURES / f"{name}.png"
    fig.savefig(path, dpi=150, bbox_inches="tight")
    return path


