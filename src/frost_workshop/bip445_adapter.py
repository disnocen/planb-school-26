"""Adapter around the BIP445 Python reference implementation.

The exercises use this stable workshop API instead of importing the draft
reference implementation directly.
"""

from __future__ import annotations

import json
import subprocess
import sys
from hashlib import sha256
from pathlib import Path
from typing import Iterable

from frost_workshop.simple_bip340 import verify_bip340
from frost_workshop.types import (
    AggregateNonce,
    Fixture2of3,
    NonceMaterial,
    PartialSignature,
    SessionContext,
    SignerMaterial,
)


REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_FIXTURE_PATH = REPO_ROOT / "fixtures" / "fixture_2_of_3.json"
VENDOR_REPO = REPO_ROOT / "vendor" / "bip-frost-signing"
VENDOR_PYTHON = VENDOR_REPO / "python"
SECP256K1LAB_SRC = VENDOR_PYTHON / "secp256k1lab" / "src"

SECP256K1_ORDER = int(
    "FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141", 16
)


class BackendUnavailable(RuntimeError):
    """Raised when the BIP445 reference implementation is not available."""


def _ensure_backend_paths() -> None:
    if not VENDOR_PYTHON.exists():
        raise BackendUnavailable(
            "BIP445 reference implementation not found.\n"
            "Run: make fetch-bip445\n"
            "Then rerun: make fixtures && make test"
        )
    for path in (VENDOR_PYTHON, SECP256K1LAB_SRC):
        text = str(path)
        if text not in sys.path:
            sys.path.insert(0, text)


def _git_commit() -> str:
    if not (VENDOR_REPO / ".git").exists():
        return "unknown"
    try:
        return subprocess.check_output(
            ["git", "-C", str(VENDOR_REPO), "rev-parse", "HEAD"],
            text=True,
            stderr=subprocess.DEVNULL,
        ).strip()
    except (OSError, subprocess.CalledProcessError):
        return "unknown"


def describe_backend() -> str:
    if not VENDOR_PYTHON.exists():
        return (
            "BIP445 reference implementation not found.\n"
            f"expected path: {VENDOR_REPO}\n"
            "Run: make fetch-bip445\n"
            "educational fallback: not used"
        )
    rel = VENDOR_REPO.relative_to(REPO_ROOT)
    return (
        f"Real BIP445 reference implementation at {rel}\n"
        f"commit: {_git_commit()}\n"
        "educational fallback: not used"
    )


def _reference_modules():
    _ensure_backend_paths()
    from frost_ref import (
        PlainPk,
        SignersContext as RefSignersContext,
        SessionContext as RefSessionContext,
        nonce_agg as ref_nonce_agg,
        nonce_gen as ref_nonce_gen,
        partial_sig_agg as ref_partial_sig_agg,
        partial_sig_verify,
        sign as ref_sign,
    )
    from frost_ref.signing import (
        get_xonly_pk,
        partial_sig_verify_internal,
        thresh_pubkey_and_tweak,
    )
    from trusted_dealer import trusted_dealer_keygen

    return {
        "PlainPk": PlainPk,
        "RefSignersContext": RefSignersContext,
        "RefSessionContext": RefSessionContext,
        "nonce_agg": ref_nonce_agg,
        "nonce_gen": ref_nonce_gen,
        "partial_sig_agg": ref_partial_sig_agg,
        "partial_sig_verify": partial_sig_verify,
        "sign": ref_sign,
        "get_xonly_pk": get_xonly_pk,
        "partial_sig_verify_internal": partial_sig_verify_internal,
        "thresh_pubkey_and_tweak": thresh_pubkey_and_tweak,
        "trusted_dealer_keygen": trusted_dealer_keygen,
    }


def _fixture_secret() -> bytes:
    digest = sha256(b"frost-bip445-workshop deterministic threshold secret v1").digest()
    scalar = int.from_bytes(digest, "big") % (SECP256K1_ORDER - 1) + 1
    return scalar.to_bytes(32, "big")


def _fixture_message() -> bytes:
    return sha256(b"frost-bip445-workshop exercise message digest v1").digest()


