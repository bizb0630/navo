"""Uzbek Cyrillic to Latin, in the 1995 alphabet and in the 2026 one.

Both are made directly from Cyrillic. Going 1995 -> 2026 by replacing "sh"
with "ş" is unsafe: in "асҳоб" the letters с and ҳ are two separate sounds.
"""

TURNED_COMMA = "\u02bb"  # the mark in oʻ and gʻ
APOSTROPHE = "\u02bc"  # tutuq belgisi

COMMON = {
    "а": "a", "б": "b", "в": "v", "г": "g", "д": "d", "ж": "j", "з": "z",
    "и": "i", "й": "y", "к": "k", "л": "l", "м": "m", "н": "n", "о": "o",
    "п": "p", "р": "r", "с": "s", "т": "t", "у": "u", "ф": "f", "х": "x",
    "қ": "q", "ҳ": "h", "э": "e", "ё": "yo", "ю": "yu", "я": "ya",
    "ы": "i", "ь": "",
}
LATIN_1995 = COMMON | {
    "ў": "o" + TURNED_COMMA, "ғ": "g" + TURNED_COMMA,
    "ш": "sh", "ч": "ch", "щ": "sh",
}
LATIN_2026 = COMMON | {"ў": "ö", "ғ": "ğ", "ш": "ş", "ч": "ç", "щ": "ş"}

VOWELS = set("аеёиоуўэюяы")
IOTATED = set("еёюя")


def _convert(text: str, table: dict[str, str], split_sh: bool) -> str:
    out = []
    for i, char in enumerate(text):
        low = char.lower()
        prev = text[i - 1].lower() if i > 0 else ""
        following = text[i + 1] if i + 1 < len(text) else ""

        if low == "е":
            starts_syllable = not prev.isalpha() or prev in VOWELS or prev in "ъь"
            new = "ye" if starts_syllable else "e"
        elif low == "ц":
            new = "ts" if prev in VOWELS else "s"
        elif low == "ъ":
            # объект -> obyekt, мўъжиза -> moʻjiza
            silent = following.lower() in IOTATED or prev == "ў"
            new = "" if silent and following else APOSTROPHE
        elif low == "ҳ" and prev == "с" and split_sh:
            new = APOSTROPHE + "h"  # Исҳоқ -> Isʼhoq
        elif low in table:
            new = table[low]
        else:
            new = char  # punctuation, digits, Latin

        if char.isupper():
            previous = text[i - 1] if i > 0 else ""
            all_caps = following.isupper() or (
                previous.isupper() and not following.islower()
            )
            new = new.upper() if all_caps else new[:1].upper() + new[1:]
        out.append(new)
    return "".join(out)


def to_latin_1995(text: str) -> str:
    """Return Cyrillic `text` in the Latin alphabet of 1995 (oʻ, gʻ, sh, ch)."""
    return _convert(text, LATIN_1995, split_sh=True)


def to_latin_2026(text: str) -> str:
    """Return Cyrillic `text` in the alphabet of law O‘RQ-1184 (ö, ğ, ş, ç)."""
    return _convert(text, LATIN_2026, split_sh=False)
