"""Fixture generation command for the workshop."""

from __future__ import annotations

from frost_workshop.bip445_adapter import (
    DEFAULT_FIXTURE_PATH,
    describe_backend,
    generate_2_of_3_fixture_file,
)


def main() -> None:
    fixture = generate_2_of_3_fixture_file(DEFAULT_FIXTURE_PATH, overwrite=True)
    print(describe_backend())
    print(f"Wrote fixture: {DEFAULT_FIXTURE_PATH}")
    print(f"Threshold policy: {fixture.threshold}-of-{fixture.num_signers}")
    print(f"Threshold x-only public key: {fixture.threshold_public_key_xonly.hex()}")


if __name__ == "__main__":
    main()
