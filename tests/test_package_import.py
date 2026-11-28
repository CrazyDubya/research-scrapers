"""The package must import without any network, driver or mocks."""
import importlib


def test_package_imports():
    pkg = importlib.import_module("research_scrapers")
    assert hasattr(pkg, "WebScraper")
    assert hasattr(pkg, "PatentScraper")


def test_web_scraper_get_page_call_path(monkeypatch):
    """Real decorators, only the network call is replaced."""
    import time
    from unittest.mock import MagicMock

    import requests
    from research_scrapers import WebScraper

    monkeypatch.setattr(time, "sleep", lambda s: None)
    scraper = WebScraper()
    ok = MagicMock(spec=requests.Response)
    scraper.session = MagicMock()
    scraper.session.get.return_value = ok

    assert scraper.get_page("https://example.invalid/") is ok
    scraper.session.get.assert_called_once()


def test_web_scraper_get_page_retries_then_succeeds(monkeypatch):
    import time
    from unittest.mock import MagicMock

    import requests
    from research_scrapers import WebScraper

    monkeypatch.setattr(time, "sleep", lambda s: None)
    scraper = WebScraper()
    ok = MagicMock(spec=requests.Response)
    scraper.session = MagicMock()
    scraper.session.get.side_effect = [requests.ConnectionError("x"), requests.Timeout("y"), ok]

    assert scraper.get_page("https://example.invalid/") is ok
    assert scraper.session.get.call_count == 3


def test_web_scraper_get_page_gives_up_after_retries(monkeypatch):
    import time
    from unittest.mock import MagicMock

    import pytest
    import requests
    from research_scrapers import WebScraper

    monkeypatch.setattr(time, "sleep", lambda s: None)
    scraper = WebScraper()
    scraper.session = MagicMock()
    scraper.session.get.side_effect = requests.ConnectionError("down")

    with pytest.raises(requests.ConnectionError):
        scraper.get_page("https://example.invalid/")
    assert scraper.session.get.call_count == 4  # 1 try + 3 retries (default)
