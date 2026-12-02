# Data Pipeline & Analytics Dashboard

An end-to-end data analytics application built with **FastAPI, Pandas, PostgreSQL, and React**. It enables bulk data ingestion, automated cleaning and transformation, database-level aggregations, and interactive data visualization through a real-time analytics dashboard.

## Key Features

- **Data Ingestion:** Bulk CSV uploads and external JSON data ingestion.
- **Data Processing:** Timestamp parsing, column normalization, numeric conversion, and missing-value handling using Pandas.
- **Analytics & KPIs:** Total, non-null count, average, minimum, and maximum metrics.
- **Time-Series Analysis:** Daily, weekly, and monthly aggregations using PostgreSQL.
- **Category Analytics:** Average, sum, and count grouped by category.
- **Interactive Dashboard:** Dataset, date-range, category, and granularity filters with Recharts visualizations.
- **Live Updates:** WebSocket notifications automatically refresh dashboard data after ingestion.
- **Authentication:** Basic signup and login with JWT authentication.
- **Developer Experience:** Docker support, database migrations with Alembic, and sample CSV data.

## Tech Stack

| Layer | Technologies |
|---|---|
| Backend | Python, FastAPI, Pandas |
| Database | PostgreSQL, SQLAlchemy |
| Frontend | React, Recharts |
| Communication | REST API, WebSocket |
| Authentication | JWT |
| Migrations | Alembic |
| Deployment | Docker, Docker Compose |

## Architecture

```text
CSV / External JSON
        |
        v
  FastAPI + Pandas
        |
  Cleaning & Transformation
        |
        v
    PostgreSQL
        |
  SQL Aggregations
        |
        v
  REST API / WebSocket
        |
        v
 React Analytics Dashboard
```

## Project Structure

```text
python/
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── models.py
│   │   ├── db.py
│   │   └── routers/
│   │       ├── auth.py
│   │       ├── ingest.py
│   │       └── metrics.py
│   ├── requirements.txt
│   ├── .env.example
│   └── run.ps1
└── frontend/
    └── index.html
```

## Getting Started

### Prerequisites

- Python 3.11+
- PostgreSQL
- Docker (optional)

### 1. Clone the Repository

```bash
git clone https://github.com/f-raredigit/python-analytics-pipeline.git
cd python-analytics-pipeline
```

### 2. Configure the Database

Create a PostgreSQL database named `analytics`:

```sql
CREATE DATABASE analytics;
```

### 3. Set Up the Backend (Windows PowerShell)

```powershell
cd python/backend

python -m venv .venv
.\.venv\Scripts\Activate.ps1

pip install -r requirements.txt

Copy-Item .env.example .env
```

Update `.env` with your PostgreSQL connection details (`DATABASE_URL`) and required authentication settings.

Initialize the database tables:

```powershell
python -c "from app.models import Base; from app.db import engine; Base.metadata.create_all(engine)"
```

Start the backend:

```powershell
.\run.ps1
```

### 4. Start the Frontend

Open `python/frontend/index.html` using VS Code Live Server or your browser. Configure the API base URL if required.

### Alternative: Docker Setup

From the project root:

```bash
docker compose up --build
```

This starts the API and PostgreSQL services.

## API Documentation

Once the backend is running, access the interactive FastAPI documentation:

**http://localhost:8000/docs**

Key endpoints include:

| Endpoint | Purpose |
|---|---|
| `/auth/signup` | User registration |
| `/auth/login` | JWT authentication |
| `/ingest` | CSV data ingestion |
| `/ingest/external` | External JSON ingestion |
| `/metrics` | Analytics and aggregations |
| `/ws/metrics` | Live dashboard updates |

## Sample Dataset

A sample dataset is available at `data/sample.csv`. Import it through the dashboard's CSV upload feature to explore the analytics functionality.

## Performance & Scalability

- Bulk inserts for efficient data ingestion.
- Database-side aggregations to reduce application-level processing.
- Indexing on timestamp and category fields for faster filtering.
- Extensible architecture with potential Redis caching, asynchronous processing, and PostgreSQL `COPY` support for large datasets.

## Future Improvements

- Role-based access control and protected API routes.
- Redis caching for frequently requested analytics.
- Background processing for large file uploads.
- Advanced dashboard permissions and pre-aggregated analytics.

---

**Built with FastAPI, Pandas, PostgreSQL, and React.**
