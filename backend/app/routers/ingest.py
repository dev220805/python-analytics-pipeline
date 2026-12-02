from fastapi import APIRouter, UploadFile, File, Depends, HTTPException
from sqlalchemy.orm import Session
import pandas as pd
from io import BytesIO
from datetime import datetime

from ..main import get_db, manager
from ..models import Dataset, Record

router = APIRouter()

@router.post("/csv")
def ingest_csv(name: str, file: UploadFile = File(...), db: Session = Depends(get_db)):
    if not file.filename.endswith(('.csv', '.CSV')):
        raise HTTPException(status_code=400, detail="Only CSV supported")

    df = pd.read_csv(BytesIO(file.file.read()))

    # Basic normalization
    cols = {c.lower().strip(): c for c in df.columns}
    # Expect columns: ts, category, value (try to infer)
    def find(col):
        for k in cols:
            if col in k:
                return cols[k]
        return None

    ts_col = find('ts') or find('date') or find('time')
    cat_col = find('category') or find('segment') or find('type')
    val_col = find('value') or find('amount') or find('metric')

    if not ts_col or not val_col:
        raise HTTPException(status_code=400, detail="CSV must include timestamp and value columns")

    # Create dataset
    ds = Dataset(name=name, source='csv')
    db.add(ds)
    db.commit()
    db.refresh(ds)

    # Transform rows
    recs = []
    for _, row in df.iterrows():
        ts_raw = row[ts_col]
        try:
            ts = pd.to_datetime(ts_raw, utc=False, errors='coerce')
        except Exception:
            ts = None
        if pd.isna(ts):
            continue
        cat = str(row[cat_col]) if cat_col in df.columns and not pd.isna(row[cat_col]) else None
        try:
            val = float(row[val_col]) if not pd.isna(row[val_col]) else None
        except Exception:
            val = None
        recs.append(Record(dataset_id=ds.id, ts=ts.to_pydatetime(), category=cat, value=val))

    db.bulk_save_objects(recs)
    db.commit()

    # Notify live clients
    try:
        import anyio
        anyio.from_thread.run(manager.broadcast, {"event": "ingest_complete", "dataset_id": ds.id, "count": len(recs)})
    except Exception:
        pass

    return {"dataset_id": ds.id, "rows": len(recs)}

@router.post("/external")
def ingest_external(name: str, url: str, db: Session = Depends(get_db)):
    import requests
    r = requests.get(url, timeout=30)
    r.raise_for_status()
    # Assume JSON array of {ts, category, value}
    data = r.json()

    ds = Dataset(name=name, source=url)
    db.add(ds)
    db.commit()
    db.refresh(ds)

    recs = []
    for item in data:
        ts = pd.to_datetime(item.get('ts'), errors='coerce')
        if pd.isna(ts):
            continue
        cat = item.get('category')
        val = item.get('value')
        try:
            val = float(val) if val is not None else None
        except Exception:
            val = None
        recs.append(Record(dataset_id=ds.id, ts=ts.to_pydatetime(), category=cat, value=val))

    db.bulk_save_objects(recs)
    db.commit()

    return {"dataset_id": ds.id, "rows": len(recs)}
