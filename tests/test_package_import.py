"""The package must import without any network, driver or mocks."""
import importlib


def test_package_imports():
    pkg = importlib.import_module("research_scrapers")
    assert hasattr(pkg, "WebScraper")
    assert hasattr(pkg, "PatentScraper")
