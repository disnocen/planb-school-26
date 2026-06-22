"""Small dataclasses that make the workshop code readable."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class SignerMaterial:
    """Long-term material for one signer in the educational fixture."""

    signer_id: int
    backend_id: int
    secret_share: bytes
    public_share: bytes
    threshold_public_key_xonly: bytes


@dataclass(frozen=True)
class Fixture2of3:
    """A deterministic 2-of-3 FROST signing fixture."""

    threshold: int
    num_signers: int
    message: bytes
    threshold_public_key_xonly: bytes
    threshold_public_key_plain: bytes
    signers: list[SignerMaterial]
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class NonceMaterial:
    """Per-session nonce material.

    The public nonce crosses the coordinator boundary. The secret nonce is a
    per-session secret and must be consumed exactly once.
    """

    signer_id: int
    secret_nonce: bytearray
    public_nonce: bytes
    session_id: bytes | None = None
    consumed: bool = False


@dataclass(frozen=True)
class AggregateNonce:
    """Coordinator-produced aggregate nonce."""

    data: bytes


@dataclass
class SessionContext:
    """Public signing-session context shared by signers and coordinator."""

    selected_signer_ids: list[int]
    message: bytes
    aggregate_nonce: AggregateNonce
    backend_context: Any


@dataclass(frozen=True)
class PartialSignature:
    """One signer's partial signature contribution."""

    signer_id: int
    data: bytes
