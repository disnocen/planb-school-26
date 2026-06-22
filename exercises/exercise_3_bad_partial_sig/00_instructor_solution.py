#!/usr/bin/env python3
"""Instructor solution for Exercise 3: bad partial signature and blame."""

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
from frost_workshop.safety import assert_not_production, print_educational_warning


def main() -> int:
    assert_not_production()
    print_educational_warning()

    fixture = load_or_create_2_of_3_fixture()
    selected_signers = select_signers(fixture, [1, 3])
    message = fixture.message

    nonces = [
        nonce_gen(signer, message, session_id="exercise-3-bad-partial")
        for signer in selected_signers
    ]
    aggregate_nonce = nonce_agg(nonces)
    session_context = build_session_context(
        fixture, selected_signers, message, aggregate_nonce
    )
    partial_sigs = [
        partial_sign(signer, nonce, session_context)
        for signer, nonce in zip(selected_signers, nonces)
    ]

    print()
    print("Normal partial signature verification:")
    for signer, nonce, partial in zip(selected_signers, nonces, partial_sigs):
        ok = partial_sig_verify(fixture, signer, nonce.public_nonce, partial, session_context)
        print(f"  signer {signer.signer_id}: {'OK' if ok else 'INVALID'}")
        if not ok:
            return 1

    corrupted = []
    for partial in partial_sigs:
        if partial.signer_id == 3:
            corrupted.append(
                PartialSignature(
                    signer_id=partial.signer_id,
                    data=corrupt_one_byte(partial.data),
                )
            )
        else:
            corrupted.append(partial)

    print()
    print("Injecting fault:")
    print("  flipped one byte in signer 3 partial signature")

    print()
    print("After corruption:")
    bad_signers = []
    for signer, nonce, partial in zip(selected_signers, nonces, corrupted):
        ok = partial_sig_verify(fixture, signer, nonce.public_nonce, partial, session_context)
        print(f"  signer {signer.signer_id}: {'OK' if ok else 'INVALID'}")
        if not ok:
            bad_signers.append(signer.signer_id)

    print()
    print("Blame result:")
    if bad_signers == [3]:
        print("  bad signer identified: 3")
    else:
        print(f"  bad signer identification failed: {bad_signers}")
        return 1

    print()
    if bad_signers:
        print("Aggregation refused because at least one partial signature is invalid.")
        return 0

    print("Aggregation was not refused.")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
