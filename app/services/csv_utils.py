import csv
from typing import List, Dict, Any, Iterable

REQUIRED_COLUMNS = [
    "brand","model_name","storage","color","condition","base_price","stock","discontinued","tags","min_profit_amount"
]

OPTIONAL_PRICE_COLUMNS = ["price_x","price_y","price_z"]

def parse_csv(fp) -> Iterable[Dict[str, Any]]:
    reader = csv.DictReader((line.decode("utf-8") for line in fp))
    missing = [c for c in REQUIRED_COLUMNS if c not in reader.fieldnames]
    if missing:
        raise ValueError(f"Missing columns: {missing}")
    for row in reader:
        yield row
