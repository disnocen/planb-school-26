#!/usr/bin/env python3
"""Student TODO for Exercise 1: produce one normal BIP340 signature."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from frost_workshop.bip445_adapter import (
    bip340_verify,
    build_session_context,
    load_or_create_2_of_3_fixture,
    nonce_agg,
    nonce_gen,
    partial_sig_agg,
    partial_sig_verify,
    partial_sign,
    select_signers,
)


def main() -> int:
    fixture = load_or_create_2_of_3_fixture()
    message = fixture.message

    # TODO 1: Select any valid subset of two signers.
    # Long-term secret: each selected signer has a signer secret share.
    selected_signers = select_signers(fixture, [...])

    # TODO 2: Run NonceGen for each selected signer and collect public nonces.
    # Secret: secret_nonce / secnonce. Public: public_nonce / pubnonce.
    nonces = [...]

    # TODO 3: Aggregate nonces, build the session, and ask each signer for a
    # partial signature.
    aggregate_nonce = ...
    session_context = ...
    partial_sigs = [...]

    for signer, nonce, partial in zip(selected_signers, nonces, partial_sigs):
        assert partial_sig_verify(
            fixture, signer, nonce.public_nonce, partial, session_context
        )

    # TODO 4: Aggregate partial signatures and verify the final BIP340 signature.
    final_sig = ...
    assert ...

    print("BIP340 verification: OK")
    print(final_sig.hex())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
