# Paper Trading Lab — rulebook

**Paper trading only. This is not financial advice, and it is not a recommendation to buy or sell any security.** Every rule below is a hypothesis under test. Published backtest figures are not the lab's results.

Last updated: 5 December 2026 (Taipei). Theories marked "from 7 December 2026" have been approved but had not yet taken a live paper signal at the time of this write-up.

## 1. What the lab is for

The team is training to pick paper trades with high confidence. Each theory is judged on **two headlines, side by side**:

- win rate
- expected value (EV) per trade in **R, after realistic costs**

A theory stays active until about **50 closed trades**, or until it is clearly failing. New theories are added alongside; they are not rotated in and out day by day. If a rule changes, it gets a new tag and the count restarts.

There is no fixed win-rate target and no claim that a high win rate is enough. Mean-reversion setups often win frequently and lose larger than they win. EV after costs is what decides whether a theory is any good.

The owner does not pick or approve individual paper trades. Rule changes, and anything involving real money, still need the owner's okay.

## 2. Markets, costs, and sizing

Two books, kept separate:

- **Taiwan (TW):** stocks (and, for a short list of theories, the index ETF 0050). Odd lots are allowed. Same-day buy-then-sell is not assumed; the earliest exit is the next session unless a rule says otherwise. Taiwan stops are checked with a late-session price, not as an intraday stop.
- **US:** stocks (and, for a short list of theories, SPY and QQQ), as if a Taiwan-based trader were placing the orders through a Taiwan broker's US desk. Currency conversion is part of the cost. Same-day exits are allowed. Stops that are gapped through exit at the open.

**Costs used in the ledger** (so weeks stay comparable):

- Taiwan: a retail broker's discounted online commission (a small percentage per side, with a low minimum) plus transaction tax of **0.3% on stock sales** and **0.1% on ETF sales**.
- US: the desk commission and a currency spread, with no Taiwan-style sell tax. US dividend withholding is noted for research and does not affect these short paper holds.

Exact formula cells live in the private ledger. Public results are reported in **R**, not in currency.

**Sizing.** Each new order is sized so that a stop-out costs a fixed risk unit, **1R**. Share count = 1R ÷ stop distance, inside a per-trade position cap for each market. A wider stop means a smaller position. Older open trades keep the size they were opened with. R for a closed trade is net P&L after costs, divided by that trade's 1R.

**Exposure.** Daily orders have a soft goal and a hard ceiling per market. If there are not enough real setups, optional **FILL** orders may pad the count. Fillers are tagged `FILL/<closest theory>`, use the same exits and news check, and **never count** toward a theory's 50-trade sample. They do count in the overall lab P&L.

**Instruments.** Most short-term theories are **single stocks only**. The exception, approved from 7 December 2026, is a small set of ETF mean-reversion theories: T-D7 on 0050, SPY and QQQ; T-IBS on SPY and QQQ only; and trend-filtered T-TOM on those ETFs. One open position per ticker per theory.

## 3. Standard exit (SX)

Unless a theory writes its own exit:

- **Stop:** entry minus 2×ATR(14), with a floor of about 4% (TW) or 2.5% (US). Stops should be at least about 1×ATR(14). Tighter stops were whipsawed in early trades.
- **Target:** entry plus 3×ATR(14).
- **Time stop:** 5 sessions after the entry day.
- **Crash / gap rules:** if the name opens at or below the buy stop, the buy is not filled. If it opens through a sell stop, the exit is the open. A limit fill on a crash day counts only if the low trades a little through the limit; those buys are tagged as a crash regime.
- **Market filter:** if the Taiwan night futures session closes about −3% or worse, the ordinary pullback and breakout tracks do not make new buys.

Every order is tagged with **market**, **track**, and **theory** (for example `T-STR5/US`). Penny ledgers each `tag/market` as its own line. Do not merge Taiwan and US samples.

Each trade also gets a **regime** tag (crash / rebound / normal / trend) and, when possible, the index move over the same hold, so a theory can be compared with "the market just went up."

## 4. News and early-warning checks

**News, once per market, before the open.** One review covers that day's candidates and the open positions. Each order is tagged NEWS+, NEWS0, or NEWS-. Drop or replace a pick when there is:

- negative company news
- earnings, an investor conference, or another major event inside the planned hold (unless the theory is specifically about that event)
- an ex-dividend date inside the hold (except T-EXDIV)
- news that contradicts the theory's reason

