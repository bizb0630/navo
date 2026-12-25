# navo

Code that turns *Alisher Navoiy asarlari tilining izohli lugʻati* (the
explanatory dictionary of Alisher Navoi's language, 4 volumes, Tashkent, Fan,
1983–85) from page scans into a dataset.

Navoi wrote in Chagatai, the literary ancestor of modern Uzbek. The dictionary
explains his words in modern Uzbek and says where he used them. Online I found it
as page scans and as an Android app, but not as data that can be downloaded.

**Status: early work, December 2026.** The parser runs on volume 1. No page has
been released yet. The first release is planned for May 2027: about 100 pages,
every row checked by a person.

## What a row looks like

One row is one meaning of one word or phrase.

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
| `status` | `checked` once a person has compared the row with the scan, Arabic aside |
| `arab_status` | the same for `headword_arab`; empty if there is no Arabic yet |

There are also `homonym_number` and `meaning_number`. Meanings are given in
Cyrillic, in the Latin alphabet of 1995, and in the alphabet that takes effect
in April 2027 (ö, ğ, ş, ç). See [the nine rows of page 21](data/sample_page_21.csv). A person has checked them against
the scan, except for the Arabic spellings.

## Run it

Python 3.11 or newer, no dependencies.

```
python -m navo parse raw/vol1.txt draft.csv --first 21 --last 23
python -m navo latin draft.csv
```

`parse` reads OCR text and writes a draft table. It also prints lines that look
like the start of an article but could not be read. After you correct the
Cyrillic by hand, `latin` fills both Latin columns again.

The OCR text is not in this repository. The parser expects the plain text of the
[archive.org scan](https://archive.org/details/AlisherNavoyiAsarlariTiliningIzohliLugatiI),
saved as `raw/vol1.txt`.

Tests: `pip install pytest`, then `pytest`.

## How well it works now

Compared with the scans of pages 21–23, the draft has all 25 headwords and 35 of
36 rows. It missed one phrase and did not report it. Letters inside the rows
still contain OCR errors, for example АБАДИИ for АБАДИЙ. Those are easy pages.
On page 60 the draft has 8 of 12 rows: two of the lost ones were reported, two
were not. So every row stays `unchecked` until a person compares it with the scan.

## Next

- Checks for empty fields, duplicates and words missing from the index in volume 4
- Arabic spellings from that index
- Compare OCR models on the same pages
- Pages 21–120, checked row by row

## Rights

The code is under the MIT license. The license does not cover the dictionary.
Navoi's verse is more than five hundred years old, but the definitions belong to
the dictionary's authors and publisher. Permission will be requested before any
larger part is published. This repository holds nine short rows as a sample, and
no scans, OCR text or verse.

## Author

navo is the idea and project of Behruz Izbaev
([GitHub](https://github.com/bizb0630), [Hugging Face](https://huggingface.co/bizb0630)).
Also by Behruz: [uzbek-idioms](https://huggingface.co/datasets/bizb0630/uzbek-idioms),
a dataset of 4,408 rows from a printed dictionary of Uzbek idioms.
