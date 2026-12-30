"""Regression: a failed URL fetch reports the HTTP error instead of crashing.

_fetch_url_content catches httpx.HTTPStatusError, so the function must import
httpx. Before the fix, evaluating the except clause raised NameError and
aborted the whole chat stream instead of returning the HTTP error text.
"""

from __future__ import annotations

import asyncio
import sys
from pathlib import Path

import httpx

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


def test_fetch_url_reports_http_error_instead_of_nameerror(monkeypatch):
    import url_fetch_guard
    from main import _fetch_url_content

    url = "https://example.com/missing"
    response = httpx.Response(404, request=httpx.Request("GET", url))

    async def _fake_fetch(_url, **_kwargs):
        return response

    monkeypatch.setattr(url_fetch_guard, "validate_fetch_url", lambda _u: (True, None))
    monkeypatch.setattr(url_fetch_guard, "async_fetch_response", _fake_fetch)

    result = asyncio.run(_fetch_url_content(url))

    assert result == "Error: HTTP 404 — Not Found"
