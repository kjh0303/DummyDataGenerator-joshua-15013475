from __future__ import annotations

import sys
import unicodedata
from dataclasses import fields
from typing import Any, Sequence

import crud

for stream in (sys.stdout, sys.stderr):
    if hasattr(stream, "reconfigure"):
        stream.reconfigure(encoding="utf-8")


def display_width(text: str) -> int:
    return sum(2 if unicodedata.east_asian_width(ch) in "WF" else 1 for ch in text)


def pad(text: str, width: int) -> str:
    return text + " " * (width - display_width(text))


def print_table(title: str, records: Sequence[Any]) -> None:
    print(f"\n===== {title} ({len(records)}건) =====")
    if not records:
        print("등록된 데이터가 없습니다.")
        return

    columns = [f.name for f in fields(records[0])]
    rows = [[str(getattr(r, c)) if getattr(r, c) is not None else "-" for c in columns] for r in records]
    widths = [max(display_width(col), *(display_width(row[i]) for row in rows)) for i, col in enumerate(columns)]

    def format_row(values: list[str]) -> str:
        return " | ".join(pad(v, w) for v, w in zip(values, widths))

    header = format_row(columns)
    print(header)
    print("-" * len(header))
    for row in rows:
        print(format_row(row))


def main() -> None:
    print_table("시료 (samples.json)", crud.list_samples())
    print_table("주문 (orders.json)", crud.list_orders())
    print_table("생산큐 (production_queue.json)", crud.list_queues())


if __name__ == "__main__":
    main()
