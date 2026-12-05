#!/usr/bin/env python3
"""Compute win rate, average win/loss, EV in R, profit factor, and a
rolling 25-trade profit-factor warning from a trades CSV.

Expected columns (case-insensitive; extras are ignored):

  r          Required. The trade's R multiple after costs. Also accepts
             net_r, R, pnl_r. A win is R > 0; a loss is R < 0; a scratch
             (R == 0) counts in the sample but in neither win nor loss
             averages.
  status     Optional. If present, only rows whose status starts with
             "closed" (case-insensitive) are used, unless --all-rows.
  theory     Optional. Used with --by-theory.
  market     Optional. Used with --by-theory.
  trade_id   Optional. Printed in the trade list if --list is set.

The early-warning rule used in the lab: after every closed trade, once
at least 25 closed trades exist in that sample, flag a rolling 25-trade
profit factor below 1.15.

Example files:

  scripts/examples/trades_lab_closed_2026-12-05.csv
      The lab's seven real closed trades as of 5 December 2026.
  scripts/examples/trades_synthetic_demo.csv
      SYNTHETIC data (clearly labeled) so the rolling 25-trade warning
      has enough rows to demonstrate. Not lab results.
"""

from __future__ import annotations

import argparse
import csv
import sys
from collections import defaultdict
from pathlib import Path


WARN_WINDOW = 25
WARN_PF_BELOW = 1.15


def _norm(name: str) -> str:
    return "".join(ch for ch in name.strip().lstrip("\ufeff").lower() if ch.isalnum() or ch == "_")


def _find_col(header_map: dict[str, str], *candidates: str) -> str | None:
    for c in candidates:
        key = _norm(c)
        if key in header_map:
            return header_map[key]
    return None


def _parse_float(value: str) -> float | None:
    value = (value or "").strip().replace(",", "")
    if value == "" or value == "-":
        return None
    return float(value)


def load_trades(path: Path, all_rows: bool) -> list[dict]:
    with path.open(newline="", encoding="utf-8-sig") as fh:
        filtered = (line for line in fh if line.lstrip() and not line.lstrip().startswith("#"))
        reader = csv.DictReader(filtered)
        if not reader.fieldnames:
            raise SystemExit(f"no header row in {path}")
        header_map = {_norm(h): h for h in reader.fieldnames}
        rcol = _find_col(header_map, "r", "net_r", "pnl_r", "r_multiple")
        scol = _find_col(header_map, "status")
        tcol = _find_col(header_map, "theory", "tag", "theory_tag")
        mcol = _find_col(header_map, "market")
        idcol = _find_col(header_map, "trade_id", "id", "trade")
        if not rcol:
            raise SystemExit("could not find an R column (tried r, net_r, pnl_r, r_multiple).")

        trades: list[dict] = []
        for i, raw in enumerate(reader, start=1):
            # skip comment-like rows or the sample's banner rows that
            # don't have an R
            status = (raw.get(scol, "") if scol else "").strip()
            if status.lower().startswith("#"):
                continue
            r = _parse_float(raw.get(rcol, ""))
            if r is None:
                continue
            if scol and status and not all_rows:
                if not status.lower().startswith("closed"):
                    continue
            theory = (raw.get(tcol, "") if tcol else "").strip() or "(untagged)"
            market = (raw.get(mcol, "") if mcol else "").strip() or ""
            trade_id = (raw.get(idcol, "") if idcol else "").strip() or str(i)
            trades.append(
                {
                    "id": trade_id,
                    "r": r,
                    "status": status or "Closed",
                    "theory": theory,
                    "market": market,
                }
            )
        return trades


def stats(rs: list[float]) -> dict:
    n = len(rs)
    wins = [x for x in rs if x > 0]
    losses = [x for x in rs if x < 0]
    scratches = [x for x in rs if x == 0]
    win_sum = sum(wins)
    loss_abs = abs(sum(losses))
    win_rate = (len(wins) / n) if n else 0.0
    avg_win = (win_sum / len(wins)) if wins else None
    avg_loss = (sum(losses) / len(losses)) if losses else None  # negative
    ev = (sum(rs) / n) if n else 0.0
    if loss_abs > 0:
        pf = win_sum / loss_abs
    elif win_sum > 0:
        pf = float("inf")
    else:
        pf = None
    return {
        "n": n,
        "wins": len(wins),
        "losses": len(losses),
        "scratches": len(scratches),
        "win_rate": win_rate,
        "avg_win": avg_win,
        "avg_loss": avg_loss,
        "ev": ev,
        "total_r": sum(rs),
        "pf": pf,
    }


