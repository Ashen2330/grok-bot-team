#!/usr/bin/env python3
"""Roll a usage CSV export up by day and by ISO week.

Expected columns (case-insensitive; extras are ignored):

  date            Required. YYYY-MM-DD, or a datetime whose date part is used.
  tokens          Optional. If missing, input_tokens + output_tokens is used.
  input_tokens    Optional.
  output_tokens   Optional.
  cost            Optional. Also accepts cost_usd, amount.
  bot             Optional. Also accepts agent, feature. Used only in the
                  optional --by-bot breakdown.
  currency        Optional. Printed if present and consistent.

The sample file at scripts/examples/usage_sample.csv is SYNTHETIC
example data, written so this script has something to run against. It is
not a real export and not this team's usage.

A real export's column names vary. This script is deliberately small:
map or rename columns to the names above, or pass --date-col / --tokens-col
/ --cost-col.
"""

from __future__ import annotations

import argparse
import csv
import sys
from collections import defaultdict
from datetime import date, datetime
from pathlib import Path


def _norm(name: str) -> str:
    return "".join(ch for ch in name.strip().lstrip("\ufeff").lower() if ch.isalnum() or ch == "_")


def _find_col(header_map: dict[str, str], *candidates: str) -> str | None:
    for c in candidates:
        key = _norm(c)
        if key in header_map:
            return header_map[key]
    return None


def _parse_date(value: str) -> date | None:
    value = (value or "").strip()
    if not value:
        return None
    for fmt in ("%Y-%m-%d", "%Y/%m/%d", "%m/%d/%Y", "%Y-%m-%dT%H:%M:%S", "%Y-%m-%d %H:%M:%S"):
        try:
            return datetime.strptime(value[:19] if "T" in value or " " in value else value, fmt if "T" not in value and " " not in value else fmt).date()
        except ValueError:
            continue
    # ISO date prefix
    try:
        return date.fromisoformat(value[:10])
    except ValueError:
        return None


def _parse_float(value: str) -> float:
    value = (value or "").strip().replace(",", "")
    if value == "" or value == "-":
        return 0.0
    return float(value)


def _iso_week_label(d: date) -> str:
    iso_year, iso_week, _ = d.isocalendar()
    monday = date.fromisocalendar(iso_year, iso_week, 1)
    sunday = date.fromisocalendar(iso_year, iso_week, 7)
    return f"{iso_year}-W{iso_week:02d} ({monday.isoformat()}–{sunday.isoformat()})"


def load_rows(
    path: Path,
    date_col: str | None = None,
    tokens_col: str | None = None,
    cost_col: str | None = None,
    bot_col: str | None = None,
) -> tuple[list[dict], str | None]:
    with path.open(newline="", encoding="utf-8-sig") as fh:
        filtered = (line for line in fh if line.lstrip() and not line.lstrip().startswith("#"))
        reader = csv.DictReader(filtered)
        if not reader.fieldnames:
            raise SystemExit(f"no header row in {path}")
        header_map = {_norm(h): h for h in reader.fieldnames}

        dcol = date_col or _find_col(header_map, "date", "day", "timestamp")
        tcol = tokens_col or _find_col(header_map, "tokens", "total_tokens", "token_count")
        in_col = _find_col(header_map, "input_tokens", "prompt_tokens", "in_tokens")
        out_col = _find_col(header_map, "output_tokens", "completion_tokens", "out_tokens")
        ccol = cost_col or _find_col(header_map, "cost", "cost_usd", "amount", "usd")
        bcol = bot_col or _find_col(header_map, "bot", "agent", "feature", "name")
        cur_col = _find_col(header_map, "currency")

        if not dcol:
            raise SystemExit(
                "could not find a date column (tried date, day, timestamp). "
                "Pass --date-col."
            )
        if not tcol and not (in_col or out_col):
            raise SystemExit(
                "could not find a tokens column (tried tokens, total_tokens, "
                "or input_tokens + output_tokens). Pass --tokens-col."
            )

        rows: list[dict] = []
        currencies: set[str] = set()
        for raw in reader:
            d = _parse_date(raw.get(dcol, ""))
            if d is None:
                continue
            if tcol:
                tokens = _parse_float(raw.get(tcol, ""))
            else:
                tokens = _parse_float(raw.get(in_col, "") if in_col else "") + _parse_float(
                    raw.get(out_col, "") if out_col else ""
                )
            cost = _parse_float(raw.get(ccol, "") if ccol else "")
            bot = (raw.get(bcol, "") if bcol else "").strip() or "(ungrouped)"
            currency = (raw.get(cur_col, "") if cur_col else "").strip()
            if currency:
                currencies.add(currency)
            rows.append({"date": d, "tokens": tokens, "cost": cost, "bot": bot})

    currency = None
    if len(currencies) == 1:
        currency = next(iter(currencies))
    elif len(currencies) > 1:
        currency = "mixed"
    return rows, currency


