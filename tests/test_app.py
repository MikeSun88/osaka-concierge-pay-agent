import sys; sys.path.insert(0, ".")
from app import answer, payment_request

def test_price_exact():
    assert "¥980" in answer("How much is beef udon?")
def test_never_invents():
    assert "I don't know" in answer("Do you have pizza?")
def test_payment_request():
    r = payment_request("GABC", "memo-1")
    assert r["amount"] == "0.10" and r["network"] == "stellar-testnet" and "memo-1" in r["pay_uri"]
