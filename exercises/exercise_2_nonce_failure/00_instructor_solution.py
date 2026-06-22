#!/usr/bin/env python3
"""Instructor solution for Exercise 2: nonce/state-machine failure."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from frost_workshop.educational_nonce_attack import (
    NonceReuseError,
    SafeNonceStateMachine,
    build_nonce_reuse_transcript,
)
from frost_workshop.safety import assert_not_production, print_educational_warning


def scalar_hex(value: int) -> str:
    return f"{value:064x}"


def main() -> int:
    assert_not_production()
    print_educational_warning()

    print()
    print("Part A: safe signer state machine")
    machine = SafeNonceStateMachine()
    nonce = machine.generate("session A")
    print("  Generated nonce for session A")
    machine.use(nonce)
    print("  Used nonce for session A")
    try:
        machine.use(nonce)
    except NonceReuseError:
        print("  Attempted reuse of session A nonce: REJECTED")
    else:
        print("  Attempted reuse of session A nonce: ACCEPTED")
        return 1

    print()
    print("Part B: educational nonce-reuse algebra")
    transcript = build_nonce_reuse_transcript()
    print(f"  original x:  {scalar_hex(transcript.x)}")
    print(f"  reused k:    {scalar_hex(transcript.k)}")
    print(f"  e1:          {scalar_hex(transcript.e1)}")
    print(f"  e2:          {scalar_hex(transcript.e2)}")
    print(f"  s1:          {scalar_hex(transcript.s1)}")
    print(f"  s2:          {scalar_hex(transcript.s2)}")
    print(f"  recovered x: {scalar_hex(transcript.recovered_x)}")

    print()
    if transcript.recovered_x == transcript.x:
        print("Nonce reuse demonstration: recovered_x == original_x")
        return 0
    print("Nonce reuse demonstration: FAILED")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())

 