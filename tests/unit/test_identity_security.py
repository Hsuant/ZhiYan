from zhiyan.shared.security import (
    hash_password,
    hash_session_token,
    new_session_token,
    verify_password,
)


def test_password_hash_is_salted_and_verifiable() -> None:
    first = hash_password("correct-horse-battery")
    second = hash_password("correct-horse-battery")

    assert first != second
    assert verify_password("correct-horse-battery", first)
    assert not verify_password("incorrect-password", first)


def test_session_tokens_are_random_and_hashed() -> None:
    first = new_session_token()
    second = new_session_token()

    assert first != second
    assert hash_session_token(first) != first
    assert hash_session_token(first) == hash_session_token(first)
