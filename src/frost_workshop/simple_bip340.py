"""Stable BIP340 verification wrapper for workshop outputs."""

from __future__ import annotations

import sys
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[2]
VENDOR_PYTHON = REPO_ROOT / "vendor" / "bip-frost-signing" / "python"
SECP256K1LAB_SRC = VENDOR_PYTHON / "secp256k1lab" / "src"


def _ensure_reference_paths() -> None:
    if not VENDOR_PYTHON.exists():
        raise RuntimeError(
            "BIP445 reference implementation not found. Run: make fetch-bip445"
        )
    for path in (VENDOR_PYTHON, SECP256K1LAB_SRC):
        text = str(path)
        if text not in sys.path:
            sys.path.insert(0, text)


def verify_bip340(xonly_pubkey: bytes, msg32: bytes, sig64: bytes) -> bool:
    """Verify a BIP340 signature using the reference helper vendored by BIP445."""

    if len(xonly_pubkey) != 32:
        raise ValueError("x-only public key must be 32 bytes")
    if len(msg32) != 32:
        raise ValueError("message digest must be 32 bytes")
    if len(sig64) != 64:
        raise ValueError("BIP340 signature must be 64 bytes")

    _ensure_reference_paths()
    from secp256k1lab.bip340 import schnorr_verify

    return bool(schnorr_verify(msg32, xonly_pubkey, sig64))
