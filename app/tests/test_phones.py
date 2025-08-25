from fastapi.testclient import TestClient
from app.main import app
from app.database import Base, engine

client = TestClient(app)

def get_token():
    # Ensure startup ran
    Base.metadata.create_all(bind=engine)
    r = client.post("/auth/login", json={"username":"admin","password":"admin123"})
    assert r.status_code == 200, r.text
    return r.json()["access_token"]

def test_phone_crud_flow():
    token = get_token()
    headers = {"Authorization": f"Bearer {token}"}
    payload = {
        "brand": "Apple",
        "model_name": "iPhone 12",
        "storage": "128GB",
        "color": "Black",
        "condition": "AS_NEW",
        "base_price": 400,
        "stock": 5,
        "discontinued": False,
        "tags": "popular",
        "min_profit_amount": 20
    }
    r = client.post("/phones/", json=payload, headers=headers)
    assert r.status_code == 200, r.text
    phone = r.json()
    pid = phone["id"]

    # list and search
    r = client.get("/phones/?q=iPhone")
    assert r.status_code == 200
    assert any(p["id"] == pid for p in r.json())

    # list to platform X
    r = client.post(f"/platforms/X/list/{pid}", headers=headers)
    assert r.status_code == 200
    j = r.json()
    assert "status" in j

    # update stock to 0 and try list -> should fail
    r = client.patch(f"/phones/{pid}", json={"stock":0}, headers=headers)
    assert r.status_code == 200
    r = client.post(f"/platforms/X/list/{pid}", headers=headers)
    assert r.status_code == 200
    assert r.json()["status"] == "failed"
