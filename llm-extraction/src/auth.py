from __future__ import annotations

import os
import time
from dataclasses import dataclass
from datetime import datetime, timedelta
from email.utils import parsedate_to_datetime
from typing import Dict, Optional

import requests


class AuthError(RuntimeError):
    pass


class EnvSecretLoader:
    def get(self, key: str, default: str = "") -> str:
        return os.getenv(key, default)


@dataclass
class OAuthToken:
    access_token: str
    expires_at_utc: datetime


class OAuthClientCredentials:
    def __init__(
        self,
        token_url: str,
        client_id: str,
        client_secret: str,
        scope: str = "",
        timeout_seconds: int = 30,
        max_retries: int = 2,
    ) -> None:
        self.token_url = token_url
        self.client_id = client_id
        self.client_secret = client_secret
        self.scope = scope
        self.timeout_seconds = timeout_seconds
        self.max_retries = max_retries
        self._token: Optional[OAuthToken] = None

    def is_configured(self) -> bool:
        return bool(self.token_url and self.client_id and self.client_secret)

    def token(self) -> Optional[OAuthToken]:
        return self._token

    def is_expired(self) -> bool:
        if self._token is None:
            return True
        return datetime.utcnow() >= self._token.expires_at_utc

    def refresh(self) -> OAuthToken:
        if not self.is_configured():
            raise AuthError("OAuth client-credentials settings are incomplete")

        payload = {
            "grant_type": "client_credentials",
            "client_id": self.client_id,
            "client_secret": self.client_secret,
        }
        if self.scope:
            payload["scope"] = self.scope

        last_error: Optional[Exception] = None
        for attempt in range(self.max_retries + 1):
            try:
                response = requests.post(
                    self.token_url,
                    data=payload,
                    timeout=self.timeout_seconds,
                )

                if response.status_code in (429, 500, 502, 503, 504):
                    if attempt < self.max_retries:
                        time.sleep(2**attempt)
                        continue

                response.raise_for_status()
                body = response.json()
                access_token = str(body.get("access_token", "")).strip()
                expires_in = int(body.get("expires_in", 3600))
                if not access_token:
                    raise AuthError("OAuth token response missing access_token")

                expires_at = datetime.utcnow() + timedelta(seconds=max(60, expires_in - 30))
                self._token = OAuthToken(access_token=access_token, expires_at_utc=expires_at)
                return self._token
            except (requests.RequestException, ValueError) as exc:
                last_error = exc
                if attempt < self.max_retries:
                    time.sleep(2**attempt)
                    continue
                break

        raise AuthError("OAuth token refresh failed") from last_error


@dataclass
class SessionCookie:
    cookie_header_value: str
    expires_at_utc: Optional[datetime]


class SessionBootstrapClient:
    def __init__(
        self,
        login_url: str,
        username: str,
        password: str,
        cookie_name: str,
        timeout_seconds: int = 30,
        max_retries: int = 2,
    ) -> None:
        self.login_url = login_url
        self.username = username
        self.password = password
        self.cookie_name = cookie_name
        self.timeout_seconds = timeout_seconds
        self.max_retries = max_retries
        self._session_cookie: Optional[SessionCookie] = None

    def is_configured(self) -> bool:
        return bool(self.login_url and self.username and self.password and self.cookie_name)

    def is_cookie_expired(self) -> bool:
        if self._session_cookie is None:
            return True
        if self._session_cookie.expires_at_utc is None:
            return False
        return datetime.utcnow() >= self._session_cookie.expires_at_utc

    def cookie_header(self) -> str:
        if self._session_cookie is None:
            return ""
        return self._session_cookie.cookie_header_value

    def bootstrap(self) -> SessionCookie:
        if not self.is_configured():
            raise AuthError("Session bootstrap settings are incomplete")

        payload = {"username": self.username, "password": self.password}
        last_error: Optional[Exception] = None

        for attempt in range(self.max_retries + 1):
            try:
                response = requests.post(
                    self.login_url,
                    json=payload,
                    timeout=self.timeout_seconds,
                )

                if response.status_code in (429, 500, 502, 503, 504):
                    if attempt < self.max_retries:
                        time.sleep(2**attempt)
                        continue

                response.raise_for_status()
                set_cookie = response.headers.get("Set-Cookie", "")
                cookie = self._extract_cookie(set_cookie)
                if cookie is None:
                    raise AuthError("Session bootstrap response missing target cookie")

                self._session_cookie = cookie
                return cookie
            except (requests.RequestException, AuthError) as exc:
                last_error = exc
                if attempt < self.max_retries:
                    time.sleep(2**attempt)
                    continue
                break

        raise AuthError("Session bootstrap failed") from last_error

    def _extract_cookie(self, set_cookie_header: str) -> Optional[SessionCookie]:
        if not set_cookie_header:
            return None

        parts = [p.strip() for p in set_cookie_header.split(";") if p.strip()]
        if not parts:
            return None

        target = None
        for part in parts:
            if part.startswith(f"{self.cookie_name}="):
                target = part
                break

        if target is None:
            return None

        expires_at: Optional[datetime] = None
        for part in parts:
            if part.lower().startswith("expires="):
                try:
                    expires_at = parsedate_to_datetime(part.split("=", 1)[1])
                    if expires_at.tzinfo is not None:
                        expires_at = expires_at.astimezone(tz=None).replace(tzinfo=None)
                except (TypeError, ValueError):
                    expires_at = None

        return SessionCookie(cookie_header_value=target, expires_at_utc=expires_at)