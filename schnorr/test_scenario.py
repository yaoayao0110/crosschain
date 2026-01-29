"""
test_scenario.py
----------------
Integration test for the Alice -> Bob -> Carol adaptor-signature swap flow.
"""

from __future__ import annotations

import crypto_core
import blockchain_sim
import wallet_agent

from ecpy.curves import Curve


curve = Curve.get_curve("secp256k1")
G = curve.generator
n = curve.order


def _fmt_point(label: str, point) -> str:
    encoded = crypto_core.SchnorrCore.encode_point(point, compressed=True).hex()
    return f"{label}: {encoded}"


def run_simulation() -> None:
    print("=== Step 1: Setup ===")
    chain = blockchain_sim.MockBlockchain()
    alice = wallet_agent.WalletAgent("Alice", chain)
    bob = wallet_agent.WalletAgent("Bob", chain)
    carol = wallet_agent.WalletAgent("Carol", chain)

    print(_fmt_point("Alice pubkey", alice.public_key))
    print(_fmt_point("Bob pubkey", bob.public_key))
    print(_fmt_point("Carol pubkey", carol.public_key))

    print("=== Step 2: Key Aggregation ===")
    T_lock_AB = curve.add_point(alice.public_key, carol.public_key)
    T_lock_BC = curve.add_point(
        curve.add_point(alice.public_key, bob.public_key),
        carol.public_key,
    )
    print(_fmt_point("T_lock_AB", T_lock_AB))
    print(_fmt_point("T_lock_BC", T_lock_BC))

    print("=== Step 3: Locking ===")
    msg_ab = b"Payment Alice to Bob"
    msg_bc = b"Payment Bob to Carol"
    t_c = carol.private_key
    adaptor_sig_AB = alice.create_adaptor_offer(msg_ab, bob.public_key, t_c)
    adaptor_sig_BC = bob.create_adaptor_offer(msg_bc, carol.public_key, t_c)
    print("Alice prepared adaptor signature for Bob.")
    print("Bob prepared adaptor signature for Carol.")
    print("Adaptor secret uses Carol's t_C (T_C = Carol pubkey).")

    print("=== Step 4: Off-chain Secret Passing ===")
    partial_secret = (alice.private_key + bob.private_key) % n
    print("Alice sends (t_A + t_B) to Carol off-chain.")

    print("=== Step 5: Carol Claims ===")
    full_secret_Carol = (partial_secret + carol.private_key) % n
    derived_pub = curve.mul_point(full_secret_Carol, G)
    assert derived_pub == T_lock_BC, "Carol's full secret does not match T_lock_BC"
    ok_bc = carol.claim_funds(
        "Tx_Bob_to_Carol",
        msg_bc,
        bob.public_key,
        t_c,
        adaptor_sig_BC,
    )
    assert ok_bc, "Tx_Bob_to_Carol should be valid"

    print("=== Step 6: Bob Settles ===")
    extracted_secret = bob.monitor_and_extract("Tx_Bob_to_Carol", adaptor_sig_BC)
    assert extracted_secret is not None, "Bob did not find Tx_Bob_to_Carol on-chain"
    assert extracted_secret == t_c, "Extracted secret should match t_C"
    secret_for_Alice = extracted_secret
    ok_ab = bob.claim_funds(
        "Tx_Alice_to_Bob",
        msg_ab,
        alice.public_key,
        secret_for_Alice,
        adaptor_sig_AB,
    )
    assert ok_ab, "Tx_Alice_to_Bob should be valid"

    print("=== Simulation Complete ===")


if __name__ == "__main__":
    run_simulation()
