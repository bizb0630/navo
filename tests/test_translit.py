import pytest

from navo.translit import to_latin_1995, to_latin_2026


@pytest.mark.parametrize(
    "cyrillic, latin_1995, latin_2026",
    [
        ("ота", "ota", "ota"),
        ("баҳор булути, кўклам булути", "bahor buluti, koʻklam buluti", "bahor buluti, köklam buluti"),
        ("асҳоб", "asʼhob", "ashob"),
        ("шеър", "sheʼr", "şeʼr"),
        ("ер, поезд, объект", "yer, poyezd, obyekt", "yer, poyezd, obyekt"),
        ("мўъжиза", "moʻjiza", "möjiza"),
        ("Чўл ТОҒ ШОҲ", "Choʻl TOGʻ SHOH", "Çöl TOĞ ŞOH"),
        ("цирк, лицей, акция", "sirk, litsey, aksiya", "sirk, litsey, aksiya"),
        ("I, 21", "I, 21", "I, 21"),
    ],
)
def test_both_alphabets(cyrillic, latin_1995, latin_2026):
    assert to_latin_1995(cyrillic) == latin_1995
    assert to_latin_2026(cyrillic) == latin_2026
