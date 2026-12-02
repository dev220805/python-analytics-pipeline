from sqlalchemy.orm import declarative_base, relationship
from sqlalchemy import Column, Integer, String, DateTime, Float, ForeignKey, text
from datetime import datetime

Base = declarative_base()

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    email = Column(String(255), unique=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    role = Column(String(50), nullable=True)  # Preference: nullable role

class Dataset(Base):
    __tablename__ = "datasets"
    id = Column(Integer, primary_key=True)
    name = Column(String(255), nullable=False)
    source = Column(String(255), nullable=True)
    created_at = Column(DateTime, server_default=text("NOW()"))

class Record(Base):
    __tablename__ = "records"
    id = Column(Integer, primary_key=True)
    dataset_id = Column(Integer, ForeignKey("datasets.id", ondelete="CASCADE"), index=True)
    ts = Column(DateTime, nullable=False)
    category = Column(String(120), nullable=True)
    value = Column(Float, nullable=True)

    dataset = relationship("Dataset")
