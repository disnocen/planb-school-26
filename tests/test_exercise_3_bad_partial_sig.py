from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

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


def test_corrupted_partial_signature_fails_verification() -> None:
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

    for signer, nonce, partial in zip(selected_signers, nonces, partial_sigs):
        assert partial_sig_verify(
            fixture, signer, nonce.public_nonce, partial, session_context
        )

    signer3 = selected_signers[1]
    nonce3 = nonces[1]
    bad_partial = PartialSignature(3, corrupt_one_byte(partial_sigs[1].data))
    assert not partial_sig_verify(
        fixture, signer3, nonce3.public_nonce, bad_partial, session_context
    )


def test_instructor_solution_identifies_signer_3_and_refuses_aggregation() -> None:
    result = run_script("exercises/exercise_3_bad_partial_sig/00_instructor_solution.py")
    assert result.returncode == 0, result.stderr
    assert "signer 3: INVALID" in result.stdout
    assert "bad signer identified: 3" in result.stdout
    assert "Aggregation refused because at least one partial signature is invalid." in result.stdout
