from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from passlib.context import CryptContext
import jwt
from datetime import datetime, timedelta

from ..main import get_db, settings
from ..models import User, Base
from sqlalchemy import select

router = APIRouter()

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

class Credentials(BaseModel):
    email: str
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"

SECRET = settings.JWT_SECRET

@router.post("/signup", response_model=Token)
def signup(creds: Credentials, db: Session = Depends(get_db)):
    exists = db.scalar(select(User).where(User.email == creds.email))
    if exists:
        raise HTTPException(status_code=400, detail="Email already registered")
    user = User(email=creds.email, hashed_password=pwd_context.hash(creds.password))
    db.add(user)
    db.commit()
    db.refresh(user)
    token = jwt.encode({"sub": str(user.id), "exp": datetime.utcnow() + timedelta(hours=8)}, SECRET, algorithm="HS256")
    return {"access_token": token}

@router.post("/login", response_model=Token)
def login(creds: Credentials, db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.email == creds.email))
    if not user or not pwd_context.verify(creds.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    token = jwt.encode({"sub": str(user.id), "exp": datetime.utcnow() + timedelta(hours=8)}, SECRET, algorithm="HS256")
    return {"access_token": token}
