from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Query
from sqlalchemy.orm import Session
from typing import List, Optional

from ..database import get_db
from ..models import Phone, Listing, InternalCondition
from ..schemas import PhoneCreate, PhoneOut, PhoneUpdate
from ..auth import require_admin
from ..services.pricing import auto_prices
from ..services.csv_utils import parse_csv

router = APIRouter(prefix="/phones", tags=["phones"])

@router.post("/", response_model=PhoneOut, dependencies=[Depends(require_admin)])
def create_phone(payload: PhoneCreate, db: Session = Depends(get_db)):
    phone = Phone(**payload.model_dump())
    # auto-calc prices if not provided
    if phone.price_x is None or phone.price_y is None or phone.price_z is None:
        prices = auto_prices(phone.base_price, phone.min_profit_amount)
        phone.price_x = phone.price_x or prices["X"]
        phone.price_y = phone.price_y or prices["Y"]
        phone.price_z = phone.price_z or prices["Z"]
    db.add(phone)
    db.commit()
    db.refresh(phone)
    return phone

@router.get("/", response_model=List[PhoneOut])
def list_phones(
    db: Session = Depends(get_db),
    q: Optional[str] = Query(default=None, description="Search brand/model substring"),
    brand: Optional[str] = None,
    condition: Optional[InternalCondition] = None,
    platform: Optional[str] = Query(default=None, pattern="^(X|Y|Z)$", description="Filter by platform listed status (has any listing record)"),
):
    query = db.query(Phone)
    if q:
        like = f"%{q.strip()}%"
        query = query.filter((Phone.brand.ilike(like)) | (Phone.model_name.ilike(like)))
    if brand:
        query = query.filter(Phone.brand == brand.strip())
    if condition:
        query = query.filter(Phone.condition == condition)
    phones = query.order_by(Phone.id.desc()).all()
    if platform:
        # Keep phones that have any listing on that platform
        phones = [p for p in phones if any(l.platform == platform for l in p.listings)]
    return phones

@router.get("/{phone_id}", response_model=PhoneOut)
def get_phone(phone_id: int, db: Session = Depends(get_db)):
    phone = db.query(Phone).get(phone_id)
    if not phone:
        raise HTTPException(404, "Phone not found")
    return phone

@router.patch("/{phone_id}", response_model=PhoneOut, dependencies=[Depends(require_admin)])
def update_phone(phone_id: int, payload: PhoneUpdate, db: Session = Depends(get_db)):
    phone = db.query(Phone).get(phone_id)
    if not phone:
        raise HTTPException(404, "Phone not found")
    data = payload.model_dump(exclude_unset=True)
    for k, v in data.items():
        setattr(phone, k, v)
    # Recalc prices if base/min_profit changed and no manual overrides in payload
    if ("base_price" in data or "min_profit_amount" in data) and not any(k in data for k in ("price_x","price_y","price_z")):
        prices = auto_prices(phone.base_price, phone.min_profit_amount)
        phone.price_x = prices["X"]
        phone.price_y = prices["Y"]
        phone.price_z = prices["Z"]
    db.add(phone)
    db.commit()
    db.refresh(phone)
    return phone

@router.delete("/{phone_id}", dependencies=[Depends(require_admin)])
def delete_phone(phone_id: int, db: Session = Depends(get_db)):
    phone = db.query(Phone).get(phone_id)
    if not phone:
        raise HTTPException(404, "Phone not found")
    db.delete(phone)
    db.commit()
    return {"ok": True}

@router.post("/bulk-csv", response_model=List[PhoneOut], dependencies=[Depends(require_admin)])
def bulk_upload_csv(file: UploadFile = File(...), db: Session = Depends(get_db)):
    if not file.filename.endswith(".csv"):
        raise HTTPException(400, "Please upload a .csv file")
    created = []
    try:
        for row in parse_csv(file.file):
            payload = PhoneCreate(
                brand=row["brand"],
                model_name=row["model_name"],
                storage=row.get("storage", ""),
                color=row.get("color", ""),
                condition=row["condition"],
                base_price=float(row["base_price"]),
                stock=int(row["stock"]),
                discontinued=str(row.get("discontinued","false")).lower() == "true",
                tags=row.get("tags",""),
                min_profit_amount=float(row.get("min_profit_amount", 0)),
                price_x=float(row["price_x"]) if row.get("price_x") else None,
                price_y=float(row["price_y"]) if row.get("price_y") else None,
                price_z=float(row["price_z"]) if row.get("price_z") else None,
            )
            phone = Phone(**payload.model_dump())
            if phone.price_x is None or phone.price_y is None or phone.price_z is None:
                prices = auto_prices(phone.base_price, phone.min_profit_amount)
                phone.price_x = phone.price_x or prices["X"]
                phone.price_y = phone.price_y or prices["Y"]
                phone.price_z = phone.price_z or prices["Z"]
            db.add(phone)
            db.flush()  # to get id
            created.append(phone)
        db.commit()
    except Exception as e:
        db.rollback()
        raise HTTPException(400, f"CSV error: {e}")
    return created

@router.post("/recalculate-prices")
def recalc_prices(db: Session = Depends(get_db), admin=Depends(require_admin)):
    phones = db.query(Phone).all()
    for p in phones:
        prices = auto_prices(p.base_price, p.min_profit_amount)
        p.price_x = prices["X"]
        p.price_y = prices["Y"]
        p.price_z = prices["Z"]
        db.add(p)
    db.commit()
    return {"updated": len(phones)}
