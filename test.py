"""Run: pip install httpx && python test.py"""
import json, zipfile, io
from fastapi.testclient import TestClient
from backend.main import app
from backend.core import ROOT

with TestClient(app) as c:
    assert c.get("/api/health").json()["ok"]
    o = c.get("/api/options").json()
    for crop in o["crops"]:
        assert len(c.get("/api/compare", params={"crop": crop}).json()) == len(o["markets"])
        for m in o["markets"]:
            s = c.get("/api/series", params={"crop": crop, "market": m, "days": 30}).json()
            assert len(s["dates"]) == 30 and 0 <= s["latest"]["risk"] <= 1
    assert c.get("/api/series", params={"crop": "x", "market": "y"}).status_code == 404
    assert c.get("/api/series", params={"crop": "Onion", "market": "Pune", "days": 1}).status_code == 422
    a = c.get("/api/alerts").json(); assert a == sorted(a, key=lambda r: -r["risk"])
    assert "ROC AUC" in c.get("/api/model").json()["metrics"]
    assert c.get("/api/dataset.csv").text.startswith("Date,Market")
    assert zipfile.ZipFile(io.BytesIO(c.get("/api/powerbi.zip").content)).testzip() is None
    assert c.get("/api/powerbi-preview.png").status_code == 200 and isinstance(c.get("/api/gallery").json(), list)
for p in (ROOT / "powerbi").rglob("*.json"): json.loads(p.read_text())
print("ALL TESTS PASSED")
