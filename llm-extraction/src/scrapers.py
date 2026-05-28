from __future__ import annotations

import json
import os
from dataclasses import dataclass
from datetime import datetime
from typing import Dict, List, Optional
from uuid import uuid4
import time

import requests
from bs4 import BeautifulSoup

from .auth import AuthError, EnvSecretLoader, OAuthClientCredentials, SessionBootstrapClient
from .config import (
    LLM_MAX_RETRIES,
    LLM_TIMEOUT_SECONDS,
    NYSCEF_LOGIN_ENDPOINT,
    NYSCEF_PASSWORD,
    NYSCEF_SESSION_COOKIE,
    NYSCEF_SESSION_COOKIE_NAME,
    NYSCEF_USERNAME,
    NYSCEF_OAUTH_CLIENT_ID,
    NYSCEF_OAUTH_CLIENT_SECRET,
    NYSCEF_OAUTH_SCOPE,
    NYSCEF_OAUTH_TOKEN_ENDPOINT,
    NYSCEF_AUTH_TOKEN,
    PACER_AUTH_TOKEN,
    PACER_LOGIN_ENDPOINT,
    PACER_OAUTH_CLIENT_ID,
    PACER_OAUTH_CLIENT_SECRET,
    PACER_OAUTH_SCOPE,
    PACER_OAUTH_TOKEN_ENDPOINT,
    PACER_PASSWORD,
    PACER_SESSION_COOKIE,
    PACER_SESSION_COOKIE_NAME,
    PACER_USERNAME,
    SCRAPED_DATA_DIR,
)


@dataclass
class ScrapeResult:
    source: str
    url: str
    fetched_at_utc: str
    court: str
    case_number: str
    case_title: str
    docket_entries: List[str]


class _BaseScraper:
    source_name: str = "unknown"

    def __init__(
        self,
        auth_token: str = "",
        session_cookie: str = "",
        oauth_client: Optional[OAuthClientCredentials] = None,
        session_bootstrap_client: Optional[SessionBootstrapClient] = None,
    ) -> None:
        self.auth_token = auth_token
        self.session_cookie = session_cookie
        self.token_expires_at_utc: Optional[datetime] = None
        self.oauth_client = oauth_client
        self.session_bootstrap_client = session_bootstrap_client

    def bootstrap_session(self) -> None:
        if self.session_cookie:
            return
        if self.session_bootstrap_client is None:
            return

        cookie = self.session_bootstrap_client.bootstrap()
        self.session_cookie = cookie.cookie_header_value

    def refresh_auth_token(self) -> bool:
        if self.oauth_client is None:
            return False

        token = self.oauth_client.refresh()
        self.auth_token = token.access_token
        self.token_expires_at_utc = token.expires_at_utc
        return True

    def _token_is_expired(self) -> bool:
        if self.token_expires_at_utc is None:
            return False
        return datetime.utcnow() >= self.token_expires_at_utc

    def _ensure_authenticated_context(self) -> None:
        if self.session_bootstrap_client is not None and self.session_bootstrap_client.is_cookie_expired():
            self.session_cookie = ""

        self.bootstrap_session()

        if self.auth_token and self.token_expires_at_utc is None and self.oauth_client is not None:
            # Seed expiry tracking when token came from env and oauth config exists.
            self.token_expires_at_utc = datetime.utcnow()

        if self.auth_token and self._token_is_expired():
            refreshed = self.refresh_auth_token()
            if not refreshed:
                raise RuntimeError(
                    f"{self.source_name} token expired and no refresh strategy is configured"
                )

    def _inject_secure_headers(self, headers: Dict[str, str]) -> Dict[str, str]:
        secure_headers = dict(headers)
        secure_headers["X-Request-Id"] = str(uuid4())
        secure_headers["Cache-Control"] = "no-store"
        return secure_headers

    def _headers(self) -> Dict[str, str]:
        headers = {
            "User-Agent": "llm-extraction-scraper/1.0",
            "Accept": "text/html,application/json,application/xml;q=0.9,*/*;q=0.8",
        }

        if self.auth_token:
            headers["Authorization"] = f"Bearer {self.auth_token}"

        if self.session_cookie:
            headers["Cookie"] = self.session_cookie

        return self._inject_secure_headers(headers)

    def fetch_raw(self, url: str) -> str:
        last_error: Optional[Exception] = None

        for attempt in range(LLM_MAX_RETRIES + 1):
            try:
                self._ensure_authenticated_context()
                response = requests.get(url, headers=self._headers(), timeout=LLM_TIMEOUT_SECONDS)

                if response.status_code in (401, 403):
                    self.session_cookie = ""
                    if self.refresh_auth_token() and attempt < LLM_MAX_RETRIES:
                        continue

                if response.status_code in (429, 500, 502, 503, 504):
                    if attempt < LLM_MAX_RETRIES:
                        time.sleep(2**attempt)
                        continue

                response.raise_for_status()
                return response.text
            except (requests.RequestException, RuntimeError, AuthError) as exc:
                last_error = exc
                if attempt < LLM_MAX_RETRIES:
                    time.sleep(2**attempt)
                    continue
                break

        raise RuntimeError(f"{self.source_name} scrape request failed") from last_error

    def _extract_with_selectors(
        self,
        soup: BeautifulSoup,
        selectors: List[str],
        default: str,
    ) -> str:
        for selector in selectors:
            node = soup.select_one(selector)
            if node and node.get_text(strip=True):
                return node.get_text(" ", strip=True)
        return default

    def save_raw_payload(self, output_name: str, payload_text: str) -> str:
        os.makedirs(SCRAPED_DATA_DIR, exist_ok=True)
        output_path = os.path.join(SCRAPED_DATA_DIR, f"{output_name}_{self.source_name}.html")
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(payload_text)
        return output_path

    def save_result_json(self, output_name: str, result: ScrapeResult) -> str:
        os.makedirs(SCRAPED_DATA_DIR, exist_ok=True)
        output_path = os.path.join(SCRAPED_DATA_DIR, f"{output_name}_{self.source_name}.json")
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(result.__dict__, f, indent=2)
        return output_path


