import os
import sys
from pathlib import Path


def test_prompt_resolver_env(monkeypatch):
    ROOT = Path(__file__).resolve().parent.parent
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))

    from app.core.prompts import PromptResolver

    monkeypatch.setenv("PROMPT_HELLO", "Hello ${name}!")
    r = PromptResolver()
    out = r.resolve(template_id="hello", variables={"name": "Alice"})
    assert out == "Hello Alice!"


def test_prompt_resolver_file(monkeypatch, tmp_path):
    ROOT = Path(__file__).resolve().parent.parent
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))

    from app.core.prompts import PromptResolver

    dirpath = tmp_path / "prompts"
    dirpath.mkdir()
    (dirpath / "welcome.txt").write_text("Welcome ${user}", encoding="utf-8")
    monkeypatch.setenv("PROMPTS_DIR", str(dirpath))

    r = PromptResolver()
    out = r.resolve(template_id="welcome", variables={"user": "Bob"})
    assert out == "Welcome Bob"

