from datetime import datetime

from src.scrapers import NyscefScraper, PacerScraper


def test_pacer_parser_extracts_core_fields():
    html = """
    <html>
      <head>
        <meta name='court' content='S.D.N.Y.' />
        <meta name='case-number' content='1:24-cv-00456' />
        <meta name='case-title' content='Doe v. Acme Corp' />
      </head>
      <body>
        <ul id='docket-entries'>
          <li>2024-01-03 Complaint filed</li>
          <li>2024-01-10 Summons issued</li>
        </ul>
      </body>
    </html>
    """

    result = PacerScraper().parse_html("https://example.test/pacer", html)

    assert result.court == "S.D.N.Y."
    assert result.case_number == "1:24-cv-00456"
    assert result.case_title == "Doe v. Acme Corp"
    assert len(result.docket_entries) == 2


def test_nyscef_parser_extracts_core_fields():
    html = """
    <html>
      <head>
        <meta name='court' content='N.Y. Supreme Court' />
        <meta name='index-number' content='650123/2024' />
        <meta name='caption' content='Roe v. Globex' />
      </head>
      <body>
        <table id='docket'>
          <tr><td>NYSCEF Doc No. 1 Summons + Complaint</td></tr>
          <tr><td>NYSCEF Doc No. 2 Affidavit of Service</td></tr>
        </table>
      </body>
    </html>
    """

    result = NyscefScraper().parse_html("https://example.test/nyscef", html)

    assert result.court == "N.Y. Supreme Court"
    assert result.case_number == "650123/2024"
    assert result.case_title == "Roe v. Globex"
    assert len(result.docket_entries) == 2


def test_secure_headers_are_injected():
    headers = PacerScraper()._headers()

    assert "X-Request-Id" in headers
    assert headers["Cache-Control"] == "no-store"


def test_expired_token_requires_refresh_strategy():
    scraper = PacerScraper()
    scraper.auth_token = "expired-token"
    scraper.token_expires_at_utc = datetime(2000, 1, 1)

    try:
      scraper._ensure_authenticated_context()
      raised = False
    except RuntimeError:
      raised = True

    assert raised


def test_refresh_auth_token_updates_scraper_context():
    class StubOAuth:
        def refresh(self):
            class Token:
                access_token = "new-token"
                expires_at_utc = datetime(2100, 1, 1)

            return Token()

    scraper = PacerScraper()
    scraper.oauth_client = StubOAuth()

    refreshed = scraper.refresh_auth_token()

    assert refreshed is True
    assert scraper.auth_token == "new-token"
    assert scraper.token_expires_at_utc == datetime(2100, 1, 1)


def test_bootstrap_session_sets_cookie_from_client():
    class StubSessionBootstrap:
        def bootstrap(self):
            class Cookie:
                cookie_header_value = "PACER_SESSION=abc123"

            return Cookie()

        def is_cookie_expired(self):
            return False

    scraper = PacerScraper()
    scraper.session_cookie = ""
    scraper.session_bootstrap_client = StubSessionBootstrap()

    scraper.bootstrap_session()

    assert scraper.session_cookie == "PACER_SESSION=abc123"
