# ace-local

Local multi-strategy ICT/order-flow algorithmic trading system.
Built by Ace. Self-hosted, owns every component.

---

## What This Is

A disciplined, locally-run trading system that:

- Receives TradingView Pine alerts via webhook
- Routes signals through 5 validation agents (Scout, Warden, Coach, Oracle, Chronicler)
- Runs a decision engine (Ace) with per-strategy risk budgets
- Executes on Tradovate Demo (paper) via real broker API
- Persists everything to SQLite tagged by strategy
- Validates all strategies with strict walk-forward backtesting before enabling live

**This system is designed to find measurable edge — not to assume it exists.**

---

## Tech Stack


| Layer                  | Tool                   |
| ---------------------- | ---------------------- |
| Signal generation      | TradingView Pine v5    |
| Webhook ingress        | FastAPI + Pydantic     |
| Agents + orchestration | Python asyncio + Redis |
| Decision engine        | Custom Python (Ace)    |
| Backtesting            | backtesting.py         |
| Persistence            | SQLite                 |
| Execution              | Tradovate Demo API     |
| Tunnel                 | cloudflared            |


---

## Strategies


| ID  | Name                                 | Timeframe |
| --- | ------------------------------------ | --------- |
| A   | NY AM Killzone FVG + Liquidity Sweep | 5m / 1m   |
| B   | PO3 Daily Bias                       | 5m        |
| C   | Order Block + Breaker Mitigation     | 5m        |
| D   | CVD Divergence + Liquidity           | 5m        |
| E   | Volume Profile + ICT Hybrid          | 5m        |


All strategies are **disabled by default** until they pass the Phase 2 validation gate.

---

## Setup

### 1. Clone and install

```powershell
git clone https://github.com/YOUR-USERNAME/ace-local.git
cd ace-local
python -m venv .venv
.venv\Scripts\activate
pip install -e ".[data-yfinance,data-ibkr,notebook,test,dev]"
```

### 2. Configure

```powershell
copy .env.example .env
# Edit .env: set DATA_SOURCE=yfinance (free) or ibkr (real CME data)
```

### 3. Pull data

```powershell
# Tier 1: yfinance (last ~60 days, smoke test only)
python scripts/load_data.py --instrument MNQ --start 2025-03-01 --end 2025-04-27 --timeframe 5m --source yfinance

# Tier 2: IBKR (real CME data, requires TWS/Gateway running)
python scripts/load_data.py --instrument MNQ --start 2023-01-01 --end 2024-12-31 --timeframe 5m --source ibkr
```

### 4. Seal OOS

```powershell
python scripts/seal_oos.py --instrument MNQ --timeframe 5m --oos-months 6
```

### 5. Validate data

```powershell
python scripts/inspect_data.py
```

Manually verify 10 random days against TradingView. 8/10 must match to proceed.

---

## Validation Gate (Phase 2)

Before any strategy goes live it must pass **all** of the following on out-of-sample data:


| Metric                      | Threshold |
| --------------------------- | --------- |
| Annualized Sharpe           | >= 1.0    |
| Profit Factor               | >= 1.30   |
| OOS trades                  | >= 100    |
| Max Drawdown                | <= 15%    |
| Deflated Sharpe Probability | >= 0.95   |


See `[CURVE_FITTING_COMMITMENT.md](./CURVE_FITTING_COMMITMENT.md)` for the full rules.

---

## Data Sources


| Source         | Cost | Quality               | Use                 |
| -------------- | ---- | --------------------- | ------------------- |
| yfinance       | Free | Low (gaps, 60d limit) | Pipeline smoke test |
| IBKR paper API | Free | Good (real CME data)  | Real backtest       |
| Databento      | Paid | Excellent             | Future upgrade      |


---

## Important Notes

- yfinance data has known gaps and missing overnight bars. Do not trust backtest results from it.
- Back-adjusted continuous prices are synthetic for older history. The `raw_close` column preserves unadjusted values.
- Apex constraint values in `config/apex.yaml` are placeholders. Verify against your specific account before live wiring.
- All strategies are disabled by default. Enable only after passing the gate.

---

## Build Timeline


| Week  | Focus                             | Gate                                  |
| ----- | --------------------------------- | ------------------------------------- |
| 1     | Data pipeline + repo skeleton     | Clean 10-day chart verify             |
| 2     | Backtester core + Strategy ABC    | One mock strategy runs end-to-end     |
| 3–4   | All 5 strategies in Python + Pine | All 5 run on in-sample without errors |
| 5     | Phase 2 validation                | At least 1 strategy clears thresholds |
| 6     | Pine scripts + TV alerts          | Live alerts received                  |
| 7–8   | FastAPI ingress + agents          | Signal flows through to decision      |
| 9     | Ace + Chronicler                  | Full pipeline in dry-run              |
| 10    | Tradovate execution adapter       | Demo orders fill                      |
| 11–12 | Drift monitor + paper soak        | 2 weeks unattended, clean logs        |


---

*Built by Bryan. Designed for measurable edge, not hopeful guessing.*