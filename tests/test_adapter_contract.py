from __future__ import annotations

import pytest

from frost_workshop.bip445_adapter import (
    bip340_verify,
    describe_backend,
    load_or_create_2_of_3_fixture,
    select_signers,
)


def test_backend_description_reports_real_reference() -> None:
    description = describe_backend()
    assert "Real BIP445 reference implementation" in description
    assert "educational fallback: not used" in description


def test_fixture_contract() -> None:
    fixture = load_or_create_2_of_3_fixture()
    assert fixture.threshold == 2
    assert fixture.num_signers == 3
    assert len(fixture.message) == 32
    assert len(fixture.threshold_public_key_xonly) == 32
    assert len(fixture.threshold_public_key_plain) == 33
    assert [signer.signer_id for signer in fixture.signers] == [1, 2, 3]
    assert [signer.backend_id for signer in fixture.signers] == [0, 1, 2]
    for signer in fixture.signers:
        assert len(signer.secret_share) == 32
        assert len(signer.public_share) == 33


def test_select_signers_rejects_invalid_sets() -> None:
    fixture = load_or_create_2_of_3_fixture()
    with pytest.raises(ValueError):
        select_signers(fixture, [1])
    with pytest.raises(ValueError):
        select_signers(fixture, [1, 1])
    with pytest.raises(ValueError):
        select_signers(fixture, [1, 4])


def test_bip340_verify_length_checks() -> None:
    fixture = load_or_create_2_of_3_fixture()
    with pytest.raises(ValueError):
        bip340_verify(fixture.threshold_public_key_xonly[:-1], fixture.message, b"\x00" * 64)
    with pytest.raises(ValueError):
        bip340_verify(fixture.threshold_public_key_xonly, fixture.message[:-1], b"\x00" * 64)
    with pytest.raises(ValueError):
        bip340_verify(fixture.threshold_public_key_xonly, fixture.message, b"\x00" * 63)
