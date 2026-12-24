#!/usr/bin/env python3
"""Osaka Concierge Pay Agent — pay-per-answer AI concierge on Stellar testnet.

Flow (x402-style agent payment, Stellar-native):
1. Tourist asks a menu question (Japanese menu text supplied by the shop).
2. Agent answers in plain English, NEVER inventing prices/items/allergens.
3. Each answer carries a Stellar payment request: amount + destination + memo.
4. Payer (tourist or their agent) pays on Stellar testnet with that memo.
5. Agent verifies the payment on Horizon testnet before unlocking the full answer.

Testnet only. No mainnet, no real money, no secrets in this repo.
"""
import json, re, sys, urllib.request

HORIZON = "https://horizon-testnet.stellar.org"
PRICE_XLM = "0.10"  # per answer, testnet

MENU = [
    {"jp": "牛肉うどん", "en": "Beef udon", "price": "¥980", "note": "beef, wheat noodles"},
    {"jp": "天ぷら定食", "en": "Tempura set meal", "price": "¥1,280", "note": "shrimp + vegetables, rice, miso soup"},
    {"jp": "抹茶ラテ", "en": "Matcha latte", "price": "¥550", "note": "milk"},
]

def answer(question: str) -> str:
    """Rule-based concierge. Only facts from MENU; unknown = say so."""
    q = question.lower()
    hits = [m for m in MENU if m["en"].split()[0].lower() in q or m["jp"] in question]
    if not hits:
        return ("I don't know — that item is not on the menu text I was given. "
                "Please ask the staff. I never guess prices or allergens.")
    lines = [f"{m['en']} ({m['jp']}): {m['price']} — {m['note']}" for m in hits]
    return "\n".join(lines)

def payment_request(destination: str, memo: str) -> dict:
    return {"network": "stellar-testnet", "asset": "XLM", "amount": PRICE_XLM,
            "destination": destination, "memo": memo,
            "pay_uri": f"web+stellar:pay?destination={destination}&amount={PRICE_XLM}&memo={memo}"}

def verify_payment(tx_hash: str, destination: str, memo: str) -> dict:
    """Check a real testnet tx on Horizon: memo + payment to destination."""
    with urllib.request.urlopen(f"{HORIZON}/transactions/{tx_hash}", timeout=20) as r:
        tx = json.load(r)
    with urllib.request.urlopen(f"{HORIZON}/transactions/{tx_hash}/operations", timeout=20) as r:
        ops = json.load(r)["_embedded"]["records"]
    pays = [o for o in ops if o.get("type") == "payment" and o.get("to") == destination]
    ok = tx.get("successful") and tx.get("memo") == memo and bool(pays)
    return {"verified": bool(ok), "memo": tx.get("memo"),
            "payments": [{"from": p["from"], "amount": p["amount"], "asset": p.get("asset_type")} for p in pays],
            "ledger": tx.get("ledger")}

if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "demo"
    if cmd == "ask":
        print(answer(" ".join(sys.argv[2:])))
    elif cmd == "verify":
        print(json.dumps(verify_payment(sys.argv[2], sys.argv[3], sys.argv[4]), indent=2))
    else:  # demo: answer + payment request (destination from proof.json if present)
        print(answer("How much is the beef udon?"))
        print(answer("Do you have pizza?"))
        try:
            proof = json.load(open("proof.json"))
            print(json.dumps(payment_request(proof["concierge_account"], proof["memo"]), indent=2))
            print(json.dumps(verify_payment(proof["tx_hash"], proof["concierge_account"], proof["memo"]), indent=2))
        except FileNotFoundError:
            print("Run scripts/testnet_pay.py first to create proof.json")