class PacerScraper(_BaseScraper):
    source_name = "pacer"

    def __init__(self) -> None:
        secrets = EnvSecretLoader()
        oauth_client = OAuthClientCredentials(
            token_url=PACER_OAUTH_TOKEN_ENDPOINT,
            client_id=secrets.get("PACER_OAUTH_CLIENT_ID", PACER_OAUTH_CLIENT_ID),
            client_secret=secrets.get("PACER_OAUTH_CLIENT_SECRET", PACER_OAUTH_CLIENT_SECRET),
            scope=PACER_OAUTH_SCOPE,
            timeout_seconds=LLM_TIMEOUT_SECONDS,
            max_retries=LLM_MAX_RETRIES,
        )
        if not oauth_client.is_configured():
            oauth_client = None

        session_client = SessionBootstrapClient(
            login_url=PACER_LOGIN_ENDPOINT,
            username=secrets.get("PACER_USERNAME", PACER_USERNAME),
            password=secrets.get("PACER_PASSWORD", PACER_PASSWORD),
            cookie_name=PACER_SESSION_COOKIE_NAME,
            timeout_seconds=LLM_TIMEOUT_SECONDS,
            max_retries=LLM_MAX_RETRIES,
        )
        if not session_client.is_configured():
            session_client = None

        super().__init__(
            auth_token=PACER_AUTH_TOKEN,
            session_cookie=PACER_SESSION_COOKIE,
            oauth_client=oauth_client,
            session_bootstrap_client=session_client,
        )

    def parse_html(self, url: str, html: str) -> ScrapeResult:
        soup = BeautifulSoup(html, "html.parser")

        court = self._extract_with_selectors(
            soup,
            [
                "meta[name='court']",
                ".court-name",
                "#court",
            ],
            default="Unknown Court",
        )
        if court == "Unknown Court":
            meta = soup.select_one("meta[name='court']")
            if meta and meta.get("content"):
                court = str(meta.get("content")).strip()

        case_number = self._extract_with_selectors(
            soup,
            ["meta[name='case-number']", ".case-number", "#case-number"],
            default="Unknown Case Number",
        )
        if case_number == "Unknown Case Number":
            meta = soup.select_one("meta[name='case-number']")
            if meta and meta.get("content"):
                case_number = str(meta.get("content")).strip()

        case_title = self._extract_with_selectors(
            soup,
            ["meta[name='case-title']", ".case-title", "h1", "title"],
            default="Unknown Case Title",
        )
        if case_title == "Unknown Case Title":
            meta = soup.select_one("meta[name='case-title']")
            if meta and meta.get("content"):
                case_title = str(meta.get("content")).strip()

        docket_entries = [
            li.get_text(" ", strip=True)
            for li in soup.select(".docket-entry, .docket-table tr, #docket-entries li")
            if li.get_text(strip=True)
        ]

        return ScrapeResult(
            source=self.source_name,
            url=url,
            fetched_at_utc=datetime.utcnow().isoformat() + "Z",
            court=court,
            case_number=case_number,
            case_title=case_title,
            docket_entries=docket_entries,
        )

    def scrape(self, url: str, output_name: Optional[str] = None) -> Dict[str, str]:
        html = self.fetch_raw(url)
        result = self.parse_html(url=url, html=html)

        output_name = output_name or datetime.utcnow().strftime("pacer_%Y%m%dT%H%M%SZ")
        raw_path = self.save_raw_payload(output_name=output_name, payload_text=html)
        json_path = self.save_result_json(output_name=output_name, result=result)

        return {
            "raw_path": raw_path,
            "result_path": json_path,
            "case_number": result.case_number,
        }


