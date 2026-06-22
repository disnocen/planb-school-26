#!/usr/bin/env python3
"""Student TODO for Exercise 2: recover a secret from nonce reuse."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from frost_workshop.educational_nonce_attack import build_nonce_reuse_transcript


def main() -> int:
    transcript = build_nonce_reuse_transcript()
    q = transcript.q

    # TODO 1: Compute numerator = s1 - s2 mod q.
    numerator = ...

    # TODO 2: Compute denominator = e1 - e2 mod q.
    denominator = ...

    # TODO 3: Invert denominator modulo q.
    denominator_inv = ...

    # TODO 4: Recover x  = numerator * denominator_inv mod q.
    recovered_x = ...

    assert recovered_x == transcript.x
    print("Nonce reuse demonstration: recovered_x == original_x")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
