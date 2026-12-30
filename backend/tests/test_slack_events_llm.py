"""Regression tests for Slack agent LLM key resolution in api_slack_events."""

from __future__ import annotations

import asyncio
import sys
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


def _make_agent() -> SimpleNamespace:
    return SimpleNamespace(
        id="agent-test-1",
        name="Test Slack Agent",
        gateway_api_key_ref=None,
        llm_model="auto",
        skill_ids="[]",
        max_tool_turns_override=0,
    )


def test_call_llm_without_gateway_key_returns_unavailable_message(monkeypatch):
    import api_slack_events

    monkeypatch.setattr(api_slack_events, "_MODEL_GATEWAY_API_KEY", None)

    outcome = asyncio.run(
        api_slack_events._call_llm(
            system_prompt="You are a helper.",
            user_content="hello",
            agent=_make_agent(),
        )
    )

    assert outcome.text == "I'm unable to process your request right now. Please try again later."


def test_call_llm_uses_platform_gateway_api_key(monkeypatch):
    import agent_knowledge_base_tool
    import agent_llm
    import api_slack_events
    import token_tracking

    captured: dict[str, object] = {}

    async def _fake_openai_loop(**kwargs):
        captured["api_key"] = kwargs["api_key"]
        return "Hello from model"

    monkeypatch.setattr(api_slack_events, "_MODEL_GATEWAY_API_KEY", "test-platform-key")
    monkeypatch.setattr(agent_llm, "uses_openai_agent_transport", lambda _model: True)
    monkeypatch.setattr(agent_llm, "run_agent_openai_tool_loop", _fake_openai_loop)
    monkeypatch.setattr(agent_knowledge_base_tool, "knowledge_base_enabled_for_agent", lambda _agent: False)
    monkeypatch.setattr(token_tracking, "record_token_usage", lambda *args, **kwargs: None)

    outcome = asyncio.run(
        api_slack_events._call_llm(
            system_prompt="You are a helper.",
            user_content="hello",
            agent=_make_agent(),
        )
    )

    assert captured["api_key"] == "test-platform-key"
    assert outcome.text == "Hello from model"
