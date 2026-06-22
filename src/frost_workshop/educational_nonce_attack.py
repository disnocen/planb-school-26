"""Educational nonce-reuse algebra for Exercise 2.

This is not a complete BIP445 attack implementation. It demonstrates the
Schnorr-style nonce reuse algebra that motivates the BIP445 nonce-handling
warnings.
"""

from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256


SECP256K1_ORDER = int(
    "FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141", 16
)


class NonceReuseError(RuntimeError):
    """Raised when an educational nonce handle is consumed twice."""


@dataclass
class SafeNonceHandle:
    session_id: str
    scalar: int
    consumed: bool = False


class SafeNonceStateMachine:
    """Tiny consume-once state machine used to teach nonce handling."""

    def __init__(self, q: int = SECP256K1_ORDER) -> None:
        self.q = q
        self._counter = 0

    def generate(self, session_id: str) -> SafeNonceHandle:
        self._counter += 1
        scalar = scalar_from_label(f"{session_id}:{self._counter}", self.q)
        return SafeNonceHandle(session_id=session_id, scalar=scalar)

    def use(self, nonce: SafeNonceHandle) -> int:
        if nonce.consumed:
            raise NonceReuseError(f"nonce for {nonce.session_id} was already consumed")
        nonce.consumed = True
        return nonce.scalar


@dataclass(frozen=True)
class NonceReuseTranscript:
    q: int
    x: int
    k: int
    e1: int
    e2: int
    s1: int
    s2: int
    recovered_x: int


def scalar_from_label(label: str, q: int = SECP256K1_ORDER) -> int:
    value = int.from_bytes(sha256(label.encode("utf-8")).digest(), "big")
    return value % (q - 1) + 1


def recover_secret_from_reused_nonce(
    s1: int, s2: int, e1: int, e2: int, q: int = SECP256K1_ORDER
) -> int:
    numerator = (s1 - s2) % q
    denominator = (e1 - e2) % q
    denominator_inv = pow(denominator, -1, q)
    return (numerator * denominator_inv) % q


def build_nonce_reuse_transcript(q: int = SECP256K1_ORDER) -> NonceReuseTranscript:
    x = scalar_from_label("workshop signer secret share", q)
    k = scalar_from_label("workshop reused nonce scalar", q)
    e1 = scalar_from_label("challenge for session one", q)
    e2 = scalar_from_label("challenge for session two", q)
    if e1 == e2:
        raise RuntimeError("demo challenges unexpectedly collided")

    s1 = (k + e1 * x) % q
    s2 = (k + e2 * x) % q
    recovered_x = recover_secret_from_reused_nonce(s1, s2, e1, e2, q)
    return NonceReuseTranscript(q, x, k, e1, e2, s1, s2, recovered_x)
