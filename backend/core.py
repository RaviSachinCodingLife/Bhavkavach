"""BhavKavach: data, cleaning, features and models."""
from pathlib import Path
import numpy as np, pandas as pd
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor, IsolationForest
from sklearn.inspection import permutation_importance
from sklearn.metrics import mean_absolute_error, roc_auc_score, precision_score, recall_score

ROOT = Path(__file__).parent.parent
BG, CARD, EDGE, TXT = "#F4FBF7", "#FFFFFF", "#D1FAE5", "#052E1F"
PINK, CYAN, LIME, VIOLET = "#F59E0B", "#059669", "#10B981", "#047857"
KEY = ["Market", "Commodity"]
FEATURES = ["Price", "Arrival", "ret7", "vs_avg30", "volatility", "arrival_ratio", "Month"]

def make_raw(seed=7):
    """SYNTHETIC demo data. Arrival surges push prices down a few days later."""
    rng, rows = np.random.default_rng(seed), []
    dates = pd.date_range("2024-01-01", "2025-12-31")
    for market in ["Lasalgaon", "Pimpalgaon", "Pune", "Nashik", "Solapur", "Nagpur"]:
        for crop, base in [("Onion", 2200), ("Tomato", 1800), ("Potato", 1500)]:
            surge, level = np.zeros(len(dates)), 0.0
            for i in range(len(dates)):
                if rng.random() < .025: level += rng.uniform(.5, 1.2)
                level *= .86
                surge[i] = level
            noise = 0.0
            for i, d in enumerate(dates):
                noise = .8 * noise + rng.normal(0, .025)
                price = base * (1 + .18 * np.sin(2*np.pi*d.dayofyear/365) - .25*surge[max(i-5, 0)] + noise)
                rows.append((d, market, crop, round(max(price, 300)), round(max(400*(1+surge[i]+rng.normal(0, .08)), 50))))
    df = pd.DataFrame(rows, columns=["Date", "Market", "Commodity", "Price", "Arrival"])
    df.loc[df.sample(150, random_state=seed).index, "Arrival"] = np.nan   # deliberate dirt
    return pd.concat([df, df.sample(100, random_state=seed)], ignore_index=True)

def clean(df):
    missing = {"Date", "Market", "Commodity", "Price"} - set(df.columns)
    if missing: raise ValueError(f"CSV is missing columns: {sorted(missing)}")
    df = df.copy()
    if "Arrival" not in df: df["Arrival"] = 0
    df["Date"] = pd.to_datetime(df["Date"], errors="coerce", format="mixed")
    for c in ["Price", "Arrival"]: df[c] = pd.to_numeric(df[c], errors="coerce")
    df = df.dropna(subset=["Date", "Market", "Commodity", "Price"])
    df = df[df.Price > 0].drop_duplicates(["Date"] + KEY).sort_values(KEY + ["Date"])
    df["Arrival"] = df.groupby(KEY)["Arrival"].ffill().fillna(0)   # past values only
    return df.reset_index(drop=True)

def features(df):
    df = df.copy()
    g = df.groupby(KEY)
    roll = lambda col, n, fn: g[col].transform(lambda s: getattr(s.rolling(n), fn)())
    df["ret7"] = g.Price.pct_change(7)
    df["vs_avg30"] = df.Price / roll("Price", 30, "mean") - 1
    df["volatility"] = roll("Price", 14, "std") / df.Price
    df["arrival_ratio"] = (df.Arrival / roll("Arrival", 30, "mean").replace(0, np.nan)).fillna(1)
    df["Month"] = df.Date.dt.month
    # target: the row 7 records ahead (7 days when data is daily)
    df["future_ret"] = g.Price.shift(-7) / df.Price - 1
    df["Shock"] = np.where(df.future_ret.isna(), np.nan, (df.future_ret <= -.10).astype(float))
    return df.dropna(subset=FEATURES)

def train(df):
    data = features(df)
    known = data.dropna(subset=["future_ret"])
    dates = np.sort(known.Date.unique())
    if len(dates) < 100: raise ValueError("Need at least 100 usable days of data.")
    cut = dates[int(len(dates)*.8)]
    tr = known[known.Date < cut - np.timedelta64(7, "D")]   # gap stops leakage
    te = known[known.Date >= cut]
    if tr.Shock.nunique() < 2 or te.Shock.nunique() < 2: raise ValueError("Data has too few price shocks to train and test.")
    clf = RandomForestClassifier(150, min_samples_leaf=10, class_weight="balanced", random_state=1, n_jobs=-1).fit(tr[FEATURES], tr.Shock)
    reg = RandomForestRegressor(100, min_samples_leaf=20, random_state=1, n_jobs=-1).fit(tr[FEATURES], tr.future_ret)
    iso = IsolationForest(contamination=.03, random_state=1).fit(tr[FEATURES])
    prob = clf.predict_proba(te[FEATURES])[:, 1]
    metrics = {"ROC AUC": roc_auc_score(te.Shock, prob),
               "Precision": precision_score(te.Shock, prob >= .5, zero_division=0),
               "Recall": recall_score(te.Shock, prob >= .5),
               "Price MAE": mean_absolute_error(te.Price*(1+te.future_ret), te.Price*(1+reg.predict(te[FEATURES]))),
               "Naive MAE": mean_absolute_error(te.Price*(1+te.future_ret), te.Price)}
    imp = permutation_importance(clf, te[FEATURES], te.Shock, scoring="roc_auc", n_repeats=3, random_state=1)
    data = data.assign(Risk=clf.predict_proba(data[FEATURES])[:, 1],
                       Forecast=data.Price*(1+reg.predict(data[FEATURES])),
                       Anomaly=(iso.predict(data[FEATURES]) == -1).astype(int))
    return data, metrics, pd.Series(imp.importances_mean, index=FEATURES).sort_values()
