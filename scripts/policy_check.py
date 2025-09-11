from __future__ import annotations

import os
import re
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

ALLOW_DIRS = {".git", ".github", "__pycache__", ".venv", "venv", "node_modules"}
ALLOW_FILES = {".env.example"}

# Simple secret-like token patterns (best-effort)
SECRET_PATTERNS = [
    re.compile(r"sk-[A-Za-z0-9_-]{10,}"),  # generic sk- token
]


def is_text_file(path: Path) -> bool:
    try:
        with path.open("rb") as fh:
            chunk = fh.read(4096)
        # Heuristic: treat as text if it decodes as utf-8
        chunk.decode("utf-8")
        return True
    except Exception:
        return False


def scan() -> int:
    violations: list[str] = []
    for p in ROOT.rglob("*"):
        if p.is_dir():
            if p.name in ALLOW_DIRS:
                # skip recursion into allowed dirs
                continue
            # rglob will still descend; filter at file stage
            continue
        rel = p.relative_to(ROOT)
        if rel.parts and (rel.parts[0] in ALLOW_DIRS):
            continue
        if rel.name in ALLOW_FILES:
            continue
        if not is_text_file(p):
            continue
        try:
            text = p.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            continue
        for pat in SECRET_PATTERNS:
            if pat.search(text):
                violations.append(str(rel))
                break

    if violations:
        print("[policy] Potential secret detected in files:")
        for v in violations:
            print(f" - {v}")
        print("[policy] Refusing to proceed. Remove secrets before committing.")
        return 1

    print("[policy] OK: no secret-like tokens found.")
    return 0


if __name__ == "__main__":
    sys.exit(scan())