def rolling_pf(rs: list[float], window: int = WARN_WINDOW) -> list[tuple[int, float | None]]:
    """Return (index_end, pf) for each end position where a full window exists.

    Index is 1-based (trade number at the end of the window).
    """
    out: list[tuple[int, float | None]] = []
    if len(rs) < window:
        return out
    for end in range(window, len(rs) + 1):
        sl = rs[end - window : end]
        s = stats(sl)
        out.append((end, s["pf"]))
    return out


def _fmt_r(x: float | None) -> str:
    if x is None:
        return "n/a"
    if x == float("inf"):
        return "inf"
    return f"{x:+.2f}R" if x < 0 or True else f"{x:.2f}"


def _fmt_pf(x: float | None) -> str:
    if x is None:
        return "n/a"
    if x == float("inf"):
        return "inf"
    return f"{x:.2f}"


def print_stats(label: str, rs: list[float]) -> None:
    s = stats(rs)
    print(label)
    print(f"  closed trades:     {s['n']}  (wins {s['wins']}, losses {s['losses']}, scratches {s['scratches']})")
    print(f"  win rate:          {s['win_rate'] * 100:.1f}%")
    print(f"  average win:       {_fmt_r(s['avg_win'])}")
    print(f"  average loss:      {_fmt_r(s['avg_loss'])}")
    print(f"  EV per trade:      {_fmt_r(s['ev'])}")
    print(f"  total R:           {_fmt_r(s['total_r'])}")
    print(f"  profit factor:     {_fmt_pf(s['pf'])}")

    rolled = rolling_pf(rs)
    if not rolled:
        print(f"  rolling {WARN_WINDOW}-trade PF: not enough trades (need {WARN_WINDOW})")
        return

    flags = [(i, pf) for i, pf in rolled if pf is not None and pf < WARN_PF_BELOW]
    last_i, last_pf = rolled[-1]
    print(f"  rolling {WARN_WINDOW}-trade PF at trade {last_i}: {_fmt_pf(last_pf)}")
    if flags:
        print(f"  WARNING: rolling {WARN_WINDOW}-trade PF fell below {WARN_PF_BELOW:g} at {len(flags)} window(s):")
        # show first, last, and any run starts to keep the output short
        shown = flags if len(flags) <= 8 else flags[:4] + flags[-4:]
        for i, pf in shown:
            print(f"    ending at trade {i}: PF {_fmt_pf(pf)}")
        if len(flags) > 8:
            print(f"    … {len(flags) - 8} more")
    else:
        print(f"  rolling {WARN_WINDOW}-trade PF stayed at or above {WARN_PF_BELOW:g}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    parser.add_argument("csv_path", type=Path, help="Path to a trades CSV")
    parser.add_argument("--all-rows", action="store_true", help="Use every row with an R, even if status is not Closed")
    parser.add_argument("--by-theory", action="store_true", help="Also print a block per theory(/market)")
    parser.add_argument("--list", action="store_true", dest="list_trades", help="Print each included trade")
    args = parser.parse_args(argv)

    if not args.csv_path.is_file():
        print(f"file not found: {args.csv_path}", file=sys.stderr)
        return 1

    trades = load_trades(args.csv_path, all_rows=args.all_rows)
    if not trades:
        print("No closed trades with an R value.")
        return 0

    if args.list_trades:
        print("Included trades")
        for t in trades:
            tag = t["theory"]
            if t["market"]:
                tag = f"{tag}/{t['market']}"
            print(f"  {t['id']:>6}  {tag:<28}  {t['r']:+.2f}R  {t['status']}")
        print()

    print_stats("All included trades", [t["r"] for t in trades])

    if args.by_theory:
        groups: dict[str, list[float]] = defaultdict(list)
        for t in trades:
            key = t["theory"]
            if t["market"]:
                key = f"{t['theory']}/{t['market']}"
            groups[key].append(t["r"])
        for key in sorted(groups):
            print()
            print_stats(key, groups[key])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
