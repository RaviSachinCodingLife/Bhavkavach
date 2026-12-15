# BhavKavach: Mandi Price-Shock Early Warning
FastAPI backend (Python, scikit-learn) + Vite React TypeScript frontend (MUI, Framer Motion).

Run (Python 3.10+):
    pip install -r requirements.txt
    python run.py          # opens http://127.0.0.1:8000
Tests: pip install httpx && python test.py
Frontend development: cd frontend && npm install && npm run dev (API must be running on port 8000), npm run build to refresh frontend/dist.
Power BI project and preview: python build.py (needs matplotlib). Unzip assets/BhavKavach_PowerBI.zip, open BhavKavach.pbip, click Refresh now.
Own photos: put .jpg/.png/.webp files in gallery/.
Own data: BHAV_CSV=your.csv python run.py (columns Date, Market, Commodity, Price, optional Arrival; daily rows).

The demo data is synthetic. Its scores show the pipeline works, not real-world accuracy.
Risk values on older dates include training rows; quote only the Model report scores.
