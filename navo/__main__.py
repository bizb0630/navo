"""Command line: `parse` makes a draft table, `latin` fills the Latin columns."""

import argparse
import csv
from pathlib import Path

from navo.parse import parse, split_pages
from navo.translit import to_latin_1995, to_latin_2026

FIELDS = [
    "headword_cyr", "headword_arab", "homonym_number", "phrase_cyr",
    "meaning_number", "meaning_cyr", "meaning_lat1995", "meaning_lat2026",
    "source_raw", "volume", "page", "status", "arab_status",
]


def add_latin(row: dict) -> dict:
    meaning = row["meaning_cyr"]
    return row | {
        "meaning_lat1995": to_latin_1995(meaning),
        "meaning_lat2026": to_latin_2026(meaning),
    }


def write(path: Path, rows: list[dict]) -> None:
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, FIELDS, restval="", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    parser = argparse.ArgumentParser(prog="navo")
    commands = parser.add_subparsers(dest="command", required=True)

    p = commands.add_parser("parse", help="OCR text to a draft CSV")
    p.add_argument("text", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--first", type=int, required=True, help="first page")
    p.add_argument("--last", type=int, required=True, help="last page")

    p = commands.add_parser("latin", help="refill the Latin columns after corrections")
    p.add_argument("table", type=Path)

    args = parser.parse_args()
    if args.command == "parse":
        pages = split_pages(args.text.read_text(encoding="utf-8"))
        rows, suspects = parse(pages, args.first, args.last)
        write(args.output, [add_latin(row) for row in rows])
        print(f"{len(rows)} draft rows -> {args.output}")
        print(f"{len(suspects)} lines to look at by hand:")
        for page, line in suspects:
            print(f"  p. {page}: {line}")
    else:
        with args.table.open(encoding="utf-8", newline="") as file:
            rows = list(csv.DictReader(file))
        write(args.table, [add_latin(row) for row in rows])
        print(f"{len(rows)} rows updated in {args.table}")


if __name__ == "__main__":
    main()