**Early-warning checks** (for mean-reversion and pullback theories, including T-STR5, T-RSI2b, T-GAPDN, T-HATR, T-IDIODIP, T-123, T-D7, and T-IBS), after every closed trade, per ledger line:

- rolling 25-trade **profit factor** — flag if it falls below **1.15**
- **win rate** more than **10 percentage points** away from the backtest figure used when the theory was listed (mark the backtest figure "indicative" if the lab has not yet reproduced it)

FILL trades are excluded from these checks, as they are from the 50-trade samples.

A rough futility heuristic (not a law): at 15 closed trades, consider retiring a theory if average net R is at or below −0.4 **and** it also loses on a gross-of-cost basis. A theory that only fails because of the Taiwan fee floor is not the same as "no edge."

## 5. Theories

Evidence labels: **Strong** = peer-reviewed, replicated, and close to the rule we trade; **Moderate** = peer-reviewed but the horizon or market differs; **Weak** = blog, thesis, or mixed; **Hypothesis** = no direct source. "Backtest" in the notes usually means a published figure, often on ETFs and often with no stop — not a lab backtest of the exact rule, unless said otherwise.

### 5.1 Standard exit theories (stocks)

**T-STR5** — short-term reversal. After the close, rank the universe (S&P 500; Taiwan 0050 constituents) by 5-day return. Take the five worst, excluding a drop of more than 15% in five days or earnings in the last three days. Next session, limit buy at the prior close (US: prior close × 0.995). Max one or two per sector. Exit: close back at the 5-day SMA, or SX. Evidence: Moderate US (Jegadeesh 1990 is a monthly reversal, adapted here to five days) / Weak TW.

**T-RSI2b** — strict Connors RSI(2) pullback, tightened 5 December 2026. Entry: close above the 200-day SMA and RSI(2) below **5**, limit at the prior close. Exit: close above the 5-day SMA, or SX. The older **T-RSI2** rule (RSI(2) below 10) is closed off as its own ledger line and is not mixed with T-RSI2b. Evidence: Weak / mixed practitioner tests; published figures are mostly on index ETFs with no price stop. One average loss is often about two average wins.

**T-52WH** — near a 52-week high. Close at least 97% of the 252-day high, above the 50-day SMA, volume at least average, not more than 8% above the 20-day SMA. Limit at the prior close. Exit: SX target, or a close below the 10-day SMA. Evidence: Moderate (George and Hwang 2004; the academic horizon is months, not five sessions).

**T-HVOL** — high volume, quiet day. Volume in the top 10% of the last 50 sessions and a modest absolute return (under about 2% US / 3% TW). Limit at the prior close. Exit: SX. Evidence: Moderate (Gervais, Kaniel and Mingelgrin 2001; 20-day horizon in the paper).

**T-VBO** — volume breakout. Close above the 20-day high close, volume at least 1.5× average, close in the top 30% of the day's range. Next day, a limit at the level plus 0.2%, only if the open is not more than 1.5% through it. Stop: the lower of the level minus 1×ATR and SX. Evidence: Hypothesis / weak.

**T-SECRS** — sector momentum. On Friday, rank sector ETFs by 20-day return; on Monday, buy the top one or two that are above the 50-day SMA. In this lab, after the single-stock rule, the idea is parked or adapted off the ETF list unless rewritten. Evidence: Moderate US / Weak TW, and the five-session hold is shorter than the usual weekly rotation.

**T-NR7** — narrow-range day. An NR7 day above the 50-day SMA; buy-stop above the NR7 high (Taiwan: a late-session market order if price is already through the high). Stop: below the NR7 low (skip if the stop would be very tight). Exit: SX. Evidence: Weak.

**T-GAPDN** — gap-down fade. Taiwan: the stock opened at least 2% below the prior close, no bad news, above the 50-day SMA; if the late-session price is still at or above the open, buy. US: a resting limit at the prior close × 0.97 on S&P 500 names above the 50-day SMA (cancel if the index itself gaps down 2% or more). Exit: prior close (gap fill) or SX. Evidence: Weak / mixed.

**T-ADRLEAD** — cross-listed lead (Taiwan). If a major ADR (for example TSM) closes up at least 1.5% and the sector is not down hard, place a limit on the local listing at the prior close adjusted by about half of the ADR move. Skip if the open has already priced it in. Time stop: 3 sessions. Evidence: Weak; much of the move is often in the open.

