# navo

I'm turning an old dictionary of Alisher Navoi's language into an open dataset.

Navoi wrote in Chagatai, the old literary form of Uzbek. In 1983–85 a 4-volume
dictionary of his words came out in Tashkent (*Alisher Navoiy asarlari tilining
izohli lugʻati*). It gives each word's meaning in modern Uzbek and where Navoi
used it. I could only find it as scans and an Android app, nothing you can
download as data. I like digging data out of old Soviet books, so here we are.

**It's early.** The code reads volume 1, but only page 21 is checked so far.
I'm aiming for a first release of about 100 checked pages in May 2027.

## The data

One row = one meaning of one word or phrase. Page 21 is in
[data/sample_page_21.csv](data/sample_page_21.csv).

| Field | Example |
|---|---|
| `headword_cyr` | АБАД |
| `headword_arab` | ابد |
| `phrase_cyr` | абад умри |
| `meaning_cyr` | туганмас, боқий умр |
| `meaning_lat1995` | tuganmas, boqiy umr |
| `meaning_lat2026` | tuganmas, boqiy umr |
| `source_raw` | Хазойинул-маоний, IVа-41; Хазойинул-маоний, IVа-15 |
| `volume`, `page` | 1, 21 |
| `status` | `checked` or `unchecked` against the scan |
| `arab_status` | same, for the Arabic spelling |

Plus `homonym_number` and `meaning_number`.

Why two Latin columns: Uzbekistan switches to a new alphabet in April 2027
(ö, ğ, ş, ç), so I'm keeping both.

I can't read Arabic script yet, so the Arabic spellings are still `unchecked`.

## Run it

Python 3.11+, nothing to install.

```
python -m navo parse raw/vol1.txt draft.csv --first 21 --last 23
python -m navo latin draft.csv
```

`parse` makes a draft table and prints the lines it couldn't read. Fix the
Cyrillic by hand, then `latin` refills both Latin columns.

You need the text of the
[archive.org scan](https://archive.org/details/AlisherNavoyiAsarlariTiliningIzohliLugatiI)
saved as `raw/vol1.txt`. It's not in this repo.

Tests: `pip install pytest`, then `pytest`.

## How good is it

Depends on the page. On pages 21–23 it got 35 of 36 rows. On page 60, only 8 of 12,
because the OCR loses dashes there. The letters have typos too (АБАДИИ instead of
АБАДИЙ). That's why every row has to be checked by hand.

## To do

- check for empty fields, duplicates and missing words
- take the Arabic spellings from the index in volume 4
- try better OCR
- pages 21–120

## Rights

The code is MIT. The dictionary isn't mine: the definitions belong to its authors
and publisher, and I plan to ask for permission before releasing more. For now
there are only nine short rows here, no scans.

I also made [uzbek-idioms](https://huggingface.co/datasets/bizb0630/uzbek-idioms),
4,408 rows from a dictionary of Uzbek idioms.
