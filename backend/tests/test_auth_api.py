import pytest
from app.core.security import hash_password, verify_password, create_access_token, decode_access_token


def test_argon2_password_hashing():
    password = "SuperSecretPassword123!"
    hashed = hash_password(password)
    assert hashed != password
    assert hashed.startswith("$argon2")
    assert verify_password(password, hashed) is True
    assert verify_password("WrongPassword!", hashed) is False


def test_jwt_token_generation_and_decoding():
    user_id = 999
    token = create_access_token(user_id)
    assert isinstance(token, str)
    decoded_sub = decode_access_token(token)
    assert decoded_sub == str(user_id)


def test_jwt_invalid_token():
    assert decode_access_token("completely_invalid_garbage_token") is None
