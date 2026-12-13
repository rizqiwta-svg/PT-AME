"""Fetch a URL and return its main content as clean markdown, via Firecrawl.

Written against the Firecrawl Python SDK (package ``firecrawl``, v4.x, v2 API).
Doc sections used:
  - Installation:   https://docs.firecrawl.dev/sdks/python#installation
  - Usage / API key: https://docs.firecrawl.dev/sdks/python#usage
  - Scraping a URL: https://docs.firecrawl.dev/sdks/python#scraping-a-url
  - Error handling: https://docs.firecrawl.dev/sdks/python#error-handling

Note: since SDK v4 the client silently runs keyless (lower rate limits) when no
key is set. This module refuses that and requires FIRECRAWL_API_KEY, so a
missing key fails loudly instead of degrading quietly in production.
"""

from __future__ import annotations

import os
import sys

from firecrawl import Firecrawl, FirecrawlError

ENV_VAR = "FIRECRAWL_API_KEY"


class MissingApiKeyError(RuntimeError):
    """Raised when FIRECRAWL_API_KEY is not set."""


class EmptyContentError(RuntimeError):
    """Raised when Firecrawl returns no markdown for the page."""


def _client() -> Firecrawl:
    api_key = os.environ.get(ENV_VAR, "").strip()
    if not api_key:
        raise MissingApiKeyError(f"Set {ENV_VAR} to your Firecrawl API key (fc-...).")
    return Firecrawl(api_key=api_key)


def url_to_markdown(
    url: str,
    *,
    only_main_content: bool = True,
    timeout_ms: int | None = None,
    client: Firecrawl | None = None,
) -> str:
    """Scrape ``url`` and return clean markdown.

    ``only_main_content`` strips navigation, headers and footers. Raises
    ``MissingApiKeyError``, ``EmptyContentError``, or a ``FirecrawlError``
    subclass (e.g. ``UnauthorizedError``, ``RateLimitError``,
    ``PaymentRequiredError``) from the SDK.
    """
    if not url or not url.strip():
        raise ValueError("url must be a non-empty string")

    fc = client or _client()
    doc = fc.scrape(
        url.strip(),
        formats=["markdown"],
        only_main_content=only_main_content,
        timeout=timeout_ms,
    )
    markdown = (getattr(doc, "markdown", None) or "").strip()
    if not markdown:
        raise EmptyContentError(f"Firecrawl returned no markdown for {url}")
    return markdown


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if len(args) != 1:
        print("usage: python -m tools.firecrawl_markdown <url>", file=sys.stderr)
        return 2
    try:
        print(url_to_markdown(args[0]))
    except (MissingApiKeyError, EmptyContentError, FirecrawlError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
