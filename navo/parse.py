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

# Watermark at the foot of every scan. OCR can spoil it: "www.ziyouz.corr> kutubxonasi".
PAGE_END = re.compile(r"^[ \t]*www\.ziyouz\S*[ \t]+kutub\w*[ \t]*$", re.MULTILINE)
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
    misreads page numbers. So the difference between the printed number and the
    count is trusted only if a neighbour has the same one. If not, the page takes
    the most common difference around it.
    If a page is still missing, its number stands inside the next page: the two
    were glued together, so they are cut there.
    """
    chunks = []
    for chunk in PAGE_END.split(text):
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
        nearby = Counter(s for s in shifts[max(0, i - 5): i + 6] if s is not None)
        shift = nearby.most_common(1)[0][0] if nearby else 0
        if nearby[shifts[i]] > 1:  # its own number, confirmed by a neighbour
            shift = shifts[i]
        pages.setdefault(i + 1 + shift, []).extend(lines)

    for page in sorted(pages):
        lines, lost = pages[page], str(page - 1)
        if page - 1 not in pages and lost in lines[1:-1]:
            cut = lines.index(lost, 1) + 1
            pages[page - 1], pages[page] = lines[:cut], lines[cut:]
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


def split_number(text: str) -> tuple[str, str]:
    """Split "1. meaning" into ("1", "meaning"); the number may be absent."""
    numbered = NUMBERED.match(text)
    return numbered.groups() if numbered else ("", text)


def parse(pages: dict[int, list[str]], first: int, last: int) -> tuple[list[dict], list[tuple[int, str]]]:
    """Return the rows that start on pages `first`..`last`.

    An article can run over several pages. So reading begins before `first`, to
    know the headword that is still open there, and goes on after `last` until
    the last row ends. One page gives the same rows as the whole volume.

    The second value lists (page, line) that look like the start of an article
    or a phrase but were not understood, and meanings whose number does not
    follow the one before: something was lost between them.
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

    def result():
        return (
            [r for r in rows if first <= r["page"] <= last],
            [s for s in suspects if first <= s[0] <= last],
        )

    for page in sorted(pages):
        lines = pages[page]
        if lines and lines[-1].isdecimal():  # the printed page number
            lines = lines[:-1]
        for line in lines:
            head = HEADWORD.match(line)
            phrase = PHRASE.match(line)
            numbered = NUMBERED.match(line)

            if not (head or phrase) and LOOKS_LIKE_START.match(line):
                suspects.append((page, line))

            if page > last and (head or phrase or (numbered and not in_meaning)):
                return result()

            if head:
                word, stem, homonym, text = head.groups()
                word = word.strip().replace("6", "Б") + stem
                number, text = split_number(text)
                start(page, word, (homonym or "").replace("1", "I"), "", number, text)
            elif row is None:
                continue
            elif phrase:
                tail, text = phrase.groups()
                stem = "-" if re.search(r"\w-[ -]*$", tail) else ""  # "бўл-" is a verb
                tail = tail.rstrip(" -") + stem
                number, text = split_number(text.lstrip(" -"))
                word = row["headword_cyr"]
                start(page, word, row["homonym_number"], build_phrase(word, tail), number, text)
            elif numbered and not in_meaning:
                number, text = numbered.groups()
                follows = row["meaning_number"] == str(int(number) - 1)
                if not follows:
                    suspects.append((page, line))
                # "2." after a phrase without "1." belongs to a phrase OCR has lost.
                same_phrase = row["phrase_cyr"] if follows else ""
                start(page, row["headword_cyr"], row["homonym_number"], same_phrase, number, text)
            elif in_meaning:
                add_meaning(line)
            else:
                source = find_source(line)
                row["source_raw"] = "; ".join(filter(None, [row["source_raw"], source]))
    return result()
