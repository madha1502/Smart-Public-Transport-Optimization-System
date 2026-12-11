# Architecture
React SPA -> FastAPI -> SQLAlchemy -> MySQL 8 (or SQLite demo). SQL aggregates event-level
boarding/alighting records. Forecasting currently exposes a historical-average baseline.
Frequency recommendations use an explainable heuristic. Upgrade path: time-series model
validation and OR-Tools fleet/driver constraint scheduling.
