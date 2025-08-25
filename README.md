# Refurbished Phone Selling — FastAPI Backend

This is a **complete, runnable** FastAPI backend that fulfills the assignment requirements:

- Phone inventory CRUD, stock management, tags (e.g., discontinued/out-of-stock)
- **Bulk CSV upload**
- **Search & filter** (brand, model, condition, platform listing status)
- **Automated, platform-specific pricing** (X, Y, Z) & manual overrides
- **Avoid unprofitable listings** (set per-phone `min_profit_amount` threshold)
- **Prevent listing out-of-stock** phones
- **Condition mapping** per platform (and error if unsupported)
- **Mock auth** (JWT) + validation & sanitization
- **End-to-end demo** via Swagger UI (`/docs`)

> Platforms fee rules used here:
> - X: 10% fee
> - Y: 8% fee + $2 fixed
> - Z: 12% fee

## Quickstart

1. **Create & activate venv** (Windows PowerShell shown; macOS/Linux use your shell):
   ```ps1
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```
   macOS/Linux:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

2. **Install deps**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the server**:
   ```bash
   uvicorn app.main:app --reload
   ```

4. Open **http://127.0.0.1:8000/docs** for the **Swagger UI** demo.
   - First, `POST /auth/login` with the default admin credentials:
     - username: `admin`
     - password: `admin123`
   - Copy the returned token.
   - Click the **Authorize** button in Swagger (`top right`) and paste `Bearer <token>`.

## Demo Script (5–10 minutes)

1. **Create a phone**: `POST /phones/` (or use `POST /phones/bulk-csv` to upload `sample_data.csv`).
2. **List inventory**: `GET /phones/?q=&brand=&condition=&platform=` with filters.
3. **Trigger automated price update** for all phones: `POST /phones/recalculate-prices`.
4. **Attempt listing to a platform** (X/Y/Z): `POST /platforms/{platform}/list/{phone_id}`.
   - Shows **errors** if: unprofitable for that platform, `stock == 0`, `discontinued == true`, or **unsupported condition** on that platform.
5. **Verify listing status** on the phone: `GET /phones/{id}` (see `listings` array with last attempt).

## CSV Bulk Upload

Use the included `sample_data.csv` (or follow this schema):

```csv
brand,model_name,storage,color,condition,base_price,stock,discontinued,tags,min_profit_amount,price_x,price_y,price_z
Apple,iPhone 12,128GB,Black,AS_NEW,400,5,false,"popular,5G",20,,,
Samsung,Galaxy S21,256GB,Silver,GOOD,350,0,false,"out-of-stock",15,,,
Nokia,3310,16MB,Blue,SCRAP,10,50,true,"legacy",0,,,
```

- **condition** allowed: `NEW`, `AS_NEW`, `GOOD`, `SCRAP`
- **price_x/price_y/price_z** (optional): set to manually override; otherwise they are auto-calculated.
- `min_profit_amount` (default `0`): minimum profit required **after fees** for a platform to allow listing.

## Tests

Run:
```bash
pytest -q
```

## Notes

- Data persisted in `phones.db` (SQLite). Change `DATABASE_URL` in `.env` if needed.
- Default admin: `admin` / `admin123`. Change in `app/auth.py` if you like.
- Pricing formula to *meet profit threshold*:
  ```
  # net_payout = price * (1 - percent_fee) - fixed_fee
  # profit = net_payout - base_price
  # require: profit >= min_profit_amount
  # So the minimal price is:
  price_min = (base_price + min_profit_amount + fixed_fee) / (1 - percent_fee)
  ```
