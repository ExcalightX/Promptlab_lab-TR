from datetime import UTC, timedelta

import jwt
import pytest

from app.core.security import (
    ACCESS_CLAIM_TYPE,
    BCRYPT_ROUNDS,
    JWT_ALGORITHM,
    TokenError,
    create_access_token,
    decode_access_token,
    dummy_verify_password,
    hash_password,
    hash_token,
    utc_now,
    verify_password,
)
from tests.conftest import TEST_SECRET

# Yalnızca test için üretilmiş sahte değerler; gerçek parola değildir.
FAKE_PASSWORD = "SahteSifre10"
OTHER_PASSWORD = "BaskaSifre10"


def test_bcrypt_cost_is_at_least_twelve() -> None:
    assert BCRYPT_ROUNDS >= 12
    hashed = hash_password(FAKE_PASSWORD)
    assert hashed.startswith("$2")
    rounds = int(hashed.split("$")[2])
    assert rounds >= 12
    assert FAKE_PASSWORD not in hashed


def test_hash_and_verify_password() -> None:
    hashed = hash_password(FAKE_PASSWORD)
    assert verify_password(FAKE_PASSWORD, hashed) is True


def test_wrong_password_rejected() -> None:
    hashed = hash_password(FAKE_PASSWORD)
    assert verify_password(OTHER_PASSWORD, hashed) is False


def test_dummy_verify_does_not_raise() -> None:
    dummy_verify_password(FAKE_PASSWORD)


def test_access_token_roundtrip() -> None:
    now = utc_now()
    token = create_access_token(subject="42", secret=TEST_SECRET, now=now)
    payload = decode_access_token(token, TEST_SECRET, now=now)
    assert payload["sub"] == "42"
    assert payload["type"] == ACCESS_CLAIM_TYPE
    assert "iat" in payload
    assert "exp" in payload


def test_expired_access_token_rejected() -> None:
    now = utc_now()
    token = create_access_token(subject="42", secret=TEST_SECRET, now=now)
    later = now + timedelta(minutes=31)
    with pytest.raises(TokenError):
        decode_access_token(token, TEST_SECRET, now=later)


def test_tampered_access_token_rejected() -> None:
    now = utc_now()
    token = create_access_token(subject="42", secret=TEST_SECRET, now=now)
    tampered = token[:-2] + ("A" if token[-2] != "A" else "B") + token[-1]
    with pytest.raises(TokenError):
        decode_access_token(tampered, TEST_SECRET, now=now)


def test_refresh_type_claim_rejected_as_access() -> None:
    now = utc_now()
    payload = {
        "sub": "42",
        "type": "refresh",
        "iat": int(now.replace(tzinfo=UTC).timestamp()),
        "exp": int((now + timedelta(days=7)).replace(tzinfo=UTC).timestamp()),
    }
    token = jwt.encode(payload, TEST_SECRET, algorithm=JWT_ALGORITHM)
    with pytest.raises(TokenError):
        decode_access_token(token, TEST_SECRET, now=now)


def test_token_hash_is_sha256_hex_and_not_raw() -> None:
    raw = "ornek-yenileme-belirteci"
    digest = hash_token(raw)
    assert digest != raw
    assert len(digest) == 64
    assert hash_token(raw) == digest
