from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import select, func, and_
from datetime import datetime

from ..main import get_db
from ..models import Dataset, Record

router = APIRouter()

@router.get("/datasets")
def list_datasets(db: Session = Depends(get_db)):
    # Return datasets with simple counts
    q = select(
        Dataset.id, Dataset.name, Dataset.source, Dataset.created_at,
        func.count(Record.id).label('rows')
    ).join(Record, Record.dataset_id == Dataset.id, isouter=True).group_by(Dataset.id)
    rows = db.execute(q).all()
    return [
        {
            "id": r.id, "name": r.name, "source": r.source,
            "created_at": r.created_at.isoformat() if r.created_at else None,
            "rows": int(r.rows)
        }
        for r in rows
    ]

@router.get("/categories")
def list_categories(dataset_id: int | None = None, date_start: str | None = None, date_end: str | None = None, db: Session = Depends(get_db)):
    conds = []
    if dataset_id is not None:
        conds.append(Record.dataset_id == dataset_id)
    if date_start:
        try:
            ds = datetime.fromisoformat(date_start)
            conds.append(Record.ts >= ds)
        except Exception:
            pass
    if date_end:
        try:
            de = datetime.fromisoformat(date_end)
            conds.append(Record.ts <= de)
        except Exception:
            pass
    q = select(Record.category).where(and_(*conds) if conds else True).distinct().order_by(Record.category)
    rows = db.execute(q).scalars().all()
    return [r for r in rows if r is not None]
