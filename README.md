# 🛡️ BhavKavach

### Know the crash before the mandi does.

**BhavKavach** (*bhav* = price, *kavach* = shield) is an early-warning app that spots when mandi prices might tank, so farmers and traders aren't caught off guard. 🌱📉

Built with **FastAPI + scikit-learn** on the back, **React + TypeScript + MUI** on the front, plus a matching **Power BI** dashboard. One brand, one vibe, white and green everywhere. 💚

> ⚠️ **Real talk:** the demo data is **synthetic**. The scores prove the pipeline works, not that it beats the real market. Plug in real AGMARKNET data to get real results (see below).

---

## ✨ What it does

| Feature | The vibe |
|---|---|
| 📈 **Price trends** | Animated charts with orange dots on unusual days |
| 🚨 **Shock risk** | Chance that the price drops 10% or more within 7 days |
| 🔮 **7-day forecast** | Predicted price vs a naive "tomorrow = today" baseline |
| 🏪 **Mandi compare** | Which market is pricier, which is riskier |
| 🧠 **Model report** | Honest test scores and what drives the risk |
| 🖼️ **Gallery** | Mandi crate art, plus your own photos |
| 📊 **Power BI tab** | Preview and download of the Power BI project |
| 🧊 **3D cards** | Tilt and glow on hover, because we have taste |

---

## 🚀 Run it in 60 seconds

You need **Python 3.10+**. You do **not** need Node.js, because the frontend is already built.

```bash
pip install -r requirements.txt
python run.py
```

Your browser opens at **http://127.0.0.1:8000**. If it doesn't, open that link yourself. ✅

**Server down?** The page shows an error with a **Retry** button instead of crashing.

---

## 🧪 Tests

```bash
pip install httpx
python test.py
```

You should see `ALL TESTS PASSED`. 🟢

---

## 🧠 How the ML works

1. **Clean:** drop duplicates, bad dates and non-positive prices, and fill missing arrivals using past values only.
2. **Features:** 7-day return, price vs 30-day average, volatility, arrival surge ratio and month.
3. **Target:** a *shock* means the price is 10% or more lower 7 records ahead. This is my own experimental definition, not an official market term.
4. **Split by time:** train on the past, test on the latest 20% of dates, with a 7-day gap so nothing leaks from the future. 🔒
5. **Models:**
   - Random Forest classifier for shock risk
   - Random Forest regressor for the 7-day price forecast
   - Isolation Forest for unusual-day detection
   - Permutation importance for "why did it warn me?"

Demo-data scores on the held-out test period: **ROC AUC 0.81**, **precision 0.48**, **recall 0.60**, forecast error **₹88 vs ₹123** for the naive baseline. Precision under 0.5 means roughly half the alerts are false alarms, and that's the honest trade-off. 🫶

---

## 🗂️ Project map

```
BhavKavach/
├── backend/        FastAPI app + data cleaning, features, models
├── frontend/       Vite + React + TypeScript + MUI + Framer Motion
├── gallery/        drop your own mandi photos here 📸
├── data/           raw (messy) and clean demo CSVs
├── assets/         Power BI zip + preview image
├── run.py          starts everything
├── build.py        regenerates data, Power BI project and preview
└── test.py         API tests
```

---

## 🔌 Use real data

```bash
# macOS / Linux
BHAV_CSV=your_data.csv python run.py

# Windows PowerShell
$env:BHAV_CSV="your_data.csv"; python run.py
```

Your CSV needs these columns: `Date, Market, Commodity, Price` (and `Arrival` if you have it). Use **one row per day** for each market and crop. Official source: [data.gov.in AGMARKNET](https://data.gov.in/catalog/current-daily-price-various-commodities-various-markets-mandi).

---

## 📊 Power BI

1. Unzip `assets/BhavKavach_PowerBI.zip`.
2. Open `BhavKavach.pbip` in a recent Power BI Desktop. If it won't open, turn on the Power BI Project preview feature in Options.
3. Click **Refresh now** (the visuals stay blank until you do).
4. Use the top buttons to switch between **Dashboard**, **Mandi Compare** and **Price Alerts**.
5. Want a single file? **File → Save as → .pbix**.

---

## 🛠️ Frontend dev mode

```bash
cd frontend
npm install
npm run dev      # hot reload, needs the API running on port 8000
npm run build    # refreshes frontend/dist
```

---

## 🧰 Tech stack

**Python** · **FastAPI** · **pandas** · **scikit-learn** · **React** · **TypeScript** · **Vite** · **MUI** · **Framer Motion** · **Power BI**

---

## 🔮 What's next

- Real AGMARKNET data plus weather and MSP features
- SHAP explanations per prediction
- CSV upload from the UI
- Deploy it online 🌍

---

Made with 💚 and too much chai. If this helped you, drop a ⭐