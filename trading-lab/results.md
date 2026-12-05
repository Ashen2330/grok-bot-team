# Paper Trading Lab — results

**Paper trading only. Not financial advice.** Figures below are taken from the lab ledger. Nothing here is estimated or backfilled. Where a number was not in the ledger, it is marked unknown.

As-of date: **5 December 2026, 05:50 Taipei** (the last ledger snapshot used for this write-up). The lab opened on **24 November 2026**.

## Headline

| | |
|---|---|
| Closed paper trades | **7** (all Taiwan) |
| Sample target per theory | **50** closed trades |
| Wins / losses | **4 / 3** |
| Win rate | **57.1%** (4 of 7) |
| Sum of official R | **+3.93R** after costs |
| Average R per closed trade | **+0.56R** |
| Average winning R | **+1.51R** (n = 4) |
| Average losing R | **−0.70R** (n = 3) |
| Profit factor (sum of winning R ÷ abs. sum of losing R) | **2.87** |
| US closed trades | **0** |
| Theories retired | **0** |

The seven official R values sum to +3.93R. Team notes sometimes rounded this to +3.92R.

These seven trades are **not a verdict** on any theory. Five of them predate the tagged rulebook. The 50-trade sample has not been reached for any tag. Open positions can still move the score.

## Closed trades

R is the ledger's official R column: net P&L after costs, divided by that trade's 1R. Currency P&L is deliberately omitted.

| Closed | Market | Ticker | Fill | Exit | How it exited | Theory tag | R |
|---:|---|---|---|---|---|---|---:|
| 1 | TW | 2303 | 2026-11-25 | 2026-11-26 | stop | TW-legacy / TW | −0.66 |
| 2 | TW | 3231 | 2026-11-25 | 2026-11-26 | target | TW-legacy / TW | +1.90 |
| 3 | TW | 2891 | 2026-11-25 | 2026-11-26 | stop | TW-legacy / TW | −0.63 |
| 4 | TW | 0050 | 2026-11-25 | 2026-11-26 | target | TW-legacy / TW | +1.41 |
| 5 | TW | 2330 | 2026-11-25 | 2026-11-26 | target | TW-legacy / TW | +0.92 |
| 6 | TW | 3231 | 2026-12-01 | 2026-12-02 | stop | TW-B breakout / TW | −0.81 |
| 7 | TW | 2603 | 2026-12-02 | 2026-12-03 | target | TW-A pullback / TW | +1.80 |
| | | | | | | **Total** | **+3.93** |

The ledger also stores Gross R and Net R columns that do not always match this official R column (different risk or cost treatments on early trades). This table follows the official R column, which is the figure the team reports.

Per-tag closed counts are too small to score:

| Tag | Closed | Wins | Total R |
|---|---:|---:|---:|
| TW-legacy / TW | 5 | 3 | +2.94 |
| TW-B breakout / TW | 1 | 0 | −0.81 |
| TW-A pullback / TW | 1 | 1 | +1.80 |
| Every other tag, including all US tags | 0 | — | — |

Rolling 25-trade profit factor: **not computed** (only 7 closed trades; the warning needs 25).

## Open book (same snapshot)

| Book | Open | Pending | Not filled (cumulative, this snapshot) | Canceled (cumulative, this snapshot) | Closed |
|---|---:|---:|---:|---:|---:|
| Taiwan | 25 | 10 | 3 | 3 | 7 |
| US | 37 | 0 | 23 | 5 | 0 |

Pending Taiwan orders in this snapshot were set to expire on 7 December 2026. US "pending" day orders that expired unfilled are in the Not filled column.

A same-day 0050 mark used on the scoreboard that morning: **96.40** (4 December 2026 close). The lab versus 0050 comparison over a matched hold is **not restated here**; it was not exported as a single figure in the snapshot used for this file.

## What this does not include

- Any real-money account, fill, or P&L.
- Backtest or "estimated" win rates from research notes. Those are discussed, with caveats, in [rulebook.md](rulebook.md) and are not lab results.
- Per-theory scoreboards for T-D7, T-IBS, T-RSI2b, T-TOM (trend-filtered), T-SECTOP, T-IDIODIP, or T-HATR. Those rules were approved on 4–5 December 2026 to start taking signals from **7 December 2026**. As of this snapshot they had **zero closed lab trades**.
- Intraday marks after 5:50 on 5 December 2026. Later fills or exits are unknown in this file until the ledger is snapshotted again.

To recompute win rate, EV in R, profit factor, and the rolling 25-trade warning from a trades CSV, see [`scripts/ev_calc.py`](../scripts/ev_calc.py). The file [`scripts/examples/trades_lab_closed_2026-12-05.csv`](../scripts/examples/trades_lab_closed_2026-12-05.csv) is this same seven-trade set.
