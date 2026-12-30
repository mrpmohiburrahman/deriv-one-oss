"""Regression tests for the Slack manifest IP allowlist in slack_oauth.generate_manifest.

generate_manifest() read a name (_ALLOWED_IP_ADDRESS_RANGES) that was never
defined, so every manifest build raised NameError before any Slack call. The
defined helper is _manifest_ip_allowlist(); an unset allowlist must inject no IPs.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


def test_generate_manifest_without_allowlist_does_not_crash(monkeypatch):
    import slack_oauth

    monkeypatch.delenv("SLACK_MANIFEST_IP_ALLOWLIST", raising=False)

    manifest = slack_oauth.generate_manifest(
        agent_name="Test Agent",
        description="A test agent.",
        include_events=False,
    )

    settings = manifest["settings"]
    # An unset allowlist must inject no IPs (restriction stays off).
    assert not settings.get("allowed_ip_address_ranges")


def test_generate_manifest_with_allowlist_injects_ips(monkeypatch):
    import slack_oauth

    monkeypatch.setenv("SLACK_MANIFEST_IP_ALLOWLIST", "1.2.3.4/32, 5.6.7.8/32")

    manifest = slack_oauth.generate_manifest(
        agent_name="Test Agent",
        description="A test agent.",
        include_events=False,
    )

    assert manifest["settings"]["allowed_ip_address_ranges"] == [
        "1.2.3.4/32",
        "5.6.7.8/32",
    ]
