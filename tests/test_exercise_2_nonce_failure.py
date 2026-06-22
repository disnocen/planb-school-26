from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

import pytest

from frost_workshop.educational_nonce_attack import (
    NonceReuseError,
    SafeNonceStateMachine,
    build_nonce_reuse_transcript,
    recover_secret_from_reused_nonce,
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


def test_educational_nonce_reuse_recovers_original_secret() -> None:
    transcript = build_nonce_reuse_transcript()
    recovered = recover_secret_from_reused_nonce(
        transcript.s1, transcript.s2, transcript.e1, transcript.e2, transcript.q
    )
    assert recovered == transcript.x


def test_safe_state_machine_refuses_nonce_reuse() -> None:
    machine = SafeNonceStateMachine()
    nonce = machine.generate("session A")
    machine.use(nonce)
    with pytest.raises(NonceReuseError):
        machine.use(nonce)


def test_instructor_script_prints_nonce_reuse_success() -> None:
    result = run_script("exercises/exercise_2_nonce_failure/00_instructor_solution.py")
    assert result.returncode == 0, result.stderr
    assert "Attempted reuse of session A nonce: REJECTED" in result.stdout
    assert "Nonce reuse demonstration: recovered_x == original_x" in result.stdout
