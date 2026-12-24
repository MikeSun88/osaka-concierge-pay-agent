#!/usr/bin/env python3
"""Create two throwaway Stellar TESTNET accounts (Friendbot-funded, free),
pay the concierge 0.10 XLM with an invoice memo, save public proof only.
Secret keys are generated in memory and never written to disk."""
import json, urllib.request
from stellar_sdk import Keypair, Server, TransactionBuilder, Network, Asset

server = Server("https://horizon-testnet.stellar.org")
tourist, concierge = Keypair.random(), Keypair.random()
for kp in (tourist, concierge):
    urllib.request.urlopen(urllib.request.Request(f"https://friendbot.stellar.org?addr={kp.public_key}", headers={"User-Agent":"Mozilla/5.0"}), timeout=30).read()

memo = "osaka-concierge-answer-1"
account = server.load_account(tourist.public_key)
tx = (TransactionBuilder(account, Network.TESTNET_NETWORK_PASSPHRASE, base_fee=100)
      .add_text_memo(memo)
      .append_payment_op(concierge.public_key, Asset.native(), "0.10")
      .set_timeout(60).build())
tx.sign(tourist)
resp = server.submit_transaction(tx)
proof = {"network": "stellar-testnet", "tourist_account": tourist.public_key,
         "concierge_account": concierge.public_key, "memo": memo,
         "amount_xlm": "0.10", "tx_hash": resp["hash"], "ledger": resp["ledger"],
         "explorer": f"https://stellar.expert/explorer/testnet/tx/{resp['hash']}"}
json.dump(proof, open("proof.json", "w"), indent=2)
print(json.dumps(proof, indent=2))
