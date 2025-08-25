from app.services.pricing import min_price_for_profit, net_payout

def test_min_price_and_payout_x():
    # base 100, min profit 0, X fee 10% -> price must be 111.11.. -> 111.11 rounded 2 dp
    price = min_price_for_profit(100.0, 0.0, "X")
    assert isinstance(price, float)
    payout = net_payout(price, "X")
    # payout should be >= 100 within rounding
    assert payout >= 100.0 - 0.01

def test_min_price_and_payout_y():
    # base 100, min profit 0, Y fee 8% + $2
    price = min_price_for_profit(100.0, 0.0, "Y")
    payout = net_payout(price, "Y")
    assert payout >= 100.0 - 0.01
