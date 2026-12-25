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