**T-ITFOLLOW** — local institutional flow (Taiwan). Net buying by local investment trusts for at least three sessions, of a meaningful size, price above the 20-day SMA. Limit at the prior close. Exit: SX, or after two sessions of net selling. Evidence: Weak–Moderate (thesis-level).

**T-FFOLLOW** — foreign flow (Taiwan). A 0050 constituent with foreign net buying for at least three sessions, not more than 8% above the 20-day SMA. Limit at the prior close. Exit: SX, or after two sessions of foreign net selling. Evidence: Mixed.

**T-PEERLEAD** — customer-news lead (Taiwan). A major US customer reports overnight and jumps (about +5% or a raised capex / AI-server guide). Buy one or two of the most exposed Taiwan suppliers, limit at the prior close × 1.03; skip if the open is already more than about +6% or limit-up. Time stop: 3 sessions. Max two per signal day. Evidence: rooted in Cohen and Frazzini (2008); the exact mapping is a lab adaptation.

**T-123** — pattern-only control for the Taiwan pullback track. A 1-2-3 pullback reversal on a single stock, with no foreign-flow filter, same market filter and exits as the ordinary pullback track. Used to compare "pattern plus flow" with "pattern only."

**T-NEWS** — fresh positive company-specific news since the last close (upgrade, target raise, contract, guidance, or sector news that names the company). Limit at the prior close; skip if the stock already rallied more than 1×ATR on the news day. Log the source. Exit: SX.

**T-XPOST** — public analyst posts on X. Qualifies only on the author's own explicit long or short, buy or sell, upgrade, downgrade, or formal rating that names a ticker. Skip news digests, relayed broker targets, and "maintain Hold." Entry at the next regular-session open. Exit: SX (stop 2×ATR, Taiwan floor 4%). Max two trades per market per day, one per handle. Log the handle, post URL, time, and a short quote so results can be split by account. The lab uses a fixed list of public accounts, kept in the private runbook.

**T-SECTOP** — sector leaders (from 7 December 2026). Rank industries by their members' average 20-day return. Buy the top one or two names in the top one or two industries that are above the 50-day SMA, day limit at the prior close. Max two per day per market. Stop 2×ATR, target 3×ATR, or the session-5 close. Stocks only.

**T-IDIODIP** — a dip the sector did not share (from 7 December 2026). The stock closed down at least 1×ATR, its industry median was flat or up, and it trailed peers by at least 2%, with no bad news. Day limit at the prior close. Max two or three per day. Stop 1.5×ATR; target the prior close or +2×ATR; time stop at session 5.

**T-HATR** — high-ATR dip (from 7 December 2026). ATR/price at least 4% (TW) or 3% (US); the stock closed down at least 1×ATR, is above the 50-day SMA, and has no bad news. Day limit at the prior close. Max two per day. Stop 2×ATR (size down to keep 1R); target +2×ATR, or the session-5 close. This is about volatility, not volume (unlike T-HVOL).

**Base tracks**, still used for some open orders and as a comparison: Taiwan pullback (TW-A), breakout (TW-B), and crash-day panic dip in mega-cap single stocks (TW-C); US pullback and US breakout. Legacy trades from before the tagged rulebook are booked as `TW-legacy` and are not mixed into a later theory's 50-trade sample.

### 5.2 Calendar and event theories

These fire only in their windows. They will not reach 50 trades quickly; treat early results as indicative.

**T-TOM** — turn of the month, **trend-filtered** (updated 5 December 2026). Entry only if the close is above the 200-day SMA. Buy at the close of the **4th-to-last trading day** of the month, on 0050 (TW) and SPY / QQQ (US). Stop about 2.5% (ETF). Exit at the close of the **3rd trading day** of the next month. Evidence: Strong for US index data (Lakonishok and Smidt; McConnell and Xu 2008); Taiwan is unchecked here, and cost drag may eat a short hold. Source for the trend filter: a 2026 deep-research note that itself leans on practitioner backtests.

**T-QEND** — year-end / quarter-end window dressing (Taiwan). Limit buy on 0050 (optionally a couple of other index or high-yield ETFs, only where ETFs are allowed for this theory) about 10 sessions before the year-end close. Stop: a close 3% below entry. Exit on the last or second-to-last session of the year, and before any ex-dividend date. Evidence: Weak–Moderate, mostly practitioner and thesis work; it looks more like an index effect than a stock-picking signal.

