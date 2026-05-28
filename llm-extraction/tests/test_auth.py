from datetime import datetime, timedelta

from src.auth import OAuthClientCredentials


def test_oauth_is_configured_flag():
    client = OAuthClientCredentials(
        token_url="https://example.test/oauth/token",
        client_id="client-id",
        client_secret="client-secret",
    )

    assert client.is_configured() is True


def test_oauth_is_expired_when_missing_token():
    client = OAuthClientCredentials(
        token_url="https://example.test/oauth/token",
        client_id="client-id",
        client_secret="client-secret",
    )

    assert client.is_expired() is True


def test_oauth_is_expired_false_for_future_token():
    client = OAuthClientCredentials(
        token_url="https://example.test/oauth/token",
        client_id="client-id",
        client_secret="client-secret",
    )

    class Token:
        access_token = "token"
        expires_at_utc = datetime.utcnow() + timedelta(minutes=10)

    client._token = Token()

    assert client.is_expired() is False
