"""Localization for Spond Tracker.

Home Assistant UI strings live in `translations/`. Runtime calendar strings
live in `calendar_translations/` to keep the HA translation schema valid.
The loader combines both for existing calendar consumers.
"""

import json
from pathlib import Path
from typing import TypeAlias, cast

TranslationValue: TypeAlias = str | dict[str, "TranslationValue"]
Translations: TypeAlias = dict[str, TranslationValue]

TRANSLATIONS_DIR = Path(__file__).parent / "translations"

STATUS_EMOJI = {
    "accepted": "✅",
    "declined": "❌",
    "unanswered": "❓",
    "not_invited": "🕗",
    "waitinglist": "⏳",
    "unknown": "❔",
    "cancelled": "🚫",
}

TASK_MARKER = "📋"


def load_translations(strings_dir: Path, lang: str) -> tuple[Translations, str]:
    """Load the translations JSON for `lang` with fallback chain: lang → base → en."""
    if lang == "no":
        lang = "nb"
    chain: list[str] = [lang]
    if "-" in lang:
        chain.append(lang.split("-", 1)[0])
    if "en" not in chain:
        chain.append("en")
    for code in chain:
        path = strings_dir / f"{code}.json"
        if path.exists():
            data = cast(Translations, json.loads(path.read_text(encoding="utf-8")))
            calendar_dir = strings_dir.parent / "calendar_translations"
            calendar_path = calendar_dir / f"{code}.json"
            if not calendar_path.exists():
                calendar_path = calendar_dir / "en.json"
            if calendar_path.exists():
                data["calendar"] = cast(
                    Translations, json.loads(calendar_path.read_text(encoding="utf-8"))
                )
            return data, code
    return {}, "en"