class NyscefScraper(_BaseScraper):
    source_name = "nyscef"

    def __init__(self) -> None:
        secrets = EnvSecretLoader()
        oauth_client = OAuthClientCredentials(
            token_url=NYSCEF_OAUTH_TOKEN_ENDPOINT,
            client_id=secrets.get("NYSCEF_OAUTH_CLIENT_ID", NYSCEF_OAUTH_CLIENT_ID),
            client_secret=secrets.get("NYSCEF_OAUTH_CLIENT_SECRET", NYSCEF_OAUTH_CLIENT_SECRET),
            scope=NYSCEF_OAUTH_SCOPE,
            timeout_seconds=LLM_TIMEOUT_SECONDS,
            max_retries=LLM_MAX_RETRIES,
        )
        if not oauth_client.is_configured():
            oauth_client = None

        session_client = SessionBootstrapClient(
            login_url=NYSCEF_LOGIN_ENDPOINT,
            username=secrets.get("NYSCEF_USERNAME", NYSCEF_USERNAME),
            password=secrets.get("NYSCEF_PASSWORD", NYSCEF_PASSWORD),
            cookie_name=NYSCEF_SESSION_COOKIE_NAME,
            timeout_seconds=LLM_TIMEOUT_SECONDS,
            max_retries=LLM_MAX_RETRIES,
        )
        if not session_client.is_configured():
            session_client = None

        super().__init__(
            auth_token=NYSCEF_AUTH_TOKEN,
            session_cookie=NYSCEF_SESSION_COOKIE,
            oauth_client=oauth_client,
            session_bootstrap_client=session_client,
        )

    def parse_html(self, url: str, html: str) -> ScrapeResult:
        soup = BeautifulSoup(html, "html.parser")

        court = self._extract_with_selectors(
            soup,
            ["meta[name='court']", ".court", ".court-name", "#court"],
            default="Unknown Court",
        )
        if court == "Unknown Court":
            meta = soup.select_one("meta[name='court']")
            if meta and meta.get("content"):
                court = str(meta.get("content")).strip()

        case_number = self._extract_with_selectors(
            soup,
            ["meta[name='index-number']", ".index-number", ".case-number", "#case-number"],
            default="Unknown Case Number",
        )
        if case_number == "Unknown Case Number":
            meta = soup.select_one("meta[name='index-number']")
            if meta and meta.get("content"):
                case_number = str(meta.get("content")).strip()

        case_title = self._extract_with_selectors(
            soup,
            ["meta[name='caption']", ".caption", "h1", "title"],
            default="Unknown Case Title",
        )
        if case_title == "Unknown Case Title":
            meta = soup.select_one("meta[name='caption']")
            if meta and meta.get("content"):
                case_title = str(meta.get("content")).strip()

        docket_entries = [
            row.get_text(" ", strip=True)
            for row in soup.select(".docket-row, .filing-row, #docket tr")
            if row.get_text(strip=True)
        ]

        return ScrapeResult(
            source=self.source_name,
            url=url,
            fetched_at_utc=datetime.utcnow().isoformat() + "Z",
            court=court,
            case_number=case_number,
            case_title=case_title,
            docket_entries=docket_entries,
        )

    def scrape(self, url: str, output_name: Optional[str] = None) -> Dict[str, str]:
        html = self.fetch_raw(url)
        result = self.parse_html(url=url, html=html)

        output_name = output_name or datetime.utcnow().strftime("nyscef_%Y%m%dT%H%M%SZ")
        raw_path = self.save_raw_payload(output_name=output_name, payload_text=html)
        json_path = self.save_result_json(output_name=output_name, result=result)

        return {
            "raw_path": raw_path,
            "result_path": json_path,
            "case_number": result.case_number,
        }
