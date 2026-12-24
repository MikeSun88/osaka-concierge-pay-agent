# Osaka Concierge Pay Agent — Stellar testnet

Pay-per-answer AI concierge for Osaka tourists, paid in XLM on Stellar.
Built during Stellar Hacks: Full Orbit (Dec 14–29, 2026) by Erick (@MikeSun88), Osaka.

**What it does:** A tourist asks about a Japanese menu. The agent answers in plain
English using ONLY the menu text the shop supplied — it never invents prices,
items, or allergens; unknown items get "I don't know, ask staff." Each answer
carries a Stellar payment request (0.10 XLM + invoice memo, SEP-7 `web+stellar:pay`
URI). The agent verifies payment on Horizon before unlocking the full answer —
an x402-style agent-payment loop, Stellar-native.

**Honest status:** concierge brain is rule-based over a sample menu (reuse of my
Osaka English Concierge prompt rules); the Stellar payment + verification loop is
real and live on testnet. No mainnet, no real money.

## On-chain proof (testnet)
- Tx: `89edef5f9a7e79f8df1c0a5ec482596617d5ec187567bed3e627f4d713f3afea` (ledger 6424624)
- Explorer: https://stellar.expert/explorer/testnet/tx/89edef5f9a7e79f8df1c0a5ec482596617d5ec187567bed3e627f4d713f3afea
- Tourist: `GBP2YH7YJNF4KRVTJXR3LNPXKC33HDI6E5PKT2TKJ3FNNZMRPKVIO7VB`
- Concierge: `GBPWEJF56E5L7ZR2Y3M7CTWGSSWTXNILNXUDA3SWXP2HTMQM765CWNDQ`
- Memo: `osaka-concierge-answer-1`, amount 0.10 XLM. See `proof.json`.

## Run it (one command)
```
python3 app.py demo        # answer + payment request + live Horizon verification
python3 app.py ask "How much is the tempura set meal?"
```
No dependencies for the demo. To make a fresh testnet payment:
```
pip install stellar-sdk && python3 scripts/testnet_pay.py
```
Tests: `pip install pytest && python3 -m pytest tests/ -q` (3 passed).

## Who it's for
Small Osaka shops that can't staff English support, and tourists who want a
trustworthy answer for a few cents — paid per answer, no subscription, no card.
