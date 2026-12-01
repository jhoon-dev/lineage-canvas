"""Select the language for messages printed by the Python generator."""

import locale
import os


def system_language() -> str:
    for name in ("LC_ALL", "LC_MESSAGES", "LANG"):
        value = os.environ.get(name, "").strip()
        if value:
            code = value.lower().replace("-", "_").split("_")[0].split(".")[0]
            return "ko" if code == "ko" else "en"

    if os.name == "nt":
        import ctypes

        language_id = ctypes.windll.kernel32.GetUserDefaultUILanguage()
        return "ko" if (language_id & 0x3FF) == 0x12 else "en"

    language, _ = locale.getlocale()
    return "ko" if language and language.lower().split("_")[0] == "ko" else "en"


def message(english: str, korean: str) -> str:
    return korean if system_language() == "ko" else english
