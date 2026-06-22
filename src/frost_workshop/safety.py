"""Reusable safety warnings for the workshop scripts."""

from __future__ import annotations

import os

EDUCATIONAL_ONLY_WARNING = (
    "Educational workshop code only. Do not use this code or these fixtures in "
    "production wallets."
)

REFERENCE_IMPLEMENTATION_WARNING = (
    "The BIP445 Python reference implementation is for demonstration and "
    "specification work, not production use."
)

SECRET_PRINTING_WARNING = (
    "Secret printing is enabled. Secret shares and secnonces are toxic waste; "
    "never log them in real systems."
)


def print_educational_warning() -> None:
    print(f"Warning: {EDUCATIONAL_ONLY_WARNING}")
    print(f"Warning: {REFERENCE_IMPLEMENTATION_WARNING}")


def assert_not_production() -> None:
    """Fail if someone explicitly marks this process as production."""

    if os.environ.get("FROST_WORKSHOP_PRODUCTION") == "1":
        raise RuntimeError(EDUCATIONAL_ONLY_WARNING)
