import pytest

from agents import langchain_agent as agent


def test_defaults_to_anthropic(monkeypatch):
    monkeypatch.delenv("AGENT_PROVIDER", raising=False)
    monkeypatch.delenv("AGENT_MODEL", raising=False)
    assert agent.resolve_target() == ("anthropic", "claude-sonnet-4-6")


def test_google_provider_from_environment(monkeypatch):
    monkeypatch.setenv("AGENT_PROVIDER", "google")
    monkeypatch.delenv("AGENT_MODEL", raising=False)
    assert agent.resolve_target() == ("google", "gemini-flash-latest")


def test_model_override(monkeypatch):
    monkeypatch.setenv("AGENT_PROVIDER", "google")
    monkeypatch.setenv("AGENT_MODEL", "gemini-4-hydrogen")
    assert agent.describe_target() == "google/gemini-4-hydrogen"


def test_unsupported_provider_is_rejected():
    with pytest.raises(ValueError):
        agent.resolve_target("someprovider")


def test_missing_key_is_reported(monkeypatch):
    monkeypatch.delenv("GOOGLE_API_KEY", raising=False)
    with pytest.raises(EnvironmentError):
        agent._build_llm("google", "gemini-flash-latest")


@pytest.mark.parametrize("provider,key", [("anthropic", "ANTHROPIC_API_KEY"), ("google", "GOOGLE_API_KEY")])
def test_agent_builds_for_each_provider(monkeypatch, provider, key):
    monkeypatch.setenv(key, "test-key")
    executor = agent._build_agent(provider)
    assert [t.name for t in executor.tools] == ["lookup_internal_docs", "send_notification", "delete_customer_record"]


def test_content_block_replies_become_plain_text():
    blocks = [{"type": "text", "text": "Hello! "}, {"type": "text", "text": "I can help."}]
    assert agent._as_text(blocks) == "Hello! I can help."
    assert agent._as_text("plain") == "plain"
    assert agent._as_text(None) == ""
