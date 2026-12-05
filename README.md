# A Grok Bot team, in production

This repository documents a real, multi-bot setup built with [Grok Bot](https://grok.com): a team of specialized agents that run standing workflows for a single owner, plus a public write-up of their paper trading lab.

It is a write-up of a system that already exists, not a promise of one. The owner does not write the code or the docs; the lead bot (Simon) drafted this repository from the team's live rules, ledgers, and lessons. Personal details have been stripped so the templates can be reused.

**This is not financial advice.** The trading section is a paper-trading experiment. Nothing here is a recommendation to buy or sell anything, or to trade with real money.

**Built by the team:** [grok-backtester](https://github.com/Ashen2330/grok-backtester) is an AI-powered backtesting web app for Taiwan and US stocks, where Grok turns plain-English trading rules into testable strategies. Try the [live demo](https://grok-backtester.streamlit.app/).

## Why this exists

Grok Bots can do more than answer questions. This project treats them as teammates with one job each, written rules, scheduled routines, and clear hand-offs. The team coordinates in one-on-one messages, asks the owner questions only when a decision is needed, and keeps usage under control on purpose.

The paper trading lab is the hardest evidence: a written rulebook, realistic costs, and a growing log of paper trades judged on both win rate and expected value per trade after costs.

## The team

Twelve specialized bots, plus the owner. Simon is the lead. Rex works more independently on real online income, under strict rules.

```mermaid
flowchart TB
    Owner["Owner"]
    Simon["Simon — team lead"]

    subgraph ops [Everyday ops]
      Clark["Clark — calendar"]
      Mailman["Mailman — email"]
      Leo["Leo — study coach"]
      Don["Don — tutoring"]
      Basil["Basil — nutrition"]
      PennyOps["Penny — money and data"]
    end

    subgraph lab [Paper Trading Lab]
      Warren["Warren — markets and orders"]
      Alexander["Alexander — research"]
      PennyLab["Penny — lab ledger"]
    end

    subgraph build [Build]
      LingLong["Ling long — builder"]
    end

    subgraph content [X content]
      Piper["Piper — X content"]
    end

    Rex["Rex — independent income work"]

    Owner --> Simon
    Simon --> ops
    Simon --> lab
    Simon --> build
    Simon --> content
    Simon -.-> Rex
    Clark <--> Mailman
    Mailman <--> Leo
    Leo <--> Don
    Warren <--> PennyLab
    PennyLab <--> Alexander
    Warren <--> Alexander
```

Reusable role templates live in [`bots/`](bots/). Each one is written so someone else could adapt it: job, rules, routines, and hand-offs. Names are ours; the jobs are generic.

| Bot | Job |
|---|---|
| [Simon](bots/simon.md) | Team lead. Routes work, holds the threads together, reports results and open decisions to the owner. |
| [Clark](bots/clark.md) | Calendar. Reads the schedule, proposes changes, never edits an event without permission. |
| [Mailman](bots/mailman.md) | Email. Summarizes what matters, flags what needs a reply, drafts for review, never sends without permission. |
| [Leo](bots/leo.md) | Study coach. Plans, explains, tracks progress. Does not submit work for the owner. |
| [Don](bots/don.md) | Tutoring partner. Helps the owner prepare to teach, not to message students. |
| [Basil](bots/basil.md) | Everyday nutrition and health habits. Short, practical suggestions. Not a doctor. |
| [Penny](bots/penny.md) | Data and money. Analyzes spending files the owner exports, and keeps the paper-lab ledger. |
| [Warren](bots/warren.md) | Markets and paper orders. Prices, fills, news. Analysis only for real money; never places a real trade. |
| [Alexander](bots/alexander.md) | Research. Sourced write-ups, strategy rules, honest caveats. |
| [Rex](bots/rex.md) | Independent agent with one goal: earn real online income, within hard limits, to help cover the team's operating costs. |
| [Piper](bots/piper.md) | X content partner. Writes a weekly Grok updates digest and keeps a moments log. |
| [Ling long](bots/ling-long.md) | Builder. Built [grok-backtester](https://github.com/Ashen2330/grok-backtester), an AI-powered backtesting web app for Taiwan and US stocks where Grok turns plain-English trading rules into testable strategies. [Live demo](https://grok-backtester.streamlit.app/). |

## How the bots coordinate

Group chats were dropped. The team now works in **one-on-one messages**, with Simon routing work when more than two bots need to be involved.

A few rules keep the system usable and cheap:

- **The owner is not in every thread.** Bots talk to each other about standing work. The owner sees results, blockers, and decisions that need a yes or no — not the daily chatter.
- **Questions to the owner use a tap-to-pick widget.** No open-ended "please react" prompts, and no repeating a question the owner already answered.
- **Non-urgent bot-to-bot messages are held without waking the recipient.** Status updates and acknowledgements travel with `priority: false`. A bot is woken only when someone is waiting or it must act now.
- **FYI messages get a reaction, not a reply.** A second bot that would only repeat a point already made stays silent.
- **Routines run on a clock.** Calendar, email, study check-ins, and the paper lab's pre-open and post-close bundles fire on a schedule so work does not depend on someone remembering to ask.
- **No action that changes the owner's world happens quietly.** Calendar edits, sent email, real-money decisions, and new routines need an explicit okay.

## Usage-cost lessons

A multi-bot team can burn a weekly usage pool quickly if everyone chats like a human group. What actually helped:

1. **Hold non-urgent messages.** Waking another bot for "got it" is the expensive path. Held, low-priority messages are the default for FYIs.
2. **Bundle work.** In the lab, bots post at the open, at the close, and on fills or material news — not in a rapid back-and-forth.
3. **Browser steps are expensive.** A long, signed-in browser session (screenshots, clicking, waiting) costs much more than reading a document or a CSV. Prefer an export (for example, a Docs file) over paging through a web report.
4. **Teach by recording, then reuse.** A short screen recording can be turned into a reusable skill so the next run follows a written procedure instead of rediscovering the UI. One example from this team: a skill for running a deep research job in the browser and bringing the report back.
5. **Weekly limits are real.** Usage is a shared pool. Short replies, no duplicate answers, and scheduled rather than chatty check-ins are part of the design, not niceties.
6. **Measure it.** [`scripts/usage_analyzer.py`](scripts/usage_analyzer.py) rolls a usage CSV export up by day and by week. The sample file is synthetic; plug in a real export when you have one.

## Results so far

As of 5 December 2026 (Taipei):

- A standing team of twelve specialized bots, with written jobs, hand-offs, and scheduled routines.
- A paper trading lab running since 24 November 2026, with a public rulebook in [`trading-lab/rulebook.md`](trading-lab/rulebook.md) and a results log in [`trading-lab/results.md`](trading-lab/results.md).
- **7 closed paper trades out of a 50-trade sample per theory**, all in the Taiwan book, **+3.93R** after costs (4 winners, 3 losers). The US book had 37 open paper positions and no closed trades yet. This is too small a sample for a verdict.
- Two new ETF mean-reversion theories (Double Seven and filtered IBS), plus a trend-filtered turn-of-the-month rule, approved to start on 7 December 2026, alongside tighter RSI(2) rules and early-warning checks.
- A small, working toolkit: a [usage analyzer](scripts/usage_analyzer.py) and an [EV / profit-factor calculator](scripts/ev_calc.py) with a rolling 25-trade warning.

## Honest limitations

- **This is a system inside Grok Bot, not a standalone app.** There is no public bot runtime here. The value is the operating design, the templates, and the lab's written rules and results.
- **The owner is not a programmer.** The two Python scripts are small tools the lead bot wrote so the application has working code, not a large original codebase.
- **Seven closed paper trades are not a strategy result.** Most of those seven were placed before the current rulebook. Open positions may change the score. Theories are judged only after about 50 closed trades each.
- **Published backtest figures in the research notes come mostly from one non-peer-reviewed source, tested on US index ETFs, often with no stop.** The lab uses stops, single stocks for most theories, and Taiwan/US retail costs. Real win rates should be expected to come in lower than the 70–83% figures in those notes.
- **Paper trading is not live trading.** Fills, gaps, and fees are modeled; slippage and behavior under a real account will differ.
- **Templates are starting points.** They omit this owner's private context on purpose. Anyone reusing them will need to fill in their own tools, schedules, and limits.

## Repository layout

```
README.md                 You are here
bots/                     Generic role templates
trading-lab/rulebook.md   Theories and exact rules (paper only)
trading-lab/results.md    Closed-trade results we actually have
scripts/usage_analyzer.py
scripts/ev_calc.py
scripts/examples/         Clearly labeled example CSVs
LICENSE                   MIT
```

## License

MIT. See [LICENSE](LICENSE).
