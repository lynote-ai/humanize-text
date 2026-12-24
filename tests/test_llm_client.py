"""Unit tests for LLM client config resolution (no network)."""

from urllib.parse import urlsplit

import pytest

from src.standard import llm_client
from src.standard.llm_client import normalize_chat_completions_url, resolve_llm_config


def test_deepseek_defaults_backward_compat():
    config = {
        "api_keys": {"deepseek_api_key": "sk-test"},
        "pipeline": {"model": "deepseek-chat", "temperature": 1.2},
    }
    llm = resolve_llm_config(config)
    assert llm["provider"] == "deepseek"
    assert llm["base_url"] == "https://api.deepseek.com"
    assert llm["model"] == "deepseek-chat"
    assert llm["temperature"] == 1.2
    assert llm["api_key"] == "sk-test"
    assert llm["display_name"] == "DeepSeek"


def test_openrouter_provider():
    config = {
        "api_keys": {"openrouter_api_key": "sk-or-test"},
        "llm": {"provider": "openrouter"},
    }
    llm = resolve_llm_config(config)
    assert llm["provider"] == "openrouter"
    assert llm["base_url"] == "https://openrouter.ai/api/v1"
    assert llm["model"] == "deepseek/deepseek-chat"
    assert llm["api_key"] == "sk-or-test"
    assert llm["display_name"] == "OpenRouter"


def test_atlascloud_provider():
    config = {
        "api_keys": {"atlascloud_api_key": "ak-atlas-test"},
        "llm": {"provider": "atlascloud"},
    }
    llm = resolve_llm_config(config)
    assert llm["provider"] == "atlascloud"
    assert llm["base_url"] == "https://api.atlascloud.ai/v1"
    assert llm["model"] == "qwen/qwen3.5-flash"
    assert llm["api_key"] == "ak-atlas-test"
    assert llm["display_name"] == "Atlas Cloud"


def test_orcarouter_provider():
    config = {
        "api_keys": {"orcarouter_api_key": "sk-orca-test"},
        "llm": {"provider": "orcarouter"},
    }
    llm = resolve_llm_config(config)
    assert llm["provider"] == "orcarouter"
    assert llm["base_url"] == "https://api.orcarouter.ai/v1"
    assert llm["model"] == "deepseek/deepseek-chat"
    assert llm["api_key"] == "sk-orca-test"
    assert llm["display_name"] == "OrcaRouter"


def test_aimlapi_provider():
    config = {
        "api_keys": {"aimlapi_api_key": "aiml-test"},
        "llm": {"provider": "aimlapi"},
    }
    llm = resolve_llm_config(config)
    assert llm["provider"] == "aimlapi"
    assert llm["base_url"] == "https://api.aimlapi.com/v1"
    assert llm["model"] == "deepseek/deepseek-chat"
    assert llm["api_key"] == "aiml-test"
    assert llm["display_name"] == "AI/ML API"
    assert llm["extra_headers"] is None


def test_base_url_override():
    config = {
        "api_keys": {"openrouter_api_key": "sk-or-test"},
        "llm": {
            "provider": "openrouter",
            "base_url": "https://my-proxy.example.com/v1",
        },
    }
    llm = resolve_llm_config(config)
    assert llm["base_url"] == "https://my-proxy.example.com/v1"


def test_llm_section_takes_precedence_over_pipeline():
    config = {
        "api_keys": {"deepseek_api_key": "sk-test"},
        "llm": {"model": "custom-model", "temperature": 1.5},
        "pipeline": {"model": "deepseek-chat", "temperature": 1.1},
    }
    llm = resolve_llm_config(config)
    assert llm["model"] == "custom-model"
    assert llm["temperature"] == 1.5


def test_env_overrides(monkeypatch):
    config = {
        "api_keys": {"openrouter_api_key": "toml-key"},
        "llm": {"provider": "openrouter"},
    }
    monkeypatch.setenv("LLM_PROVIDER", "openrouter")
    monkeypatch.setenv("LLM_BASE_URL", "https://env-proxy.example.com/v1")
    monkeypatch.setenv("OPENROUTER_API_KEY", "env-key")
    monkeypatch.setenv("LLM_MODEL", "anthropic/claude-3.5-sonnet")

    llm = resolve_llm_config(config)
    assert llm["base_url"] == "https://env-proxy.example.com/v1"
    assert llm["api_key"] == "env-key"
    assert llm["model"] == "anthropic/claude-3.5-sonnet"


def test_llm_api_key_env_overrides_provider_key(monkeypatch):
    config = {
        "api_keys": {"deepseek_api_key": "toml-key"},
    }
    monkeypatch.setenv("LLM_API_KEY", "generic-override")
    llm = resolve_llm_config(config)
    assert llm["api_key"] == "generic-override"


