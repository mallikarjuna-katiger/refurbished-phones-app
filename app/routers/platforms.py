from fastapi import APIRouter, Depends, HTTPException, Path
from sqlalchemy.orm import Session
from typing import Literal

from ..database import get_db
from ..models import Phone, Listing
from ..auth import require_admin
from ..services.pricing import net_payout
from ..services.platform_simulator import can_list_on_platform, map_condition

router = APIRouter(prefix="/platforms", tags=["platforms"])

@router.post("/{platform}/list/{phone_id}")
def list_phone(
    platform: Literal["X","Y","Z"] = Path(..., description="Platform: X, Y, or Z"),
    phone_id: int = Path(..., ge=1),
    db: Session = Depends(get_db),
    admin=Depends(require_admin),
):
    phone = db.query(Phone).get(phone_id)
    if not phone:
        raise HTTPException(404, "Phone not found")

    ok, msg = can_list_on_platform(phone, platform)
    if not ok:
        listing = Listing(phone_id=phone.id, platform=platform, status="failed", message=msg)
        db.add(listing)
        db.commit()
        return {"status": "failed", "message": msg}

    price_lookup = {"X": phone.price_x, "Y": phone.price_y, "Z": phone.price_z}
    price = price_lookup[platform]
    if price is None:
        msg = f"No price set for platform {platform}"
        listing = Listing(phone_id=phone.id, platform=platform, status="failed", message=msg)
        db.add(listing); db.commit()
        return {"status": "failed", "message": msg}

    payout = net_payout(price, platform)
    profit = round(payout - phone.base_price, 2)
    if profit < phone.min_profit_amount:
        msg = f"Unprofitable on {platform}: profit {profit} < min {phone.min_profit_amount}"
        listing = Listing(phone_id=phone.id, platform=platform, status="failed", message=msg, suggested_price=price)
        db.add(listing); db.commit()
        return {"status": "failed", "message": msg, "suggested_price": price}

    mapped_condition = map_condition(platform, phone.condition)
    # Simulate success
    listing = Listing(phone_id=phone.id, platform=platform, status="success",
                      message=f"Listed on {platform} as '{mapped_condition}' at ${price}", suggested_price=price)
    db.add(listing)
    db.commit()
    return {"status": "success", "message": listing.message, "payout": payout, "profit": profit}
