from __future__ import annotations

import os
import re
import subprocess
import sys
from pathlib import Path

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


ROOT = Path(__file__).resolve().parents[1]


def run_script(*args: str) -> subprocess.CompletedProcess[str]:
    env = os.environ.copy()
    env["PYTHONPATH"] = f"{ROOT / 'src'}:{env.get('PYTHONPATH', '')}"
    return subprocess.run(
        [sys.executable, *args],
        cwd=ROOT,
        env=env,
        text=True,
        capture_output=True,
        check=False,
    )


def test_instructor_solution_exits_successfully() -> None:
    result = run_script("exercises/exercise_1_happy_path/00_instructor_solution.py")
    assert result.returncode == 0, result.stderr
    assert "BIP340 verification: OK" in result.stdout

    sig_match = re.search(
        r"Final BIP340 signature, 64 bytes:\n\s+([0-9a-f]{128})", result.stdout
    )
    assert sig_match is not None
    assert len(bytes.fromhex(sig_match.group(1))) == 64

    pk_match = re.search(r"Threshold x-only pubkey:\n\s+([0-9a-f]{64})", result.stdout)
    assert pk_match is not None
    assert len(bytes.fromhex(pk_match.group(1))) == 32


def sign_with_subset(signer_ids: list[int]) -> bytes:
    fixture = load_or_create_2_of_3_fixture()
    selected_signers = select_signers(fixture, signer_ids)
    message = fixture.message
    nonces = [
        nonce_gen(signer, message, session_id=f"test-subset-{signer_ids}")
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
    for signer, nonce, partial in zip(selected_signers, nonces, partial_sigs):
        assert partial_sig_verify(
            fixture, signer, nonce.public_nonce, partial, session_context
        )
    final_sig = partial_sig_agg(fixture, selected_signers, partial_sigs, session_context)
    assert bip340_verify(fixture.threshold_public_key_xonly, message, final_sig)
    return final_sig


def test_all_valid_2_of_3_subsets_verify() -> None:
    for signer_ids in ([1, 2], [1, 3], [2, 3]):
        sig = sign_with_subset(list(signer_ids))
        assert len(sig) == 64
