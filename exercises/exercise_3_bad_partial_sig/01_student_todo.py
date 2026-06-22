#!/usr/bin/env python3
"""Student TODO for Exercise 3: verify partial signatures and assign blame."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from frost_workshop.bip445_adapter import (
    build_session_context,
    corrupt_one_byte,
    load_or_create_2_of_3_fixture,
    nonce_agg,
    nonce_gen,
    partial_sig_verify,
    partial_sign,
    select_signers,
)
from frost_workshop.types import PartialSignature


def main() -> int:
    fixture = load_or_create_2_of_3_fixture()
    selected_signers = select_signers(fixture, [1, 3])
    message = fixture.message

    nonces = [nonce_gen(signer, message) for signer in selected_signers]
    aggregate_nonce = nonce_agg(nonces)
    session_context = build_session_context(
        fixture, selected_signers, message, aggregate_nonce
    )
    partial_sigs = [
        partial_sign(signer, nonce, session_context)
        for signer, nonce in zip(selected_signers, nonces)
    ]

    # TODO 1: Verify each partial signature before aggregation.
    for signer, nonce, partial in zip(selected_signers, nonces, partial_sigs):
        assert ...

    # TODO 2: Corrupt one selected signer's partial signature.
    corrupted = [...]

    # TODO 3: Re-run partial signature verification.
    bad_signers = []
    for signer, nonce, partial in zip(selected_signers, nonces, corrupted):
        ok = ...
        if not ok:
            bad_signers.append(signer.signer_id)

    # TODO 4: Refuse aggregation if any partial signature is invalid.
    assert ...
    print("Aggregation refused because at least one partial signature is invalid.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
