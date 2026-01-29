"""
blockchain_sim.py
-----------------
Mock blockchain ledger that validates and stores public transactions.
"""

from __future__ import annotations

from crypto_core import SchnorrCore


class MockBlockchain:
    """Public ledger simulator that only verifies signatures with public data."""

    def __init__(self) -> None:
        self.ledger: dict[str, dict[str, object]] = {}

    def broadcast_transaction(self, tx_id: str, pub_key_point, message_bytes: bytes, signature) -> bool:
        """Verify and record a transaction broadcast to the network."""
        if SchnorrCore.verify(message_bytes, pub_key_point, signature):
            self.ledger[tx_id] = {
                "message": message_bytes,
                "pub_key": pub_key_point,
                "signature": signature,
            }
            print(f"✅ [BlockMined] Tx {tx_id} confirmed on-chain.")
            return True

        print(f"❌ [Reject] Tx {tx_id} has invalid signature.")
        return False

    def get_witness(self, tx_id: str):
        # Simulates a light client scanning the chain for a transaction's witness.
        record = self.ledger.get(tx_id)
        if record is None:
            return None
        return record.get("signature")


if __name__ == "__main__":
    chain = MockBlockchain()
    sc = SchnorrCore

    # 1) Generate a temporary keypair.
    priv_key = sc._rand_scalar()
    pub_key = sc.pubkey_gen(priv_key)

    # 2) Sign a message.
    message = b"Alice pays Bob"
    signature = sc.sign(message, priv_key)

    # 3) Broadcast a valid transaction (should succeed).
    chain.broadcast_transaction("tx001", pub_key, message, signature)

    # 4) Tamper with the signature (should fail).
    R, s = signature
    bad_signature = (R, sc._mod_n(s + 1))
    chain.broadcast_transaction("tx002", pub_key, message, bad_signature)

    # 5) Read witness back from the ledger.
    witness = chain.get_witness("tx001")
    print(f"Witness for tx001 found? {witness is not None}")
