"""BhavKavach API. Run: python run.py"""
import os
from contextlib import asynccontextmanager
from typing import Any
import pandas as pd
from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse, Response
from fastapi.staticfiles import StaticFiles
from .core import ROOT, clean, make_raw, train
from fastapi.middleware.cors import CORSMiddleware

S: dict[str, Any] = {}

@asynccontextmanager
async def lifespan(app: FastAPI):
    csv = os.environ.get("BHAV_CSV")   # optional: your own real data (Date, Market, Commodity, Price[, Arrival])
    S["data"], S["metrics"], S["imp"] = train(clean(pd.read_csv(csv) if csv else make_raw()))
    yield

app = FastAPI(title="BhavKavach API", lifespan=lifespan)
api = "/api"

def pair(crop: str, market: str) -> pd.DataFrame:
    d = S["data"]
    d = d[(d.Commodity == crop) & (d.Market == market)]
    if d.empty: raise HTTPException(404, "Unknown crop or market")
    return d

@app.get(api + "/health")
def health(): return {"ok": True}

@app.get(api + "/options")
def options():
    d = S["data"]
    return {"crops": sorted(d.Commodity.unique()), "markets": sorted(d.Market.unique())}

@app.get(api + "/series")
def series(crop: str, market: str, days: int = Query(90, ge=7, le=3650)):
    d = pair(crop, market); t = d.tail(days); l = d.iloc[-1]
    return {"dates": t.Date.dt.strftime("%Y-%m-%d").tolist(), "price": t.Price.round().tolist(), "anomaly": t.Anomaly.tolist(),
            "latest": {"price": float(l.Price), "forecast": round(float(l.Forecast)), "risk": round(float(l.Risk), 3)}}

@app.get(api + "/compare")
def compare(crop: str, days: int = Query(90, ge=7, le=3650)):
    d = S["data"][S["data"].Commodity == crop]
    if d.empty: raise HTTPException(404, "Unknown crop")
    g = d.groupby("Market")
    return [{"market": m, "price": round(float(x.Price.tail(days).mean())), "risk": round(float(x.Risk.iloc[-1]), 3)} for m, x in g]

@app.get(api + "/alerts")
def alerts():
    rows = [{"crop": c, "market": m, "price": float(x.Price.iloc[-1]), "forecast": round(float(x.Forecast.iloc[-1])), "risk": round(float(x.Risk.iloc[-1]), 3)}
            for (m, c), x in S["data"].groupby(["Market", "Commodity"])]
    return sorted(rows, key=lambda r: -r["risk"])

@app.get(api + "/model")
def model():
    return {"metrics": {k: round(float(v), 3) for k, v in S["metrics"].items()}, "importance": {k: round(float(v), 4) for k, v in S["imp"].items()}}

@app.get(api + "/gallery")
def gallery():
    return [f"/gallery/{p.name}" for p in sorted((ROOT / "gallery").iterdir()) if p.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp"}]

@app.get(api + "/dataset.csv")
def dataset():
    return Response(S["data"][["Date", "Market", "Commodity", "Price", "Arrival"]].to_csv(index=False), media_type="text/csv",
                    headers={"Content-Disposition": "attachment; filename=bhavkavach_dataset.csv"})

@app.get(api + "/powerbi.zip")
def powerbi(): return FileResponse(ROOT / "assets/BhavKavach_PowerBI.zip", filename="BhavKavach_PowerBI.zip")

@app.get(api + "/powerbi-preview.png")
def preview(): return FileResponse(ROOT / "assets/preview.png")

app.mount("/gallery", StaticFiles(directory=ROOT / "gallery"), name="gallery")
if (ROOT / "frontend/dist").exists():
    app.mount("/", StaticFiles(directory=ROOT / "frontend/dist", html=True), name="web")

    
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://bhavkavach-gamma.vercel.app",
        "http://localhost:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)