from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import select, func, and_
from datetime import datetime

from ..main import get_db
from ..models import Record

router = APIRouter()

def _build_filters(dataset_id: int | None, date_start: str | None, date_end: str | None, category: str | None):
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
    if category:
        conds.append(Record.category == category)
    return and_(*conds) if conds else None

@router.get("/summary")
def summary(dataset_id: int | None = None, date_start: str | None = None, date_end: str | None = None, category: str | None = None, db: Session = Depends(get_db)):
    filt = _build_filters(dataset_id, date_start, date_end, category)
    q = select(
        func.count(Record.id),
        func.count(Record.value),
        func.avg(Record.value),
        func.min(Record.value),
        func.max(Record.value)
    )
    if filt is not None:
        q = q.where(filt)
    total, non_null, avg, minv, maxv = db.execute(q).one()
    return {"total": total, "non_null": non_null, "avg": avg, "min": minv, "max": maxv}

@router.get("/timeseries")
def timeseries(granularity: str = "D", dataset_id: int | None = None, date_start: str | None = None, date_end: str | None = None, category: str | None = None, db: Session = Depends(get_db)):
    # Return aggregated by day/week/month using SQL function date_trunc
    gran_map = {"D": "day", "W": "week", "M": "month"}
    unit = gran_map.get(granularity.upper(), "day")
    q = select(
        func.date_trunc(unit, Record.ts).label('bucket'),
        func.avg(Record.value).label('avg'),
        func.sum(Record.value).label('sum'),
        func.count(Record.value).label('count')
    )
    filt = _build_filters(dataset_id, date_start, date_end, category)
    if filt is not None:
        q = q.where(filt)
    q = q.group_by('bucket').order_by('bucket')
    rows = db.execute(q).all()
    return [{"bucket": r.bucket.isoformat(), "avg": float(r.avg) if r.avg is not None else None, "sum": float(r.sum) if r.sum is not None else None, "count": int(r.count)} for r in rows]

@router.get("/by_category")
def by_category(dataset_id: int | None = None, date_start: str | None = None, date_end: str | None = None, category: str | None = None, db: Session = Depends(get_db)):
    q = select(Record.category, func.avg(Record.value), func.sum(Record.value), func.count(Record.value))
    filt = _build_filters(dataset_id, date_start, date_end, category)
    if filt is not None:
        q = q.where(filt)
    q = q.group_by(Record.category)
    rows = db.execute(q).all()
    return [{"category": r[0], "avg": float(r[1]) if r[1] is not None else None, "sum": float(r[2]) if r[2] is not None else None, "count": int(r[3])} for r in rows]
