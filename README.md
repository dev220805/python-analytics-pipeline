# Data Pipeline + Analytics Dashboard (FastAPI + React)


Overview
- This application showcases an end-to-end data pipeline (ingestion, cleaning, transformation, aggregation) and an interactive analytics dashboard.
- Backend: FastAPI (REST + WebSocket), Pandas (data processing), SQLAlchemy (ORM), PostgreSQL (storage), Alembic (migrations), JWT (minimal auth). The user.role column is nullable by design.
- Frontend: React (via CDN) + Recharts for visualizations with a clean, modern UI.

Key Features
- Bulk data import
  - CSV upload with automatic column normalization (ts/date/time, optional category, value/amount/metric)
  - External JSON ingestion with /ingest/external
- Cleaning & transformation
  - Robust timestamp parsing
  - Numeric coercion and handling of missing values
- Aggregations & metrics
  - KPIs: total, non_null, average, min, max
  - Time series by day/week/month (DB-side date_trunc) with average/sum/count
  - By-category aggregations (avg/sum/count)
- Interactive dashboard
  - Dynamic filters: dataset, date range, category, granularity (D/W/M)
  - Category autocomplete based on current filters
  - Recharts line and bar charts with KPIs
- Live updates (bonus)
  - WebSocket notifies the dashboard after ingestion to auto-refresh
- Authentication (minimal)
  - /auth/signup and /auth/login (JWT)
- Ops & Developer experience
  - Docker (API + Postgres) and Windows bootstrap script
  - Alembic migrations
  - Ready-to-use sample dataset (data/sample.csv)

Architecture
```
                        +-------------------+
                        |   Frontend (UI)   |
                        | React + Recharts  |
                        +---------+---------+
                                  | REST / WebSocket
                                  v
                      +-----------+------------+
                      |       FastAPI API      |
                      |  /ingest /metrics /data|
                      |   /auth  /ws/metrics   |
                      +-----------+------------+
                                  |
                         SQLAlchemy ORM
                                  |
                                  v
                      +------------------------+
                      |      PostgreSQL        |
                      |  tables: users,        |
                      |  datasets, records     |
                      +------------------------+

          Ingestion path: CSV/API -> Pandas -> Records (bulk insert)
          Analytics path: SQL (date_trunc, avg, sum, count) -> JSON -> UI
```

Performance & Scalability
- Bulk inserts via SQLAlchemy. For very large CSVs, prefer COPY FROM for significantly higher throughput.
- Aggregations executed in the database (date_trunc, avg, sum, count). Indexes on ts and category improve filter performance.
- Extensible: caching (Redis), async tasks, pre-aggregations, time-based partitioning, etc.

Stack: FastAPI, Pandas, SQLAlchemy, PostgreSQL, React (CDN), Recharts, WebSocket, JWT auth (minimal)

## Structure
```
python/
  backend/
    app/
      main.py
      models.py
      db.py
      routers/
        auth.py
        ingest.py
        metrics.py
    requirements.txt
    .env.example
    run.ps1
  frontend/
    index.html
```

## Prérequis
- Python 3.11+
- PostgreSQL (db `analytics`)

Créer la base si besoin:
```
createdb analytics
```

## Installation backend
```
cd python/backend
python -m venv .venv
. .venv/Scripts/Activate.ps1
pip install -r requirements.txt
cp .env.example .env   # éditez si besoin
python - << 'PY'
from app.models import Base
from sqlalchemy import create_engine
import os
url = os.getenv('DATABASE_URL','postgresql+psycopg2://postgres:postgres@localhost:5432/analytics')
engine = create_engine(url)
Base.metadata.create_all(engine)
print('DB initialized')
PY
./run.ps1
```

API dispo sur http://localhost:8000/docs

## Démarrage rapide (Windows)
```
# sans docker (local python)
./bootstrap.ps1

# avec docker
./bootstrap.ps1 -Docker
```

## Docker (API + Postgres)
```
docker compose up --build
```
API: http://localhost:8000/docs — Postgres exposé sur 5432

## Frontend
Ouvrez `python/frontend/index.html` dans votre navigateur (via Live Server VS Code ou file://). Définissez la base API si nécessaire.

## Utilisation
- Import CSV: choisissez un fichier contenant colonnes (ts/date/time), (category optionnel), (value/amount/metric)
- Voir métriques: Summary, TimeSeries (Jour/Semaine/Mois), Par catégorie
- WebSocket: push simple après import

Dataset d'exemple: `data/sample.csv` — importez-le via le bouton "Importer CSV".

## Sécurité / Auth
- Endpoints auth basiques: POST /auth/signup, /auth/login (JWT). À étendre avec dépendances d'auth sur les routes et rôles. Le champ `role` est nullable.

## Bonus / Extensions
- Ajouter Alembic pour migrations
- Ajouter filtres dynamiques (plages de dates, dataset_id, catégorie) côté API/Front
- Optimiser ingestion (COPY FROM, COPY expert) pour très gros CSV
- Ajouter cache (Redis) pour métriques agrégées
- Ajouter permissions par dashboard

## Migrations (Alembic)
Pour générer/mettre à jour le schéma DB proprement:
```
cd backend
# appliquer migrations existantes
alembic upgrade head

# créer une nouvelle migration (après modification des modèles)
alembic revision -m "change" --autogenerate
alembic upgrade head
```

Repository
- f-raredigit/python-analytics-pipeline.git

Author
- Francisco Q — fq@artnetis.com — https://artnetis.com