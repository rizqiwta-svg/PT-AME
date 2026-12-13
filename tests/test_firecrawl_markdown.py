"""Offline tests: the Firecrawl client is faked, no network or key needed."""

from types import SimpleNamespace

import pytest

from tools import firecrawl_markdown as fm


class FakeClient:
    def __init__(self, markdown):
        self.markdown = markdown
        self.calls = []

    def scrape(self, url, **kwargs):
        self.calls.append((url, kwargs))
        return SimpleNamespace(markdown=self.markdown)


def test_returns_markdown_and_requests_markdown_only():
    client = FakeClient("# Title\n\nBody\n")
    assert fm.url_to_markdown(" https://example.com ", client=client) == "# Title\n\nBody"
    url, kwargs = client.calls[0]
    assert url == "https://example.com"
    assert kwargs["formats"] == ["markdown"]
    assert kwargs["only_main_content"] is True


def test_empty_markdown_raises():
    with pytest.raises(fm.EmptyContentError):
        fm.url_to_markdown("https://example.com", client=FakeClient(None))


def test_blank_url_raises():
    with pytest.raises(ValueError):
        fm.url_to_markdown("  ", client=FakeClient("x"))


def test_missing_key_raises(monkeypatch):
    monkeypatch.delenv(fm.ENV_VAR, raising=False)
    with pytest.raises(fm.MissingApiKeyError):
        fm.url_to_markdown("https://example.com")


def test_key_is_read_from_env(monkeypatch):
    monkeypatch.setenv(fm.ENV_VAR, "fc-test")
    assert fm._client().api_key == "fc-test"
