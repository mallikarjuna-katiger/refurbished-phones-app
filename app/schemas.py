from pydantic import BaseModel, field_validator, Field
from typing import Optional, List
from enum import Enum

class InternalCondition(str, Enum):
    NEW = "NEW"
    AS_NEW = "AS_NEW"
    GOOD = "GOOD"
    SCRAP = "SCRAP"

def _clean_str(v: Optional[str]) -> Optional[str]:
    if v is None:
        return v
    v = v.strip()
    # rudimentary sanitization: collapse spaces and strip quotes
    return v.replace('\n', ' ').replace('\r', ' ').replace('\t', ' ').strip('"\'')

class PhoneBase(BaseModel):
    brand: str = Field(..., min_length=1, max_length=100)
    model_name: str = Field(..., min_length=1, max_length=100)
    storage: Optional[str] = Field(default="", max_length=50)
    color: Optional[str] = Field(default="", max_length=50)
    condition: InternalCondition
    base_price: float = Field(..., ge=0)
    stock: int = Field(0, ge=0)
    discontinued: bool = False
    tags: Optional[str] = ""
    min_profit_amount: float = Field(0, ge=0)
    price_x: Optional[float] = Field(default=None, ge=0)
    price_y: Optional[float] = Field(default=None, ge=0)
    price_z: Optional[float] = Field(default=None, ge=0)

    @field_validator("brand", "model_name", "storage", "color", "tags")
    @classmethod
    def clean_text(cls, v):
        return _clean_str(v)

class PhoneCreate(PhoneBase):
    pass

class PhoneUpdate(BaseModel):
    brand: Optional[str] = Field(default=None, max_length=100)
    model_name: Optional[str] = Field(default=None, max_length=100)
    storage: Optional[str] = Field(default=None, max_length=50)
    color: Optional[str] = Field(default=None, max_length=50)
    condition: Optional[InternalCondition] = None
    base_price: Optional[float] = Field(default=None, ge=0)
    stock: Optional[int] = Field(default=None, ge=0)
    discontinued: Optional[bool] = None
    tags: Optional[str] = None
    min_profit_amount: Optional[float] = Field(default=None, ge=0)
    price_x: Optional[float] = Field(default=None, ge=0)
    price_y: Optional[float] = Field(default=None, ge=0)
    price_z: Optional[float] = Field(default=None, ge=0)

    @field_validator("brand", "model_name", "storage", "color", "tags")
    @classmethod
    def clean_text(cls, v):
        return _clean_str(v) if v is not None else v

class ListingOut(BaseModel):
    id: int
    platform: str
    status: str
    message: str
    suggested_price: Optional[float]

    class Config:
        from_attributes = True

class PhoneOut(BaseModel):
    id: int
    brand: str
    model_name: str
    storage: Optional[str]
    color: Optional[str]
    condition: InternalCondition
    base_price: float
    stock: int
    discontinued: bool
    tags: Optional[str]
    min_profit_amount: float
    price_x: Optional[float]
    price_y: Optional[float]
    price_z: Optional[float]
    listings: List[ListingOut] = []

    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"

class LoginRequest(BaseModel):
    username: str
    password: str