def _fmt_tokens(n: float) -> str:
    if abs(n - round(n)) < 1e-9:
        return f"{int(round(n)):,}"
    return f"{n:,.1f}"


def _fmt_cost(n: float) -> str:
    return f"{n:,.4f}"


def print_report(rows: list[dict], currency: str | None, by_bot: bool) -> None:
    if not rows:
        print("No data rows.")
        return

    unit = currency or "cost units"
    by_day: dict[date, list[dict]] = defaultdict(list)
    by_week: dict[str, list[dict]] = defaultdict(list)
    by_bot_map: dict[str, list[dict]] = defaultdict(list)
    for row in rows:
        by_day[row["date"]].append(row)
        by_week[_iso_week_label(row["date"])].append(row)
        by_bot_map[row["bot"]].append(row)

    def summarize(group: list[dict]) -> tuple[float, float, int]:
        tokens = sum(r["tokens"] for r in group)
        cost = sum(r["cost"] for r in group)
        return tokens, cost, len(group)

    print("Per day")
    print(f"{'date':<12} {'tokens':>12} {'cost':>12} {'rows':>6}")
    for day in sorted(by_day):
        tokens, cost, n = summarize(by_day[day])
        print(f"{day.isoformat():<12} {_fmt_tokens(tokens):>12} {_fmt_cost(cost):>12} {n:>6}")

    print()
    print(f"Per ISO week (Monday–Sunday), {unit}")
    print(f"{'week':<36} {'tokens':>12} {'cost':>12} {'rows':>6}")
    # sort by the date prefix inside the label
    def week_key(label: str) -> str:
        return label

    for label in sorted(by_week, key=week_key):
        tokens, cost, n = summarize(by_week[label])
        print(f"{label:<36} {_fmt_tokens(tokens):>12} {_fmt_cost(cost):>12} {n:>6}")

    tokens, cost, n = summarize(rows)
    print()
    first = min(r["date"] for r in rows)
    last = max(r["date"] for r in rows)
    print(f"Total  {first.isoformat()} to {last.isoformat()}")
    print(f"  tokens: {_fmt_tokens(tokens)}")
    print(f"  cost:   {_fmt_cost(cost)} {unit}")
    print(f"  rows:   {n}")

    if by_bot:
        print()
        print("Per bot (whole window)")
        print(f"{'bot':<16} {'tokens':>12} {'cost':>12} {'rows':>6}")
        for bot in sorted(by_bot_map):
            tokens, cost, n = summarize(by_bot_map[bot])
            print(f"{bot:<16} {_fmt_tokens(tokens):>12} {_fmt_cost(cost):>12} {n:>6}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    parser.add_argument("csv_path", type=Path, help="Path to a usage CSV export")
    parser.add_argument("--date-col", help="Date column name, if not auto-detected")
    parser.add_argument("--tokens-col", help="Tokens column name, if not auto-detected")
    parser.add_argument("--cost-col", help="Cost column name, if not auto-detected")
    parser.add_argument("--bot-col", help="Bot column name, if not auto-detected")
    parser.add_argument("--by-bot", action="store_true", help="Also print a per-bot total")
    args = parser.parse_args(argv)

    if not args.csv_path.is_file():
        print(f"file not found: {args.csv_path}", file=sys.stderr)
        return 1

    rows, currency = load_rows(
        args.csv_path,
        date_col=args.date_col,
        tokens_col=args.tokens_col,
        cost_col=args.cost_col,
        bot_col=args.bot_col,
    )
    print_report(rows, currency, by_bot=args.by_bot)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