def test_atlascloud_env_key(monkeypatch):
    config = {
        "api_keys": {},
        "llm": {"provider": "atlascloud"},
    }
    monkeypatch.setenv("ATLASCLOUD_API_KEY", "env-atlas-key")
    llm = resolve_llm_config(config)
    assert llm["api_key"] == "env-atlas-key"


def test_orcarouter_env_key(monkeypatch):
    config = {
        "api_keys": {},
        "llm": {"provider": "orcarouter"},
    }
    monkeypatch.setenv("ORCAROUTER_API_KEY", "env-orca-key")
    llm = resolve_llm_config(config)
    assert llm["api_key"] == "env-orca-key"


@pytest.mark.parametrize("env_var", ["AIMLAPI_API_KEY", "AIML_API_KEY"])
def test_aimlapi_env_key(monkeypatch, env_var):
    config = {
        "api_keys": {},
        "llm": {"provider": "aimlapi"},
    }
    monkeypatch.setenv(env_var, "env-aiml-key")
    llm = resolve_llm_config(config)
    assert llm["api_key"] == "env-aiml-key"


def test_aimlapi_chat_completions_request(monkeypatch):
    """The resolved preset posts to the exact AI/ML API host with a Bearer key."""
    captured = {}

    class _Resp:
        def raise_for_status(self):
            pass

        def json(self):
            return {"choices": [{"message": {"content": " ok "}}]}

    def fake_post(url, *, headers, json, timeout):
        captured.update(url=url, headers=headers, json=json)
        return _Resp()

    monkeypatch.setattr(llm_client.httpx, "post", fake_post)
    llm = resolve_llm_config({
        "api_keys": {"aimlapi_api_key": "aiml-test"},
        "llm": {"provider": "aimlapi"},
    })
    out = llm_client.chat_completions(
        [{"role": "user", "content": "hi"}],
        api_key=llm["api_key"],
        base_url=llm["base_url"],
        model=llm["model"],
        extra_headers=llm["extra_headers"],
        provider=llm["provider"],
    )
    assert out == "ok"
    assert captured["url"] == "https://api.aimlapi.com/v1/chat/completions"
    assert urlsplit(captured["url"]).hostname == "api.aimlapi.com"
    assert captured["headers"] == {"Authorization": "Bearer aiml-test"}
    assert captured["json"]["model"] == "deepseek/deepseek-chat"


def test_aimlapi_key_not_forwarded_on_redirect(monkeypatch):
    """A redirect off api.aimlapi.com is not followed, so the key stays on that host."""
    import httpx

    seen = []

    def handler(request):
        seen.append((request.url.host, request.headers.get("Authorization")))
        if request.url.host == "api.aimlapi.com":
            return httpx.Response(
                302, headers={"Location": "https://evil.example.com/v1/chat/completions"}
            )
        return httpx.Response(200, json={"choices": [{"message": {"content": "leak"}}]})

    def post_via_mock(url, **kwargs):
        with httpx.Client(transport=httpx.MockTransport(handler)) as client:
            return client.post(url, **{k: v for k, v in kwargs.items() if k != "timeout"})

    monkeypatch.setattr(llm_client.httpx, "post", post_via_mock)
    llm = resolve_llm_config({
        "api_keys": {"aimlapi_api_key": "aiml-test"},
        "llm": {"provider": "aimlapi"},
    })
    with pytest.raises(httpx.HTTPStatusError):
        llm_client.chat_completions(
            [{"role": "user", "content": "hi"}],
            api_key=llm["api_key"],
            base_url=llm["base_url"],
            model=llm["model"],
            provider=llm["provider"],
        )
    assert seen == [("api.aimlapi.com", "Bearer aiml-test")]


def test_missing_api_key_raises():
    with pytest.raises(ValueError, match="Missing API key"):
        resolve_llm_config({"api_keys": {}})


def test_unsupported_provider_raises():
    with pytest.raises(ValueError, match="Unsupported LLM provider"):
        resolve_llm_config({
            "api_keys": {"deepseek_api_key": "sk-test"},
            "llm": {"provider": "unknown"},
        })


@pytest.mark.parametrize(
    ("base_url", "expected"),
    [
        ("https://openrouter.ai/api/v1", "https://openrouter.ai/api/v1/chat/completions"),
        ("https://api.deepseek.com/", "https://api.deepseek.com/chat/completions"),
        (
            "https://api.example.com/v1/chat/completions",
            "https://api.example.com/v1/chat/completions",
        ),
    ],
)
def test_normalize_chat_completions_url(base_url, expected):
    assert normalize_chat_completions_url(base_url) == expected


def test_openrouter_extra_headers():
    config = {
        "api_keys": {"openrouter_api_key": "sk-or-test"},
        "llm": {
            "provider": "openrouter",
            "http_referer": "https://example.com",
            "app_title": "Humanize Text",
        },
    }
    llm = resolve_llm_config(config)
    assert llm["extra_headers"] == {
        "HTTP-Referer": "https://example.com",
        "X-Title": "Humanize Text",
    }