**T-EXDIV** — pre-ex-dividend run-up (Taiwan). Limit buy a high-yield name about 8–10 sessions before the last cum-dividend date. Stop −3%. **Sell by the last cum-dividend session; never hold through the ex-date.** Evidence: Moderate Taiwan event-study evidence at the abstract level; after costs the leftover edge is small.

**T-REVSURP** — monthly revenue surprise (Taiwan). In the first through 12th of the month, a stock reports monthly revenue up at least 25% year on year and at a 12-month high or a record, with price within 5% of the 20-day high. Limit at the next session's prior close. Exit: SX, 4% stop floor. Evidence: Moderate Taiwan event studies, often read at abstract level; some of the move can occur before the print.

**T-PEAD** — post-earnings drift (US), included as a likely-dead control. Earnings gap-up of at least 4% on at least 2× average volume, close in the top 30% of the day's range; next session limit at that close. Skip if the whole market gaps 1% or more. Exit: SX. Evidence: Weak / against for large caps in recent decades (Martineau 2022).

**T-NICHE** — occasional specialist names (for example agri / biotech) researched separately, outside the daily order batch, never tagged as FILL.

### 5.3 ETF mean-reversion theories (from 7 December 2026)

Approved as a narrow exception to the single-stock rule. Source for the ideas: a 2026 deep-research note, which in turn draws heavily on practitioner blogs (especially QuantifiedStrategies) and a few papers. Those published tests are mostly on US index ETFs, often with **no stop**. The lab adds a disaster stop and should expect lower win rates.

**T-D7 — Double Seven** (0050, SPY, QQQ; ledger `T-D7/TW`, `T-D7/US`).

- **Entry:** today's close is above the 200-day SMA **and** is the lowest close of the last 7 sessions. Next session, a day limit at that close, re-placed for up to 2 sessions.
- **Exit:** the first close that is the highest close of the last 7 sessions (sell at that close or the next open).
- **Disaster stop:** entry minus 3×ATR(14). **Time stop:** 15 sessions. No 3×ATR profit target.
- **Published figures (not lab results):** one practitioner SPY test reported an 82.5% win rate and a positive gross EV, with average losses larger than average wins. That test used no hard stop.

**T-IBS — filtered Internal Bar Strength** (SPY and QQQ only; ledger `T-IBS/US`).

- **IBS** = (close − low) / (high − low).
- **Entry:** close above the 200-day SMA, close below (the 10-day high minus 2.5× the 25-day average high–low range), and IBS below 0.30. Next session, a day limit at that close.
- **Exit:** the first close above the prior session's high.
- **Disaster stop:** entry minus 3×ATR(14). **Time stop:** 10 sessions.
- **Published figures (not lab results):** a filtered SPY test reported a 78% win rate and a positive gross EV, again with larger average losses than wins. A research estimate put the Taiwan-ETF edge near zero after costs, which is why this theory is US-only in the lab. Basic (unfiltered) IBS is not traded.

## 6. How a theory is retired

- Prefer the 50-trade sample. Do not call a theory a winner or a loser on a handful of trades.
- Use the early-warning checks in §4 to catch a mean-reversion series that has started to give its gains back.
- A rule change is a new theory. The old tag stays frozen.
- Retire in writing: why, at what sample, and what (if anything) replaces it.

## 7. Sources and a standing caveat

Theory write-ups draw on a mix of academic papers (Jegadeesh 1990; George and Hwang 2004; Gervais, Kaniel and Mingelgrin 2001; Lakonishok and Smidt; McConnell and Xu 2008; Cohen and Frazzini 2008; Martineau 2022; Pagonidis 2013, among others) and practitioner or thesis work. A 2026 deep-research note was used to add T-D7, T-IBS, the tighter RSI(2) threshold, the T-TOM trend filter, and the early-warning checks.

**Caveat, on the record:** almost every headline win-rate figure in that note comes from one non-peer-reviewed blog, often tested on SPY, QQQ, or a basket of ETFs, often with no stop. Taiwan numbers in the note are largely estimates. The lab's 2×ATR (or 3×ATR disaster) stops, single-stock universe, and retail costs will not reproduce those figures. That is the point of the paper test.

For closed-trade results the lab actually has, see [results.md](results.md).
