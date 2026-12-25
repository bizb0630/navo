"""Split raw OCR text of the dictionary into rows, one per meaning.

An article looks like this in the book:

    АБАД — meaning:            headword
    verse, Source, 138;        example and where Navoi wrote it
    2. meaning:                second meaning
    ≈ умри — meaning:          phrase built on the headword
"""

import re
from collections import Counter
from difflib import get_close_matches

PAGE_END = "www.ziyouz.com kutubxonasi"  # watermark at the foot of every scan
MAX_LOST_PAGES = 10
CAPS = "А-ЯЁЎҚҒҲ"

# The book prints ≈ before a phrase. OCR reads it as « or ~.
# OCR also turns the long dash into _ or -, and the homonym number I into 1.
HEADWORD = re.compile(rf"^([{CAPS}][{CAPS}6 /-]*?)(-?)(?:\s+([IVX1]+))?\s*(?:—|[_–-]\s)\s*(.+)$")
PHRASE = re.compile(r"^[«~≈]\s*([^\W\d_][^—»]*?)\s*—\s*(.+)$")
NUMBERED = re.compile(r"^(\d)\s?\.\s+(.+)$")
# Lines that probably open an article or a phrase. If they do not parse, the
# person who checks the page has to look at them.
LOOKS_LIKE_START = re.compile(rf"^([{CAPS}]{{3,}}|[«~≈]\s)")

# Where in a work the example stands: "IVа-15", "74". Always has a digit or a
# Latin letter, so a comma in a line of verse is not mistaken for a source.
SOURCE_END = re.compile(r"[,;]\s*([^,;]{0,20}[0-9A-Za-z][^,;]{0,20}?)\s*[;.]?$")
WORKS = [
    "Арбаин", "Вақфия", "Лайли ва Мажнун", "Лисонут-тайр", "Мажолисун-нафоис",
    "Маҳбубул-қулуб", "Мезонул-авзон", "Муншаот", "Муҳокаматул-луғатайн",
    "Назмул-жавоҳир", "Насойимул-муҳаббат", "Сабъаи сайёр",
    "Садди Искандарий", "Тарихи анбиё ва ҳукамо", "Тарихи мулуки Ажам",
    "Фарҳод ва Ширин", "Хазойинул-маоний", "Хамсатул-мутаҳаййирин",
    "Ғаройибус-сиғар", "Ҳайратул-аброр", "Ҳолоти Паҳлавон Муҳаммад",
    "Ҳолоти Саййид Ҳасан Ардашер",
]


def find_source(line: str) -> str:
    """Return "Title, place" if the line ends with a source, else "".

    The title is matched to the list of works, so "Хазойинул-маокий" is
    corrected. The place is left exactly as OCR read it.
    """
    end = SOURCE_END.search(line)
    if not end:
        return ""
    before = line[: end.start()]
    for capital in re.finditer(rf"[{CAPS}]", before):
        title = get_close_matches(before[capital.start():], WORKS, n=1, cutoff=0.8)
        if title:
            return f"{title[0]}, {end.group(1)}"
    return ""


def split_pages(text: str) -> dict[int, list[str]]:
    """Return {printed page number: non-empty lines}.

    OCR loses the watermark on some pages, so a plain count drifts, and it also
    misreads page numbers. So each page asks its neighbours: the most common
    difference between the printed number and the count is taken as the shift.
    """
    chunks = []
    for chunk in text.split(PAGE_END):
        lines = [line.strip() for line in chunk.splitlines()]
        chunks.append([line for line in lines if line])

    shifts = []
    for count, lines in enumerate(chunks, start=1):
        last = lines[-1] if lines else ""
        shift = int(last) - count if last.isdecimal() else None
        plausible = shift is not None and 0 <= shift <= MAX_LOST_PAGES
        shifts.append(shift if plausible else None)

    pages = {}
    for i, lines in enumerate(chunks):
        nearby = [s for s in shifts[max(0, i - 5): i + 6] if s is not None]
        shift = Counter(nearby).most_common(1)[0][0] if nearby else 0
        pages.setdefault(i + 1 + shift, []).extend(lines)
    return pages


def build_phrase(headword: str, tail: str) -> str:
    """Put the headword in place of ≈: АБАД + "умри" -> "абад умри"."""
    word = headword.lower()
    first = tail.split()[0]
    if word[:4] in tail:  # "≈ замона аблақи" already contains the word
        return tail
    if first in {"и", "йи", "ии"} or first.startswith("ул-"):
        ending = "йи" if first == "ии" else first
        return word + ending + tail[len(first):]
    return f"{word} {tail}"


def parse(pages: dict[int, list[str]], first: int, last: int) -> tuple[list[dict], list[tuple[int, str]]]:
    """Return rows of the articles that start on pages `first`..`last`.

    The second value lists (page, line) that look like the start of an article
    or a phrase but were not understood.
    """
    rows = []
    suspects = []
    row = None
    in_meaning = False  # True until the colon that ends the meaning

    def start(page, headword, homonym, phrase, number, text):
        nonlocal row, in_meaning
        row = {
            "headword_cyr": headword,
            "homonym_number": homonym,
            "phrase_cyr": phrase,
            "meaning_number": number,
            "meaning_cyr": "",
            "source_raw": "",
            "volume": 1,
            "page": page,
            "status": "unchecked",
        }
        rows.append(row)
        in_meaning = True
        add_meaning(text)

    def add_meaning(text):
        nonlocal in_meaning
        joined = row["meaning_cyr"]
        if joined.endswith("-"):  # word broken at the end of a line
            joined = joined[:-1] + text
        else:
            joined = f"{joined} {text}".strip()
        if ":" in text:
            joined = joined[: joined.rindex(":")].rstrip()
            in_meaning = False
        row["meaning_cyr"] = joined

    # One page further, because the last article can run over the page end.
    for page in range(first, last + 2):
        for line in pages.get(page, []):
            head = HEADWORD.match(line)
            phrase = PHRASE.match(line)
            numbered = NUMBERED.match(line)

            if not (head or phrase) and LOOKS_LIKE_START.match(line) and page <= last:
                suspects.append((page, line))

            if head:
                if page > last:
                    return rows, suspects
                word, stem, homonym, text = head.groups()
                word = word.strip().replace("6", "Б") + stem
                first_meaning = NUMBERED.match(text)
                number = ""
                if first_meaning:
                    number, text = first_meaning.groups()
                start(page, word, (homonym or "").replace("1", "I"), "", number, text)
            elif row is None:
                continue
            elif phrase:
                tail, text = phrase.groups()
                tail, text = tail.rstrip(" -"), text.lstrip(" -")
                word = row["headword_cyr"]
                start(page, word, row["homonym_number"], build_phrase(word, tail), "", text)
            elif numbered and not in_meaning:
                number, text = numbered.groups()
                start(page, row["headword_cyr"], row["homonym_number"], "", number, text)
            elif in_meaning:
                add_meaning(line)
            else:
                source = find_source(line)
                row["source_raw"] = "; ".join(filter(None, [row["source_raw"], source]))
    return rows, suspects
