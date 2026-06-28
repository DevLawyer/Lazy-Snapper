from __future__ import annotations

import json
from pathlib import Path

LOCALE_DIR = Path(__file__).parent / "locale"

_translations: dict[str, str] = {}
_current_language: str = "es"

LANGUAGES: dict[str, str] = {
    "es": "Español",
    "en": "English",
}


def load_language(lang: str = "es") -> None:
    global _current_language, _translations
    _current_language = lang
    _translations.clear()
    path = LOCALE_DIR / f"{lang}.json"
    if path.exists():
        with open(path, encoding="utf-8") as f:
            _translations.update(json.load(f))


def _(text: str) -> str:
    return _translations.get(text, text)


def get_current_language() -> str:
    return _current_language
