import os
import sys


def test_lm_profile_openaios_defaults(monkeypatch):
    ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    if ROOT not in sys.path:
        sys.path.insert(0, ROOT)

    from app.connectors.language_model_connector import LanguageModelConfig

    # Clear specific env and set profile
    monkeypatch.delenv("LM_PROVIDER", raising=False)
    monkeypatch.delenv("LM_BASE_URL", raising=False)
    monkeypatch.delenv("LM_MODEL", raising=False)
    monkeypatch.delenv("LM_CREDENTIALS_ENV", raising=False)
    monkeypatch.setenv("LM_PROFILE", "openaiOS")

    cfg = LanguageModelConfig.from_env()
    assert cfg.provider == "openrouter"
    assert (cfg.base_url or "").startswith("https://openrouter.ai/")
    assert cfg.model == "gpt-oss-120b"
    assert cfg.credentials_env == "OPENROUTER_API_KEY"


def test_lm_profile_does_not_override_explicit_env(monkeypatch):
    ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    if ROOT not in sys.path:
        sys.path.insert(0, ROOT)

    from app.connectors.language_model_connector import LanguageModelConfig

    monkeypatch.setenv("LM_PROFILE", "openaiOS")
    # Explicitly force local-echo regardless of profile
    monkeypatch.setenv("LM_PROVIDER", "local-echo")
    monkeypatch.setenv("LM_MODEL", "custom-model")

    cfg = LanguageModelConfig.from_env()
    assert cfg.provider == "local-echo"
    assert cfg.model == "custom-model"
