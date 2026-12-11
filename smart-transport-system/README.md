# Smart Public Transport Optimization System

Runnable final-year project starter: React/Vite dashboard, FastAPI backend, SQLAlchemy database,
synthetic transit data, SQL analytics, demand baseline, overcrowding monitor and frequency recommendations.

## Run locally
### Backend (Python 3.11+)
```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```
API: http://127.0.0.1:8000/docs

Demo login: `admin@transport.local` / `Admin@123`

### Frontend (Node 18+)
```bash
cd frontend
npm install
npm run dev
```
Open http://localhost:5173.

SQLite is used by default for a quick demo. To use MySQL 8, set `DATABASE_URL` before starting:
`mysql+pymysql://username:password@localhost:3306/smart_transport`

All seeded records and map coordinates are synthetic. The schedule recommender is an explainable
frequency heuristic, not a globally optimal fleet/driver rostering solver. Forecasts are historical
averages, not guaranteed passenger counts. Change the demo password and secret before deployment.
