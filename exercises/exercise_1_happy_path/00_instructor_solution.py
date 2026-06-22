#!/usr/bin/env python3
"""Instructor solution for Exercise 1: happy-path 2-of-3 FROST signing."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from frost_workshop.bip445_adapter import (
    bip340_verify,
    build_session_context,
    describe_backend,
    load_or_create_2_of_3_fixture,
    nonce_agg,
    nonce_gen,
    partial_sig_agg,
    partial_sig_verify,
    partial_sign,
    select_signers,
)
from frost_workshop.pretty import print_kv, print_section
from frost_workshop.safety import (
    SECRET_PRINTING_WARNING,
    assert_not_production,
    print_educational_warning,
)


def parse_signers(text: str) -> list[int]:
    return [int(part.strip()) for part in text.split(",") if part.strip()]


def main() -> int:
    parser = argparse.ArgumentParser(description="Exercise 1 instructor solution")
    parser.add_argument(
        "--signers",
        default="1,3",
        help="comma-separated selected signer IDs, default: 1,3",
    )
    parser.add_argument(
        "--show-secrets",
        action="store_true",
        help="print secnonces for instructor debugging only",
    )
    args = parser.parse_args()

    assert_not_production()
    print_educational_warning()

    fixture = load_or_create_2_of_3_fixture()
    selected_ids = parse_signers(args.signers)
    selected_signers = select_signers(fixture, selected_ids)
    message = fixture.message

    print()
    print("Backend:")
    for line in describe_backend().splitlines():
        print(f"  {line}")

    print()
    print(f"Threshold policy: {fixture.threshold}-of-{fixture.num_signers}")
    print(f"Selected signers: {[signer.signer_id for signer in selected_signers]}")

    print_section("Threshold x-only pubkey:")
    print(f"  {fixture.threshold_public_key_xonly.hex()}")

    print_section("Message, 32 bytes:")
    print(f"  {message.hex()}")

    print_section("Round 1: nonce commitments")
    if args.show_secrets:
        print(f"  Warning: {SECRET_PRINTING_WARNING}")
    nonces = []
    for signer in selected_signers:
        nonce = nonce_gen(signer, message, session_id="exercise-1-happy-path")
        nonces.append(nonce)
        print_kv(f"signer {signer.signer_id} pubnonce", nonce.public_nonce.hex())
        if args.show_secrets:
            print_kv(
                f"signer {signer.signer_id} SECRET secnonce",
                bytes(nonce.secret_nonce).hex(),
            )

    aggregate_nonce = nonce_agg(nonces)
    print_kv("aggregate nonce", aggregate_nonce.data.hex())

    session_context = build_session_context(
        fixture, selected_signers, message, aggregate_nonce
    )

    print_section("Round 2: partial signatures")
    partial_sigs = []
    for signer, nonce in zip(selected_signers, nonces):
        partial = partial_sign(signer, nonce, session_context)
        partial_sigs.append(partial)
        print_kv(f"signer {signer.signer_id} partial sig", partial.data.hex())

    print_section("Partial signature verification:")
    all_partials_ok = True
    for signer, nonce, partial in zip(selected_signers, nonces, partial_sigs):
        ok = partial_sig_verify(fixture, signer, nonce.public_nonce, partial, session_context)
        all_partials_ok = all_partials_ok and ok
        print_kv(f"signer {signer.signer_id}", "OK" if ok else "INVALID")

    if not all_partials_ok:
        print("Partial signature verification failed.")
        return 1

    final_sig = partial_sig_agg(fixture, selected_signers, partial_sigs, session_context)

    print_section("Final BIP340 signature, 64 bytes:")
    print(f"  {final_sig.hex()}")

    ok = bip340_verify(fixture.threshold_public_key_xonly, message, final_sig)
    print()
    print(f"BIP340 verification: {'OK' if ok else 'FAILED'}")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