def generate_2_of_3_fixture_file(
    path: Path = DEFAULT_FIXTURE_PATH, overwrite: bool = True
) -> Fixture2of3:
    refs = _reference_modules()
    PlainPk = refs["PlainPk"]
    trusted_dealer_keygen = refs["trusted_dealer_keygen"]
    thresh_pubkey_and_tweak = refs["thresh_pubkey_and_tweak"]
    get_xonly_pk = refs["get_xonly_pk"]

    threshold = 2
    num_signers = 3
    thresh_pk, secshares, pubshares = trusted_dealer_keygen(
        _fixture_secret(), num_signers, threshold
    )
    threshold_public_key_xonly = get_xonly_pk(thresh_pubkey_and_tweak(thresh_pk, [], []))
    message = _fixture_message()

    payload = {
        "metadata": {
            "purpose": "Educational 2-of-3 FROST/BIP445 workshop fixture",
            "warning": "Do not use in production",
            "threshold": threshold,
            "num_signers": num_signers,
            "created_by": "workshop fixture generator",
            "bip445_reference_commit": _git_commit(),
            "backend": describe_backend().splitlines()[0],
        },
        "message_hex": message.hex(),
        "threshold_public_key_xonly_hex": bytes(threshold_public_key_xonly).hex(),
        "threshold_public_key_plain_hex": bytes(thresh_pk).hex(),
        "signers": [
            {
                "id": idx + 1,
                "backend_id": idx,
                "secret_share_hex": bytes(secshares[idx]).hex(),
                "public_share_hex": bytes(PlainPk(pubshares[idx])).hex(),
            }
            for idx in range(num_signers)
        ],
    }

    if path.exists() and not overwrite:
        return load_2_of_3_fixture(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    return load_2_of_3_fixture(path)


def load_2_of_3_fixture(path: Path = DEFAULT_FIXTURE_PATH) -> Fixture2of3:
    if not path.exists():
        raise FileNotFoundError(f"fixture not found: {path}")
    payload = json.loads(path.read_text(encoding="utf-8"))

    threshold_public_key_xonly = bytes.fromhex(
        payload["threshold_public_key_xonly_hex"]
    )
    threshold_public_key_plain = bytes.fromhex(payload["threshold_public_key_plain_hex"])
    signers = [
        SignerMaterial(
            signer_id=int(item["id"]),
            backend_id=int(item.get("backend_id", int(item["id"]) - 1)),
            secret_share=bytes.fromhex(item["secret_share_hex"]),
            public_share=bytes.fromhex(item["public_share_hex"]),
            threshold_public_key_xonly=threshold_public_key_xonly,
        )
        for item in payload["signers"]
    ]
    return Fixture2of3(
        threshold=int(payload["metadata"]["threshold"]),
        num_signers=int(payload["metadata"]["num_signers"]),
        message=bytes.fromhex(payload["message_hex"]),
        threshold_public_key_xonly=threshold_public_key_xonly,
        threshold_public_key_plain=threshold_public_key_plain,
        signers=signers,
        metadata=payload.get("metadata", {}),
    )


def load_or_create_2_of_3_fixture() -> Fixture2of3:
    if DEFAULT_FIXTURE_PATH.exists():
        return load_2_of_3_fixture(DEFAULT_FIXTURE_PATH)
    return generate_2_of_3_fixture_file(DEFAULT_FIXTURE_PATH)


def select_signers(fixture: Fixture2of3, signer_ids: list[int]) -> list[SignerMaterial]:
    if len(set(signer_ids)) != len(signer_ids):
        raise ValueError("selected signer set contains duplicate signer IDs")
    if len(signer_ids) < fixture.threshold:
        raise ValueError("selected signer set is smaller than the threshold")
    by_id = {signer.signer_id: signer for signer in fixture.signers}
    try:
        return [by_id[signer_id] for signer_id in signer_ids]
    except KeyError as exc:
        raise ValueError(f"unknown signer id: {exc.args[0]}") from exc


def nonce_gen(
    signer: SignerMaterial, message: bytes, session_id: bytes | str | None = None
) -> NonceMaterial:
    refs = _reference_modules()
    PlainPk = refs["PlainPk"]
    ref_nonce_gen = refs["nonce_gen"]

    if isinstance(session_id, str):
        extra_in = session_id.encode("utf-8")
    else:
        extra_in = session_id
    secnonce, pubnonce = ref_nonce_gen(
        signer.secret_share,
        PlainPk(signer.public_share),
        signer.threshold_public_key_xonly,
        message,
        extra_in,
    )
    return NonceMaterial(
        signer_id=signer.signer_id,
        secret_nonce=secnonce,
        public_nonce=pubnonce,
        session_id=extra_in,
    )


def _pubnonce_bytes(public_nonce: bytes | NonceMaterial) -> bytes:
    if isinstance(public_nonce, NonceMaterial):
        return public_nonce.public_nonce
    return public_nonce


def nonce_agg(public_nonces: Iterable[bytes | NonceMaterial]) -> AggregateNonce:
    refs = _reference_modules()
    ref_nonce_agg = refs["nonce_agg"]
    return AggregateNonce(ref_nonce_agg([_pubnonce_bytes(n) for n in public_nonces]))


def build_session_context(
    fixture: Fixture2of3,
    selected_signers: list[SignerMaterial],
    message: bytes,
    aggregate_nonce: AggregateNonce,
) -> SessionContext:
    refs = _reference_modules()
    PlainPk = refs["PlainPk"]
    RefSignersContext = refs["RefSignersContext"]
    RefSessionContext = refs["RefSessionContext"]

    signers_ctx = RefSignersContext(
        fixture.num_signers,
        fixture.threshold,
        [signer.backend_id for signer in selected_signers],
        [PlainPk(signer.public_share) for signer in selected_signers],
        PlainPk(fixture.threshold_public_key_plain),
    )
    backend_context = RefSessionContext(aggregate_nonce.data, signers_ctx, [], [], message)
    return SessionContext(
        selected_signer_ids=[signer.signer_id for signer in selected_signers],
        message=message,
        aggregate_nonce=aggregate_nonce,
        backend_context=backend_context,
    )


def partial_sign(
    signer: SignerMaterial, nonce_material: NonceMaterial, session_context: SessionContext
) -> PartialSignature:
    if nonce_material.consumed:
        raise RuntimeError(f"nonce for signer {signer.signer_id} was already consumed")
    refs = _reference_modules()
    ref_sign = refs["sign"]
    try:
        data = ref_sign(
            nonce_material.secret_nonce,
            signer.secret_share,
            signer.backend_id,
            session_context.backend_context,
        )
    finally:
        nonce_material.consumed = True
    return PartialSignature(signer_id=signer.signer_id, data=data)


def _partial_bytes(partial_sig: bytes | PartialSignature) -> bytes:
    if isinstance(partial_sig, PartialSignature):
        return partial_sig.data
    return partial_sig


def partial_sig_verify(
    fixture: Fixture2of3,
    signer: SignerMaterial,
    public_nonce: bytes | NonceMaterial,
    partial_sig: bytes | PartialSignature,
    session_context: SessionContext,
) -> bool:
    del fixture
    refs = _reference_modules()
    partial_sig_verify_internal = refs["partial_sig_verify_internal"]
    return bool(
        partial_sig_verify_internal(
            _partial_bytes(partial_sig),
            signer.backend_id,
            _pubnonce_bytes(public_nonce),
            signer.public_share,
            session_context.backend_context,
        )
    )


def partial_sig_agg(
    fixture: Fixture2of3,
    selected_signers: list[SignerMaterial],
    partial_sigs: list[bytes | PartialSignature] | dict[int, bytes | PartialSignature],
    session_context: SessionContext,
) -> bytes:
    del fixture
    refs = _reference_modules()
    ref_partial_sig_agg = refs["partial_sig_agg"]
    if isinstance(partial_sigs, dict):
        psigs = [_partial_bytes(partial_sigs[signer.signer_id]) for signer in selected_signers]
    else:
        psigs = [_partial_bytes(psig) for psig in partial_sigs]
    return ref_partial_sig_agg(psigs, session_context.backend_context)


def bip340_verify(xonly_pubkey: bytes, msg32: bytes, sig64: bytes) -> bool:
    return verify_bip340(xonly_pubkey, msg32, sig64)


def corrupt_one_byte(data: bytes, index: int = -1) -> bytes:
    if not data:
        raise ValueError("cannot corrupt empty data")
    buf = bytearray(data)
    buf[index] ^= 0x01
    return bytes(buf)
