"""Invented mini-articles in the layout of the book, not quotations from it."""

from navo.parse import build_phrase, parse, split_pages

PAGE = """
СЎЗ — биринчи маъно, узун изоҳ бўл-
гани учун икки қатор:
Байтнинг биринчи қатори,
Лайли деган исм, байт ичида эмас,
Байтнинг охири. Лайли ва Мажнун, 74;
Яна бир мисол.
Хазойинул-маокий, IVa-15.
« и нав — янги сўз:
Сабъаи сайёр, 38-7.
ТОШ 1 — 1. қаттиқ жисм:
Муншаот, 135;
2. оғирлик ўлчови:
Вақфия, 716.
"""


def rows():
    return parse({21: PAGE.strip().splitlines()}, 21, 21)[0]


def test_every_meaning_and_phrase_is_a_row():
    found = [(r["headword_cyr"], r["phrase_cyr"], r["meaning_number"]) for r in rows()]
    assert found == [
        ("СЎЗ", "", ""),
        ("СЎЗ", "сўзи нав", ""),
        ("ТОШ", "", "1"),
        ("ТОШ", "", "2"),
    ]


def test_meaning_is_joined_across_lines():
    assert rows()[0]["meaning_cyr"] == "биринчи маъно, узун изоҳ бўлгани учун икки қатор"


def test_sources_are_kept_and_verse_is_not_a_source():
    assert rows()[0]["source_raw"] == "Лайли ва Мажнун, 74; Хазойинул-маоний, IVa-15"


def test_homonym_number_is_kept_for_all_meanings():
    assert [r["homonym_number"] for r in rows()] == ["", "", "I", "I"]


def test_nothing_is_marked_checked_by_the_machine():
    assert {r["status"] for r in rows()} == {"unchecked"}


def test_unreadable_start_is_reported():
    lines = ["ТОШ — жисм:", "Вақфия, 716;", "« ол тутилмоқ:"]
    assert parse({5: lines}, 5, 5)[1] == [(5, "« ол тутилмоқ:")]


def test_phrase_without_words_is_reported_not_parsed():
    lines = ["ТОШ — жисм:", "Вақфия, 716;", "« - — изоҳ:"]
    rows, suspects = parse({5: lines}, 5, 5)
    assert len(rows) == 1
    assert suspects == [(5, "« - — изоҳ:")]


def test_build_phrase():
    assert build_phrase("АБАД", "умри") == "абад умри"
    assert build_phrase("АБНО", "ии замон") == "абнойи замон"
    assert build_phrase("АБВОБ", "ул-мулук") == "абвобул-мулук"
    assert build_phrase("АБЛАҚ", "замона аблақи") == "замона аблақи"


def test_neighbours_correct_a_lost_watermark_and_a_misread_number():
    # The watermark of page 2 is lost, and the number of page 5 is misread as 8.
    printed = ["1", "3", "4", "8", "6", "7"]
    mark = "\nwww.ziyouz.com kutubxonasi\n"
    pages = split_pages(mark.join(f"text\n{number}" for number in printed))
    assert pages[4] == ["text", "4"]
    assert pages[5] == ["text", "8"]
    assert pages[7] == ["text", "7"]


VERB = [
    "ТОШ — 1. қаттиқ жисм:", "Муншаот, 135;", "2. оғирлик ўлчови:", "Вақфия, 716;",
    "« бўл- — 1. қотмоқ:", "Муншаот, 136;",
    "2. оғирлашмоқ:", "Муншаот, 137;",
    "3. жим турмоқ:", "Муншаот, 138.",
]


def senses(rows):
    return [(r["headword_cyr"], r["phrase_cyr"], r["meaning_number"]) for r in rows]


def test_later_meanings_keep_the_phrase_and_its_verb_hyphen():
    rows, suspects = parse({5: VERB}, 5, 5)
    assert senses(rows) == [
        ("ТОШ", "", "1"),
        ("ТОШ", "", "2"),
        ("ТОШ", "тош бўл-", "1"),
        ("ТОШ", "тош бўл-", "2"),
        ("ТОШ", "тош бўл-", "3"),
    ]
    assert rows[2]["meaning_cyr"] == "қотмоқ"
    assert suspects == []


def test_a_gap_in_the_numbers_is_reported_and_no_phrase_is_guessed():
    lines = ["ТОШ — жисм:", "Вақфия, 716;", "« и нав — янги тош:", "Вақфия, 717;", "2. қотмоқ:"]
    rows, suspects = parse({5: lines}, 5, 5)
    assert senses(rows)[-1] == ("ТОШ", "", "2")
    assert suspects == [(5, "2. қотмоқ:")]


def test_page_by_page_gives_the_same_rows_as_the_whole_volume():
    # One article on pages 5-8; the last meaning is cut by the end of page 7.
    pages = {
        5: VERB[:4] + ["5"],
        6: VERB[4:6] + ["6"],
        7: VERB[6:8] + ["3. жим тур-", "7"],
        8: ["моқ, индамаслик:", "Муншаот, 138.", "ТОҒ — баланд жой:", "Вақфия, 718.", "8"],
    }
    whole, _ = parse(pages, 5, 8)
    single = [row for page in pages for row in parse(pages, page, page)[0]]
    assert single == whole
    assert [r["page"] for r in whole] == [5, 5, 6, 7, 7, 8]
    assert whole[4]["meaning_cyr"] == "жим турмоқ, индамаслик"
    assert whole[4]["source_raw"] == "Муншаот, 138"


def test_misread_watermark_still_ends_the_page():
    text = "а\n1\nwww.ziyouz.com kutubxonasi\nб\n2\nwww.ziyouz.corr> kutubxonasi\nв\n3"
    assert split_pages(text) == {1: ["а", "1"], 2: ["б", "2"], 3: ["в", "3"]}


def test_glued_pages_are_cut_at_the_lost_page_number():
    # No watermark at all after page 5.
    mark = "\nwww.ziyouz.com kutubxonasi\n"
    chunks = [f"text {n}\n{n}" for n in range(1, 11)]
    chunks[4:6] = [chunks[4] + "\n" + chunks[5]]
    pages = split_pages(mark.join(chunks))
    assert pages == {n: [f"text {n}", str(n)] for n in range(1, 11)}
