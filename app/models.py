from sqlalchemy import Column, Integer, String, Float, Boolean, Enum, ForeignKey, DateTime, Text
from sqlalchemy.orm import relationship
from datetime import datetime
from enum import Enum as PyEnum

from .database import Base

class InternalCondition(str, PyEnum):
    NEW = "NEW"
    AS_NEW = "AS_NEW"
    GOOD = "GOOD"
    SCRAP = "SCRAP"

class Phone(Base):
    __tablename__ = "phones"
    id = Column(Integer, primary_key=True, index=True)
    brand = Column(String(100), index=True, nullable=False)
    model_name = Column(String(100), index=True, nullable=False)
    storage = Column(String(50), nullable=True, default="")
    color = Column(String(50), nullable=True, default="")
    condition = Column(Enum(InternalCondition), index=True, nullable=False)
    base_price = Column(Float, nullable=False)
    stock = Column(Integer, default=0, nullable=False)
    discontinued = Column(Boolean, default=False, nullable=False)
    tags = Column(Text, default="")

    # Platform-specific pricing (can be auto or manual override)
    price_x = Column(Float, nullable=True)
    price_y = Column(Float, nullable=True)
    price_z = Column(Float, nullable=True)

    # Profit requirement (per phone)
    min_profit_amount = Column(Float, default=0.0, nullable=False)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    listings = relationship("Listing", back_populates="phone", cascade="all, delete-orphan")

class Listing(Base):
    __tablename__ = "listings"
    id = Column(Integer, primary_key=True, index=True)
    phone_id = Column(Integer, ForeignKey("phones.id", ondelete="CASCADE"), nullable=False)
    platform = Column(String(1), index=True)  # 'X' | 'Y' | 'Z'
    status = Column(String(20), index=True)   # 'success' | 'failed'
    message = Column(Text, default="")
    suggested_price = Column(Float, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    phone = relationship("Phone", back_populates="listings")

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    password_hash = Column(String(200), nullable=False)
    is_admin = Column(Boolean, default=True, nullable=False)
