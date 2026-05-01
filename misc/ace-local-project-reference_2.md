# Ace Local — Multi-Strategy ICT/Order-Flow Trading System

**Project reference document. Captures the full design, plan, and Week 1 code for the local self-hosted trading system inspired by Bucko's architecture, rebranded as "Ace."**

Built by: Ace
Status: Week 1 of 12-week build plan
Last updated: April 28, 2026

---

## Table of Contents

1. [Honest framing — what this system can and cannot do](#honest-framing)
2. [Project objective](#project-objective)
3. [On the ICT methodology PDFs (Luc Tran material)](#on-the-ict-methodology-pdfs)
4. [Phase 1 — Architecture & Build Plan](#phase-1)
5. [Phase 2 — Strategy Comparison Framework (overview)](#phase-2-overview)
6. [Phase 3 — Full Codebase Architecture (overview)](#phase-3-overview)
7. [Curve-Fitting Prevention Commitment](#curve-fitting-commitment)
8. [Week 1 Build — Data Pipeline + Repo Skeleton](#week-1-build)
9. [Week 1 Action Plan](#week-1-action-plan)
10. [Open questions and flags](#open-questions)

---

<a name="honest-framing"></a>
## 1. Honest framing — what this system can and cannot do

Most retail algorithmic systems lose money. ICT methodology in particular has a serious problem: it's *narrative-rich and rule-poor*. Discretionary ICT traders mentally select which FVGs/OBs/sweeps "counted" after the fact, which inflates perceived edge enormously. When you mechanize it, that selection bias disappears — and so does much of the apparent edge.

**Expect 2–3 of the 5 strategies to fail out-of-sample testing.** That's not a bug; it's the gate doing its job. Kill the strategy, don't fight the data.

This system is designed for **measurable edge and survivability**, not profit. Profitability is an empirical question the system is built to answer honestly — including answering "no, none of these work."

---

<a name="project-objective"></a>
## 2. Project objective

Design and deliver a local, self-hosted system inspired by Bucko's architecture that runs MULTIPLE strategies in parallel, validates each independently, and routes only the survivors into production. The system:

1. Implements a **Strategy Comparison Framework** as the Phase 2 deliverable, testing 5 strategies on identical data, identical risk parameters, and identical evaluation metrics:

   - **Strategy A** — ICT NY AM Killzone FVG + Liquidity Sweep
   - **Strategy B** — PO3 (Power of Three) Daily Bias
   - **Strategy C** — Order Block + Breaker Block Mitigation
   - **Strategy D** — Order Flow Confluence (CVD Divergence + Liquidity)
   - **Strategy E** — Volume Profile + ICT Hybrid

2. Routes signals from surviving strategies through a multi-agent layer:
   - **SCOUT** — grades incoming signals (A+ → F)
   - **WARDEN** — enforces Apex prop-firm rules (hard veto)
   - **COACH** — detects revenge-trade / tilt / overtrading patterns
   - **ORACLE** — macro/news context (DXY, VIX, econ calendar)
   - **CHRONICLER** — persists every signal, decision, fill

3. Feeds agent outputs to a **Monko decision engine** with per-strategy budgets, instrument allowlist, and live-vs-backtest drift detection.

4. Executes approved trades against **Tradovate Demo** (real broker API on demo accounts; TradingView paper trading has no public order API).

5. Loops fills back to Chronicler tagged by strategy, for continuous per-strategy live-vs-backtest comparison.

**Non-negotiables:**
- No black box. Every component owned and understood.
- Every strategy independently testable, toggleable, evaluated.
- Real edge validation before any live wiring.
- Strict in-sample / out-of-sample separation.
- Apex constraint compliance (consistency rule, trailing drawdown).

---

<a name="on-the-ict-methodology-pdfs"></a>
## 3. On the ICT methodology PDFs (Luc Tran material)

The PDFs reviewed (Power_of_3, MMXM, OHLC_and_OLHC, PD_Arrays, Standard_Deviations) are standard ICT methodology repackaged. None of these concepts originated with Luc Tran — they come from Michael J. Huddleston (ICT).

### What holds up

- **OHLC/OLHC candle anatomy** — true statement about how candles form
- **FVGs (3-candle imbalances)** — objectively definable on every chart
- **Order blocks and breakers** — definable IF you commit to a strict rule (last opposing candle before displacement causing market structure shift)
- **Liquidity sweeps at session highs/lows** — real, observable phenomenon with academic literature on stop-hunting around session boundaries

### Where to push back

**1. The "-2/-2.5 retrace, -4/-4.5 reversal" STDV claim is the weakest part of the entire body of material.** It's a Fibonacci extension tool with custom levels. The claim that price specifically reacts at those numbers has no microstructure mechanism behind it. The PDF examples are textbook **selection bias** — every example shown is clean. You're not seeing the dozens of charts where price hit -2.5 and kept going, or reversed at -3, or never reached the manipulation extreme.

**2. PO3 is partially tautological.** "Everything in the charts is a PO3" is the tell. Any candle, on any timeframe, can be retroactively segmented into accumulation/manipulation/distribution. The question isn't "did PO3 happen?" — it always did, in hindsight. The question is "can you identify the manipulation phase *while it's happening*?"

**3. "Smart money" / "the algorithm" framing is unfalsifiable.** When the PDF says "the algorithm ensures price reaches old highs/lows or imbalances" — there's no test that could disprove it. Price reaches *something* eventually.

**4. The MMXM "switch" at -4/-4.5 stacks two unfalsifiable concepts.**

### On the "$20k/month payouts" claim

Five things to know about Apex prop firm payouts:

1. Apex PA accounts cap at $25k per month per account. $20k/month is either multiple PA accounts (Apex allows up to 20 per person), or a rounded number, or both.
2. Apex's "consistency rule" — no single day exceeding 30% of total profit at payout time — means headline payout numbers say very little about actual per-trade edge.
3. Survivorship bias is enormous. The sustained-payout rate from evaluation traders is in the low single digits.
4. **Discretionary ICT performance does not transfer to systematic/algorithmic trading.** A discretionary trader's edge — if it exists — comes from real-time pattern recognition, contextual judgment, sizing intuition. When mechanized, you lose 80% of what was generating the edge.
5. Without sequential, signed Apex payout statements over 6+ months, the claim is unverifiable. Even verified single-month results aren't evidence of edge.

**This doesn't mean Luc Tran is lying. It means: for your purposes as a builder, the $20k/month doesn't tell you anything actionable about whether the strategies work.** What would tell you that is properly walk-forward backtested results across 2-3 years and multiple regimes.

### Concrete adjustments to the build

1. **Add a 6th strategy that tests the STDV claim directly** — compute the -2/-2.5 and -4/-4.5 levels mechanically; check empirically if price reverses there above chance.
2. **Sharpen the OB definition with the CISD rule** from the PD Arrays PDF — "last opposing candle before a CISD" is more objective than "last opposing candle before displacement."
3. **Add an iFVG variant to Strategy A** — testable. "FVG mitigation entry" vs "iFVG retest entry after violation."

---

<a name="phase-1"></a>
## 4. Phase 1 — Architecture & Build Plan

### Key design decisions

- **Custom asyncio over LangGraph** — simpler for 5 deterministic agents
- **Redis pub/sub over in-process events** — agents as separate processes, survive restarts
- **SQLite over Postgres** — single-user, zero-ops
- **`backtesting.py` over vectorbt** — event-driven handles path-dependent ICT logic cleanly
- **Tradovate Demo over TradingView Paper** — TV paper has no public order API; Tradovate has REST/WS on demo
- **Pine for signal generation, Python for everything else** — Pine for chart-quality data, Python for orchestration

### System diagram

```
                          ┌─────────────────────────────────────────┐
                          │  TradingView (5 Pine scripts, one/strat) │
                          │  Each emits JSON webhook on alert        │
                          └──────────────┬──────────────────────────┘
                                         │ HTTPS POST (cloudflared)
                                         ▼
                          ┌─────────────────────────────────────────┐
                          │  FastAPI Ingress (port 8000)             │
                          │  HMAC verify, parse, validate, route by  │
                          │  strategy_id, publish to Redis           │
                          └──────────────┬──────────────────────────┘
                                         │ Redis: signals.raw
                                         ▼
                          ┌─────────────────────────────────────────┐
                          │  Agent Bus (asyncio orchestrator)        │
                          │  SCOUT • WARDEN • COACH • ORACLE         │
                          └──────────────┬──────────────────────────┘
                                         │ Redis: signals.briefed
                                         ▼
                          ┌─────────────────────────────────────────┐
                          │  MONKO Decision Engine                   │
                          │  Per-strategy budget, allowlist,         │
                          │  drift detection, decision + rationale   │
                          └──────────────┬──────────────────────────┘
                                         │ if TAKE
                                         ▼
                          ┌─────────────────────────────────────────┐
                          │  Execution Adapter (Tradovate Demo)      │
                          └──────────────┬──────────────────────────┘
                                         │ Fills via WS
                                         ▼
                          ┌─────────────────────────────────────────┐
                          │  CHRONICLER → SQLite (strategy-tagged)   │
                          └─────────────────────────────────────────┘
                                         │
                                         ▼
                          ┌─────────────────────────────────────────┐
                          │  Drift Monitor (cron)                    │
                          │  Live PF/Sharpe vs backtest expectancy   │
                          │  → auto-disable on drift                 │
                          └─────────────────────────────────────────┘
```

### Tech stack

| Component | Tech | Rationale |
|---|---|---|
| Ingress | FastAPI + Pydantic | Async, type-safe, fastest webhook framework |
| Tunnel | cloudflared | More stable than ngrok free tier |
| Agent bus | asyncio + Redis pub/sub | Concurrent agents, loose coupling |
| Persistence | SQLite via SQLModel | Zero-ops, single-user |
| Backtester | `backtesting.py` | Event-driven for path-dependent ICT |
| Execution | Tradovate REST/WS | Real broker API, demo and live use same code |
| Drift monitor | APScheduler | Cron-style strategy auto-disable |

### 12-week build plan

| Week | Focus | Gate |
|---|---|---|
| 1 | Data + repo skeleton | Can load and query data cleanly |
| 2 | Backtester core (Strategy ABC, Apex constraints) | Mock strategy runs end-to-end |
| 3 | Strategy A + B implementation | Both run on in-sample without errors |
| 4 | Strategy C + D + E implementation | All 5 run on in-sample |
| 5 | **Phase 2 validation run** | **HARD GATE — at least one strategy clears thresholds** |
| 6 | Pine scripts for surviving strategies | Live alerts received in test endpoint |
| 7 | FastAPI ingress + agent bus | Signal flows through to dummy decision |
| 8 | Agents (Scout, Warden, Coach) | Agents block bad signals correctly |
| 9 | Oracle + Chronicler + Monko | Full decision pipeline in dry-run |
| 10 | Tradovate execution adapter | Demo orders fill, recorded with strategy_id |
| 11 | Drift monitor + dashboard | Drift triggers strategy disable |
| 12 | Paper soak test | 2 weeks unattended, no silent failures |

### Risk register

| Layer | Risk | Mitigation |
|---|---|---|
| Data | Bad ticks, gaps, contract roll discontinuities | Volume-crossover rolls, panama back-adjustment, gap handling |
| Pine | Repainting | `barstate.isconfirmed`, manual verification |
| Webhook | TV alert delay or drops | Stale-signal protection (>90s = reject) |
| Webhook | Spoofed POSTs | HMAC signature |
| Monko | Budget over-spend | Pessimistic reservation: decrement on TAKE, refund on rejection |
| Execution | Slippage worse than backtest | Backtest assumes 1-tick worse fills, live monitor on quality |
| Apex | Trailing DD breach during winning streak | Warden tracks running peak, halts at peak + buffer |
| Strategy | Curve-fit illusion | See curve-fitting commitment |
| System | Process crash mid-trade | Crash recovery: reconcile open positions from broker on startup |

### Apex constraints (placeholder values — verify against your account)

```python
@dataclass(frozen=True)
class ApexConstraints:
    starting_balance: float = 50_000.0
    trailing_threshold: float = 2_500.0
    safety_net: float = 52_600.0
    daily_loss_limit: float | None = None    # PA: no hard limit, has consistency rule
    consistency_pct: float = 0.30
    max_contracts: int = 10                  # MNQ; halve for ES; varies by balance
    min_qualifying_days: int = 8
    min_profit_per_qualifying_day: float = 50.0
    news_blackout_minutes_before: int = 2
    news_blackout_minutes_after: int = 2
    eod_flat_required: bool = True           # Flat by 4:59 PM ET
    forbidden_news_tier: tuple = ("FOMC", "CPI", "NFP", "PCE")
```

---

<a name="phase-2-overview"></a>
## 5. Phase 2 — Strategy Comparison Framework (overview)

### The 5 strategies — theory check

**Strategy A — NY AM Killzone FVG + Sweep.** *Theory:* Asia/London ranges accumulate retail stops; NY open sweeps them, displaces, leaves an FVG which gets mitigated. *Counterargument:* "Smart money" framing is unfalsifiable; mechanizing requires objective sweep definition.

**Strategy B — PO3 Daily Bias.** *Theory:* Daily candle has accumulation/manipulation/expansion phases. *Counterargument:* Partly tautological — any daily candle can be retroactively segmented. Mechanized version needs *a priori* HTF bias rule.

**Strategy C — OB + Breaker Mitigation.** *Theory:* Last opposing candle before displacement marks institutional order zone. *Counterargument:* OB definitions wildly inconsistent. Mitigation rate ~60-70% in any trending market simply because price oscillates.

**Strategy D — CVD Divergence + Liquidity.** *Theory:* Price makes new high but CVD doesn't = exhaustion at key level. *Counterargument:* CVD on futures is approximated from tick rule, not true delta. Noisy.

**Strategy E — VP + ICT Hybrid.** *Theory:* VPOC and value area edges are objective levels; combining with FVG/OB reduces false signals. *Counterargument:* Stacking systems with overlapping false-positive modes; correlation in errors reduces apparent benefit.

### Pass/Fail Criteria — THE GATE

Each strategy must clear ALL on out-of-sample data:

| Metric | Threshold |
|---|---|
| Walk-forward annualized Sharpe | ≥ 1.0 |
| Profit Factor | ≥ 1.30 |
| Trade count (OOS) | ≥ 100 |
| Max Drawdown | ≤ 15% of starting equity |
| Max DD Duration | ≤ 40 trading days |
| Deflated Sharpe Probability | ≥ 0.95 |
| Regime stability | OOS Sharpe ≥ 0.5 in BOTH trending and ranging splits |
| Worst rolling 60-day Sharpe | ≥ -1.0 |
| Apex compliance during full OOS | 100% |

**Hard gate.** Failing strategies are DISABLED. No "let me retune one parameter" — that's curve-fitting laundering.

**Realistic expectation: 0–2 of 5 will pass. If 3+ pass, suspect a methodology bug.**

---

<a name="phase-3-overview"></a>
## 6. Phase 3 — Full Codebase Architecture (overview)

### Repo structure (full project)

```
ace-local/
├── README.md
├── CURVE_FITTING_COMMITMENT.md
├── docker-compose.yml
├── .env.example
├── pyproject.toml
├── config/
│   ├── strategies.yaml          # per-strategy enable + budgets
│   ├── apex.yaml                # Apex constraints
│   └── instruments.yaml         # MNQ/MES/ES allowlist + sizing
├── pine/                        # Pine v5 scripts (Week 6)
├── backtester/                  # Phase 2 (Weeks 2-5)
│   ├── base.py                  # StrategyABC, RiskParams
│   ├── registry.py              # @register_strategy decorator
│   ├── walk_forward.py
│   ├── stats.py                 # DSR, bootstrap CI, t-tests
│   ├── regimes.py
│   └── strategies/
├── ace/                         # Main package
│   ├── data/
│   ├── db/
│   ├── instruments/
│   ├── utils/
│   ├── ingress.py               # FastAPI (Week 7)
│   ├── schemas.py               # Pydantic models
│   ├── orchestrator.py          # Asyncio agent runner
│   ├── agents/                  # Scout, Warden, Coach, Oracle, Chronicler
│   ├── monko/
│   │   ├── engine.py
│   │   ├── budget.py
│   │   └── drift.py
│   └── execution/
│       ├── tradovate.py
│       └── internal_paper.py
├── scripts/
├── notebooks/
└── tests/
```

### Key Pydantic schemas

```python
class Signal(BaseModel):
    """Inbound webhook payload from a Pine alert."""
    strategy_id: str = Field(..., pattern=r"^[A-E]_[a-z_]+$")
    version: str = "1.0"
    ts: datetime
    symbol: str
    timeframe: str
    direction: Direction
    entry: float
    stop: float
    tp1: float
    tp2: Optional[float] = None
    grade_hint: Grade = Grade.B
    structural_reasons: StructuralReasons
    hmac: str

class Decision(BaseModel):
    signal_id: str
    strategy_id: str
    action: Literal["take", "skip", "stand_down"]
    rationale: str
    contracts: int
    entry: float
    stop: float
    tp: float
    briefs: list[AgentBrief]
    decided_at: datetime
```

### Strategy plugin pattern

A new strategy is added by:
1. Creating a Pine script that emits standard webhook JSON with its `strategy_id`.
2. Subclassing `Strategy` and implementing `init`, `next`, `grade_signal`.
3. Registering via `@register_strategy("strategy_x")` decorator.
4. Adding `StrategyConfig` row to `config/strategies.yaml`.

**Zero changes to the core.** Scout discovers grading rubrics via the registry, Monko discovers budgets via config, Chronicler tags everything by `strategy_id`.

---

<a name="curve-fitting-commitment"></a>
## 7. Curve-Fitting Prevention Commitment

**Save the contents of this section as `CURVE_FITTING_COMMITMENT.md` in the repo root. Sign and commit before any strategy code is written.**

### The 8 rules

#### Rule 1 — Strict OOS Lock
The most recent **6 months** of data are sealed at project start. You will not view, plot, summarize, or run code on this data until all parameters are frozen.

```python
df = load_continuous(...)
cutoff = df.index[-1] - pd.DateOffset(months=6)
in_sample = df[df.index <= cutoff]
oos = df[df.index > cutoff]
oos.to_parquet("data/oos_SEALED.parquet")
del oos   # out of memory immediately
```

The seal breaks exactly once, on the day of final OOS evaluation.

#### Rule 2 — Bounded Parameter Search
Each strategy gets ≤ **4 free parameters**, each ≤ **5 values**. Max 5⁴ = 625 combinations per strategy. 5 strategies × 625 = 3,125 total search budget.

If you want "just one more parameter to handle the edge case" — no. The edge case is what tells you the strategy has limits.

#### Rule 3 — One Pass on OOS
After freezing parameters from in-sample, you run OOS **exactly once per strategy**. A failure is final. No "let me tweak the SL and retry" — that converts OOS into IS and contaminates everything.

Exception: a *bug* affecting all strategies equally allows a re-run. "I want different parameters" is not a bug.

#### Rule 4 — Walk-Forward, Not Single Split
Within in-sample: rolling windows. **6 months IS / 1 month intermediate-OOS, advance by 1 month.** Gives you ~12 evaluations instead of 1. A strategy whose intermediate-OOS Sharpe varies wildly across windows is unstable, regardless of average.

#### Rule 5 — Multi-Testing Correction
You're testing 5 strategies in parallel. Apply **deflated Sharpe ratio** (Bailey & López de Prado) to correct for the inflated apparent significance of "best of 5." A nominal Sharpe of 1.0 from your best of 5 is not the same as Sharpe 1.0 from a strategy tested in isolation.

#### Rule 6 — Reality-Check Tests
Before believing any "passing" result, run all three:

1. **Shuffled returns test** — shuffle MNQ returns to destroy time structure but preserve distribution. Strategy still passing? It's fitting noise. Kill it.
2. **Cross-instrument test** — same parameters on MES, NQ, ES. Should generalize to closely-related instruments. MNQ-only success = suspect overfitting.
3. **Unrelated instrument test** — run on Crude Oil (CL) or Gold (GC). Should fail cleanly. If it passes, the strategy detects noise patterns, not ICT structure.

#### Rule 7 — OOS Is Single-Use, Forever
After OOS evaluation, that 6-month period is **burned**. New development 3 months later cannot reuse the same window — you've seen it now and would unconsciously fit to it. New work requires new walk-forward windows on freshly accumulated data.

#### Rule 8 — No Look-Ahead, Verified
All indicators use `shift(1)` or strict bar-close confirmation. Code review every strategy specifically for:
- Using `df.iloc[i]` when you should use `df.iloc[i-1]`
- Daily highs/lows that include the current bar
- Pivot functions that look forward to confirm pivots (these MUST be lagged)

Runtime check: forward-walking and backward-walking simulations must produce identical signals. Mismatch = look-ahead bug.

### Signature block

```
I, Ace, on this date __________, commit to the 8 rules above for
Phase 2 strategy validation. I understand that breaking any rule
invalidates the gate, and that a strategy passing under broken rules
is more likely to lose money live than one that fails honestly.

Signed: Ace
Date: __________
```

**The single most important rule is #1.** The 6-month OOS lock is what separates real validation from theater.

**The single most likely failure mode is Rule #3.** In Week 5, you will see a strategy almost passing and want to adjust one parameter to push it over. That impulse kills retail algo systems. The commitment file is your future self's defense against present self's wishful thinking.

---

<a name="week-1-build"></a>
## 8. Week 1 Build — Data Pipeline + Repo Skeleton

### Data sources strategy (free-only)

| Source | What you actually get | Usable for? |
|---|---|---|
| `yfinance` 1m | Last ~30 days only. Gaps, missing overnight, bad Sunday opens | Pipeline smoke test |
| `yfinance` 5m | Last ~60 days only. Same quality issues | Pipeline smoke test |
| **IBKR API (paper, free)** | **Up to ~6 months of 1m, ~2 years of 5m** via TWS API. Real CME data | Real backtest |
| Polygon.io free tier | Equities only, no futures on free tier | No |
| Tradovate demo API | Real-time + ~30-90 days history | Live data later |
| Databento (paid, $30-100) | Gold standard | Future upgrade |

**Tier 1 (today):** yfinance for last ~60 days — pipeline smoke test
**Tier 2 (this week):** IBKR paper account, pull 6 months 1m and 2 years 5m via API — real backtest data

### Repo tree

```
ace-local/
├── README.md
├── CURVE_FITTING_COMMITMENT.md
├── pyproject.toml
├── .env.example
├── .gitignore
├── docker-compose.yml                   # (Phase 3)
│
├── config/
│   ├── instruments.yaml
│   ├── data_sources.yaml
│   ├── apex.yaml
│   └── strategies.yaml
│
├── data/                                # gitignored
│   ├── raw/
│   ├── continuous/
│   │   ├── MNQ_continuous_1m.parquet
│   │   └── MNQ_continuous_5m.parquet
│   ├── oos_SEALED.parquet               # DO NOT TOUCH until Week 5
│   └── ace.db
│
├── ace/                                 # main package
│   ├── __init__.py
│   ├── data/
│   │   ├── __init__.py
│   │   ├── base.py
│   │   ├── yfinance_source.py           # Tier 1
│   │   ├── ibkr_source.py               # Tier 2
│   │   ├── databento_source.py          # Stub
│   │   ├── continuous.py
│   │   ├── sessions.py
│   │   └── loader.py
│   ├── db/
│   │   ├── __init__.py
│   │   ├── schema.sql
│   │   └── repo.py
│   ├── instruments/
│   │   ├── __init__.py
│   │   └── specs.py
│   └── utils/
│       ├── __init__.py
│       ├── timeframes.py
│       └── logging.py
│
├── scripts/
│   ├── load_data.py
│   ├── inspect_data.py
│   ├── seal_oos.py
│   └── seed_db.py
│
├── notebooks/
│   └── 01_data_validation.ipynb
│
└── tests/
    ├── __init__.py
    ├── test_continuous.py
    ├── test_sessions.py
    └── fixtures/
```

### `pyproject.toml`

```toml
[project]
name = "ace-local"
version = "0.1.0"
description = "Local multi-strategy ICT/order-flow trading system"
authors = [{name = "Ace"}]
requires-python = ">=3.11"

dependencies = [
    "pandas>=2.1",
    "numpy>=1.26",
    "pyarrow>=14.0",
    "pyyaml>=6.0",
    "python-dateutil>=2.8",
    "pytz>=2023.3",
    "sqlalchemy>=2.0",
    "click>=8.1",
    "rich>=13.6",
    "pydantic>=2.5",
    "pydantic-settings>=2.1",
]

[project.optional-dependencies]
data-yfinance = ["yfinance>=0.2.40"]
data-ibkr = ["ib_insync>=0.9.86"]
data-databento = ["databento>=0.30"]
notebook = ["jupyter", "matplotlib", "plotly"]
test = ["pytest>=7.4", "pytest-cov"]
dev = ["ruff", "mypy"]

[tool.setuptools.packages.find]
include = ["ace*"]

[build-system]
requires = ["setuptools>=68"]
build-backend = "setuptools.build_meta"

[tool.ruff]
line-length = 100
target-version = "py311"

[tool.pytest.ini_options]
testpaths = ["tests"]
```

### `.gitignore`

```
__pycache__/
*.pyc
.venv/
.env
data/raw/
data/continuous/
data/*.db
data/oos_SEALED.parquet
*.parquet
.ipynb_checkpoints/
.pytest_cache/
.ruff_cache/
.mypy_cache/
```

### `.env.example`

```bash
# Tier 1: yfinance (free, low quality, last 30-60 days only)
# Tier 2: ibkr (free with paper account, real CME data, much better)
# Tier 3 (future): databento (paid, gold standard)
DATA_SOURCE=yfinance

# IBKR connection (Tier 2). Run TWS or IB Gateway with API enabled.
IBKR_HOST=127.0.0.1
IBKR_PORT=7497          # 7497 paper / 7496 live
IBKR_CLIENT_ID=42

# Local paths
DATA_DIR=./data
DB_PATH=./data/ace.db
```

### `ace/instruments/specs.py`

```python
"""CME futures contract specifications.

Critical: incorrect tick size or point value silently corrupts every PnL
calculation downstream. Verified against CME spec sheets as of 2025;
re-verify before any live trading.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class InstrumentSpec:
    symbol: str
    name: str
    exchange: str
    tick_size: float
    point_value: float
    currency: str = "USD"
    rth_open: str = "09:30"
    rth_close: str = "16:00"
    eth_open: str = "18:00"
    eth_close: str = "17:00"

    @property
    def tick_value(self) -> float:
        return self.tick_size * self.point_value


SPECS = {
    "MNQ": InstrumentSpec("MNQ", "Micro E-mini Nasdaq-100", "CME", 0.25, 2.0),
    "MES": InstrumentSpec("MES", "Micro E-mini S&P 500", "CME", 0.25, 5.0),
    "NQ":  InstrumentSpec("NQ",  "E-mini Nasdaq-100",     "CME", 0.25, 20.0),
    "ES":  InstrumentSpec("ES",  "E-mini S&P 500",        "CME", 0.25, 50.0),
}


def get_spec(symbol: str) -> InstrumentSpec:
    if symbol not in SPECS:
        raise KeyError(f"Unknown instrument: {symbol}. Known: {list(SPECS.keys())}")
    return SPECS[symbol]
```

### `ace/data/base.py`

```python
"""Abstract data source. All sources implement this interface."""
from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime
import pandas as pd


@dataclass
class BarRequest:
    symbol: str
    start: datetime
    end: datetime
    timeframe: str        # "1m", "5m", "1h", "1d"


class DataSource(ABC):
    """Returns OHLCV bars with a UTC DatetimeIndex.

    Required output columns (lowercase): open, high, low, close, volume.
    Index: pd.DatetimeIndex, tz='UTC', monotonic, no duplicates.
    """

    @abstractmethod
    def fetch_bars(self, req: BarRequest) -> pd.DataFrame: ...

    @abstractmethod
    def list_contracts(self, root: str, start: datetime, end: datetime) -> list[str]: ...

    def validate(self, df: pd.DataFrame) -> pd.DataFrame:
        required = {"open", "high", "low", "close", "volume"}
        missing = required - set(df.columns)
        if missing:
            raise ValueError(f"Missing columns: {missing}")
        if df.index.tz is None:
            raise ValueError("Index must be tz-aware UTC")
        if str(df.index.tz) != "UTC":
            df = df.tz_convert("UTC")
        if not df.index.is_monotonic_increasing:
            df = df.sort_index()
        if df.index.has_duplicates:
            df = df[~df.index.duplicated(keep="first")]
        bad = df[(df["high"] < df["low"]) |
                 (df["high"] < df["open"]) |
                 (df["high"] < df["close"]) |
                 (df["low"] > df["open"]) |
                 (df["low"] > df["close"])]
        if len(bad) > 0:
            raise ValueError(f"OHLC integrity violation in {len(bad)} bars")
        return df
```

### `ace/data/yfinance_source.py`

```python
"""yfinance source. KNOWN LIMITATIONS:
  - 1m: last ~30 days only
  - 5m: last ~60 days only
  - Continuous contract only (MNQ=F); no per-quarter contracts
  - Volume unreliable for futures
  - Sunday open often misreported
  - Overnight bars frequently missing or wrong
USE FOR PIPELINE SMOKE TEST ONLY. Re-validate on IBKR before any backtest.
"""
import logging
from datetime import datetime
import pandas as pd

from ace.data.base import DataSource, BarRequest

log = logging.getLogger(__name__)


class YFinanceSource(DataSource):
    SYMBOL_MAP = {"MNQ": "MNQ=F", "MES": "MES=F", "NQ": "NQ=F", "ES": "ES=F"}

    def __init__(self):
        try:
            import yfinance as yf
        except ImportError:
            raise ImportError("yfinance not installed. "
                              "pip install 'ace-local[data-yfinance]'")
        self.yf = yf

    def fetch_bars(self, req: BarRequest) -> pd.DataFrame:
        log.warning("Using yfinance — known data quality issues. "
                    "Re-validate on IBKR before any backtest.")
        sym = self.SYMBOL_MAP.get(req.symbol, req.symbol)
        interval_map = {"1m": "1m", "5m": "5m", "1h": "60m", "1d": "1d"}
        ticker = self.yf.Ticker(sym)
        df = ticker.history(start=req.start, end=req.end,
                            interval=interval_map[req.timeframe],
                            auto_adjust=False, prepost=True)
        if df.empty:
            raise ValueError(f"yfinance returned empty for {sym} {req.start}→{req.end}. "
                             f"yfinance limits: 1m=30d, 5m=60d.")
        df = df.rename(columns=str.lower)
        df = df[["open", "high", "low", "close", "volume"]]
        if df.index.tz is None:
            df.index = df.index.tz_localize("UTC")
        else:
            df.index = df.index.tz_convert("UTC")
        return self.validate(df)

    def list_contracts(self, root: str, start: datetime, end: datetime) -> list[str]:
        return [self.SYMBOL_MAP.get(root, root)]
```

### `ace/data/ibkr_source.py`

```python
"""IBKR data source via ib_insync. Free with a paper account.

Setup:
  1. Open IBKR account (paper is fine, no deposit needed)
  2. Subscribe to free CME market data: Account Management →
     User Settings → Market Data Subscriptions → CME Nonprofessional
  3. Install + run TWS or IB Gateway. Enable API:
     File → Global Configuration → API → Settings →
     "Enable ActiveX and Socket Clients" + add 127.0.0.1 to trusted IPs
  4. Default ports: 7497 (paper), 7496 (live)
  5. pip install ib_insync

LIMITATIONS:
  - 1m bars: ~6 months max history per request
  - 5m bars: ~2 years history per request
  - Pacing limits: ~60 requests/10min before throttling
  - Single contract per request (not continuous) — we stitch ourselves
"""
import logging
import time
from datetime import datetime, timedelta
import pandas as pd

from ace.data.base import DataSource, BarRequest

log = logging.getLogger(__name__)


class IBKRSource(DataSource):
    def __init__(self, host: str = "127.0.0.1", port: int = 7497, client_id: int = 42):
        try:
            from ib_insync import IB, Future, util
        except ImportError:
            raise ImportError("ib_insync not installed. "
                              "pip install 'ace-local[data-ibkr]'")
        self.IB = IB
        self.Future = Future
        self.util = util
        self.host = host
        self.port = port
        self.client_id = client_id
        self.ib = IB()

    def _connect(self):
        if not self.ib.isConnected():
            log.info(f"Connecting to IBKR at {self.host}:{self.port} (client {self.client_id})")
            self.ib.connect(self.host, self.port, clientId=self.client_id, timeout=15)
            log.info("Connected.")

    def _disconnect(self):
        if self.ib.isConnected():
            self.ib.disconnect()

    def fetch_bars(self, req: BarRequest) -> pd.DataFrame:
        """Fetch bars for a SPECIFIC contract (e.g. 'MNQH5'), not continuous.

        IBKR's reqHistoricalData has a duration cap per request:
          - 1m: 1 day per request, must paginate
          - 5m: 1 month per request
          - 1h: 1 year per request
        We paginate as needed.
        """
        self._connect()
        try:
            contract = self._build_contract(req.symbol)
            self.ib.qualifyContracts(contract)

            bar_size_map = {"1m": "1 min", "5m": "5 mins", "1h": "1 hour", "1d": "1 day"}
            duration_per_request_map = {
                "1m": ("1 D", 1),
                "5m": ("1 M", 30),
                "1h": ("1 Y", 365),
                "1d": ("5 Y", 1825),
            }
            duration_str, days_per_req = duration_per_request_map[req.timeframe]
            bar_size = bar_size_map[req.timeframe]

            all_bars = []
            cursor = req.end
            while cursor > req.start:
                end_str = cursor.strftime("%Y%m%d %H:%M:%S UTC")
                log.info(f"  Requesting {req.symbol} {bar_size} ending {end_str}")
                bars = self.ib.reqHistoricalData(
                    contract, endDateTime=end_str, durationStr=duration_str,
                    barSizeSetting=bar_size, whatToShow="TRADES", useRTH=False,
                    formatDate=2,
                )
                if not bars:
                    log.warning(f"  No bars returned ending {end_str}")
                    break
                df_chunk = self.util.df(bars)
                all_bars.append(df_chunk)
                cursor = cursor - timedelta(days=days_per_req)
                time.sleep(1)

            if not all_bars:
                raise ValueError(f"No bars returned for {req.symbol}")

            df = pd.concat(all_bars).drop_duplicates(subset=["date"]).sort_values("date")
            df = df.set_index("date")
            if df.index.tz is None:
                df.index = df.index.tz_localize("UTC")
            else:
                df.index = df.index.tz_convert("UTC")
            df = df[["open", "high", "low", "close", "volume"]]
            df = df.loc[req.start:req.end]
            return self.validate(df)
        finally:
            self._disconnect()

    def _build_contract(self, symbol: str):
        """Parse e.g. 'MNQH5' → Future('MNQ', '20250321', 'CME')."""
        if len(symbol) < 4:
            raise ValueError(f"Bad symbol format: {symbol}")
        root = symbol[:-2]
        month_code = symbol[-2]
        year_digit = symbol[-1]
        decade = (datetime.now().year // 10) * 10
        year = decade + int(year_digit)
        if year < datetime.now().year - 5:
            year += 10
        month_num = {"H": 3, "M": 6, "U": 9, "Z": 12}[month_code]
        contract_month = f"{year}{month_num:02d}"
        return self.Future(symbol=root, lastTradeDateOrContractMonth=contract_month,
                           exchange="CME", currency="USD")

    def list_contracts(self, root: str, start: datetime, end: datetime) -> list[str]:
        """Build expected quarterly contract symbols for the range."""
        contracts = []
        year = start.year
        while year <= end.year + 1:
            for month_code, month_num in [("H", 3), ("M", 6), ("U", 9), ("Z", 12)]:
                contract_active_end = datetime(year, month_num, 28, tzinfo=start.tzinfo)
                contract_active_start_year = year if month_num > 3 else year - 1
                contract_active_start_month = month_num - 3 if month_num > 3 else 12
                contract_active_start = datetime(contract_active_start_year,
                                                 contract_active_start_month, 1,
                                                 tzinfo=start.tzinfo)
                if contract_active_end < start or contract_active_start > end:
                    continue
                yr_short = str(year)[-1]
                contracts.append(f"{root}{month_code}{yr_short}")
            year += 1
        return contracts
```

### `ace/data/databento_source.py` (stub)

```python
"""Databento source. STUB — not used until you decide to spend money on data.

When you do:
  1. pip install databento
  2. Buy historical 1m OHLCV for GLBX.MDP3, MNQ family (~$30-100 one-time)
  3. Implement fetch_bars and list_contracts
  4. Set DATA_SOURCE=databento
"""
from datetime import datetime
import pandas as pd
from ace.data.base import DataSource, BarRequest


class DatabentoSource(DataSource):
    def __init__(self, *args, **kwargs):
        raise NotImplementedError(
            "Databento source not implemented. "
            "Use yfinance (Tier 1) or IBKR (Tier 2) for now."
        )

    def fetch_bars(self, req: BarRequest) -> pd.DataFrame:
        raise NotImplementedError

    def list_contracts(self, root: str, start: datetime, end: datetime) -> list[str]:
        raise NotImplementedError
```

### `ace/data/continuous.py`

```python
"""Continuous contract construction with volume-crossover roll detection
and Panama back-adjustment.

The volume crossover rule:
  On day D, compute total volume on front contract F vs next contract N.
  Once N's daily volume > F's daily volume on 2 consecutive sessions,
  switch the active contract to N at the start of session D+1.

The Panama adjustment:
  At each roll boundary, compute the price gap between F's last close
  and N's first open. Subtract that gap from ALL prior history of the
  continuous series. Preserves point/dollar changes (PnL math works) but
  historical absolute prices are synthetic — they do not equal what was
  traded at the time.
"""
import logging
from dataclasses import dataclass
import pandas as pd

log = logging.getLogger(__name__)


@dataclass
class RollEvent:
    roll_date: pd.Timestamp
    from_contract: str
    to_contract: str
    gap: float


def detect_rolls_volume_crossover(
    contracts: dict[str, pd.DataFrame],
    confirm_days: int = 2,
) -> list[RollEvent]:
    sorted_keys = list(contracts.keys())
    rolls: list[RollEvent] = []

    for i in range(len(sorted_keys) - 1):
        front_sym, next_sym = sorted_keys[i], sorted_keys[i + 1]
        front, nxt = contracts[front_sym], contracts[next_sym]

        front_daily = front["volume"].resample("1D").sum()
        next_daily = nxt["volume"].resample("1D").sum()
        common = front_daily.index.intersection(next_daily.index)
        if len(common) < confirm_days + 1:
            log.warning(f"Insufficient overlap {front_sym}↔{next_sym}; skipping.")
            continue
        f_aligned = front_daily.loc[common]
        n_aligned = next_daily.loc[common]
        crossover = (n_aligned > f_aligned).astype(int)
        run = crossover.rolling(confirm_days).sum()
        roll_idx = run[run == confirm_days].index
        if len(roll_idx) == 0:
            log.warning(f"No volume crossover {front_sym}→{next_sym}")
            continue
        roll_date = roll_idx[0]
        front_close = front.loc[front.index.date == roll_date.date(), "close"].iloc[-1]
        next_close = nxt.loc[nxt.index.date == roll_date.date(), "close"].iloc[-1]
        gap = float(front_close - next_close)
        rolls.append(RollEvent(roll_date, front_sym, next_sym, gap))
    return rolls


def stitch_continuous(
    contracts: dict[str, pd.DataFrame],
    rolls: list[RollEvent],
    method: str = "panama",
) -> pd.DataFrame:
    if method != "panama":
        raise NotImplementedError(method)

    pieces = []
    sorted_syms = list(contracts.keys())
    roll_dates = {r.from_contract: r.roll_date for r in rolls}

    for sym in sorted_syms:
        df = contracts[sym].copy()
        df["active_contract"] = sym
        df["raw_close"] = df["close"]
        if sym in roll_dates:
            cutoff = roll_dates[sym] + pd.Timedelta(days=1)
            cutoff = cutoff.normalize().tz_convert("UTC")
            df = df[df.index < cutoff]
        if pieces:
            prev_roll = next((r for r in rolls if r.to_contract == sym), None)
            if prev_roll:
                start = prev_roll.roll_date.normalize().tz_convert("UTC")
                df = df[df.index >= start]
        pieces.append(df)

    continuous = pd.concat(pieces).sort_index()

    for roll in reversed(rolls):
        mask = continuous.index < roll.roll_date.normalize().tz_convert("UTC")
        for col in ("open", "high", "low", "close"):
            continuous.loc[mask, col] = continuous.loc[mask, col] - roll.gap

    if (continuous["high"] < continuous["low"]).any():
        raise ValueError("Adjustment broke OHLC integrity.")
    log.info(f"Continuous: {continuous.index[0]} → {continuous.index[-1]}, "
             f"{len(continuous)} bars, {len(rolls)} rolls.")
    return continuous
```

### `ace/data/sessions.py`

```python
"""ET session boundaries for futures."""
from datetime import time
import pandas as pd
import pytz

ET = pytz.timezone("America/New_York")

SESSIONS = {
    "asia":      (time(18, 0), time(3, 0)),
    "london":    (time(3, 0),  time(7, 0)),
    "ny_am_kz":  (time(7, 0),  time(10, 0)),
    "ny_lunch":  (time(11, 30), time(13, 0)),
    "ny_pm_kz":  (time(13, 30), time(16, 0)),
    "rth":       (time(9, 30),  time(16, 0)),
}


def in_session(ts_utc: pd.Timestamp, session: str) -> bool:
    if session not in SESSIONS:
        raise KeyError(f"Unknown session {session}")
    et = ts_utc.tz_convert(ET)
    start, end = SESSIONS[session]
    t = et.time()
    if start <= end:
        return start <= t < end
    else:
        return t >= start or t < end


def tag_sessions(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    et_index = df.index.tz_convert(ET)
    times = pd.Series(et_index.time, index=df.index)

    def tag(t):
        for name, (start, end) in SESSIONS.items():
            if start <= end and start <= t < end:
                return name
            if start > end and (t >= start or t < end):
                return name
        return "overnight"

    df["session"] = times.apply(tag)
    return df


def session_high_low(df: pd.DataFrame, session: str) -> pd.DataFrame:
    if "session" not in df.columns:
        df = tag_sessions(df)
    sess_df = df[df["session"] == session]
    et_dates = sess_df.index.tz_convert(ET).date
    grouped = sess_df.groupby(et_dates).agg(high=("high", "max"), low=("low", "min"))
    grouped.index = pd.to_datetime(grouped.index)
    return grouped
```

### `ace/data/loader.py`

```python
"""High-level loader. Routes to yfinance / IBKR / databento based on env."""
import logging
import os
from pathlib import Path
import pandas as pd

from ace.data.base import BarRequest
from ace.data.continuous import detect_rolls_volume_crossover, stitch_continuous

log = logging.getLogger(__name__)


def _get_source(name: str | None = None):
    name = name or os.getenv("DATA_SOURCE", "yfinance")
    if name == "yfinance":
        from ace.data.yfinance_source import YFinanceSource
        return YFinanceSource()
    elif name == "ibkr":
        from ace.data.ibkr_source import IBKRSource
        return IBKRSource(
            host=os.getenv("IBKR_HOST", "127.0.0.1"),
            port=int(os.getenv("IBKR_PORT", "7497")),
            client_id=int(os.getenv("IBKR_CLIENT_ID", "42")),
        )
    elif name == "databento":
        from ace.data.databento_source import DatabentoSource
        return DatabentoSource()
    else:
        raise ValueError(f"Unknown DATA_SOURCE: {name}")


def load_continuous(
    instrument: str,
    start: str,
    end: str,
    timeframe: str = "5m",
    source: str | None = None,
    cache_dir: str | None = None,
    force_refresh: bool = False,
) -> pd.DataFrame:
    """Load continuous back-adjusted OHLCV for an instrument."""
    cache_dir = Path(cache_dir or os.getenv("DATA_DIR", "./data")) / "continuous"
    cache_dir.mkdir(parents=True, exist_ok=True)
    cache_path = cache_dir / f"{instrument}_continuous_{timeframe}.parquet"

    if cache_path.exists() and not force_refresh:
        log.info(f"Loading cached: {cache_path}")
        df = pd.read_parquet(cache_path)
        start_ts = pd.Timestamp(start, tz="UTC")
        end_ts = pd.Timestamp(end, tz="UTC")
        return df.loc[start_ts:end_ts]

    src = _get_source(source)
    src_name = type(src).__name__
    start_ts = pd.Timestamp(start, tz="UTC")
    end_ts = pd.Timestamp(end, tz="UTC")

    if src_name == "YFinanceSource":
        log.warning("yfinance: returning vendor-continuous (no rolls). "
                    "Re-run on IBKR before any backtest.")
        df = src.fetch_bars(BarRequest(instrument, start_ts, end_ts, timeframe))
        df["active_contract"] = "yf_continuous"
        df["raw_close"] = df["close"]
    else:
        contracts_syms = src.list_contracts(instrument, start_ts, end_ts)
        log.info(f"Fetching {len(contracts_syms)} contracts: {contracts_syms}")
        contracts = {}
        for sym in contracts_syms:
            try:
                cdf = src.fetch_bars(BarRequest(sym, start_ts, end_ts, timeframe))
                contracts[sym] = cdf
            except Exception as e:
                log.warning(f"Failed {sym}: {e}; skipping.")
        rolls = detect_rolls_volume_crossover(contracts)
        log.info(f"Detected {len(rolls)} rolls.")
        df = stitch_continuous(contracts, rolls)

    df.to_parquet(cache_path)
    log.info(f"Cached: {cache_path} ({len(df)} bars)")
    return df.loc[start_ts:end_ts]
```

### `ace/db/schema.sql`

```sql
PRAGMA journal_mode=WAL;
PRAGMA foreign_keys=ON;

CREATE TABLE IF NOT EXISTS bars (
  instrument       TEXT    NOT NULL,
  timeframe        TEXT    NOT NULL,
  ts               TEXT    NOT NULL,
  open             REAL    NOT NULL,
  high             REAL    NOT NULL,
  low              REAL    NOT NULL,
  close            REAL    NOT NULL,
  volume           INTEGER NOT NULL,
  active_contract  TEXT,
  raw_close        REAL,
  PRIMARY KEY (instrument, timeframe, ts)
);
CREATE INDEX IF NOT EXISTS ix_bars_instr_tf_ts ON bars(instrument, timeframe, ts);

CREATE TABLE IF NOT EXISTS rolls (
  instrument       TEXT NOT NULL,
  roll_date        TEXT NOT NULL,
  from_contract    TEXT NOT NULL,
  to_contract      TEXT NOT NULL,
  gap              REAL NOT NULL,
  PRIMARY KEY (instrument, roll_date)
);

-- Phase 2/3 placeholders
CREATE TABLE IF NOT EXISTS signals (
  signal_id      TEXT PRIMARY KEY,
  strategy_id    TEXT NOT NULL,
  ts             TEXT NOT NULL,
  symbol         TEXT NOT NULL,
  direction      TEXT NOT NULL,
  entry          REAL NOT NULL,
  stop           REAL NOT NULL,
  tp1            REAL NOT NULL,
  tp2            REAL,
  grade_hint     TEXT,
  raw_json       TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS ix_signals_strat_ts ON signals(strategy_id, ts);

CREATE TABLE IF NOT EXISTS agent_briefs (
  brief_id       INTEGER PRIMARY KEY AUTOINCREMENT,
  signal_id      TEXT NOT NULL REFERENCES signals(signal_id),
  strategy_id    TEXT NOT NULL,
  agent          TEXT NOT NULL,
  verdict        TEXT NOT NULL,
  confidence     REAL NOT NULL,
  rationale      TEXT NOT NULL,
  payload_json   TEXT,
  created_at     TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS decisions (
  decision_id    INTEGER PRIMARY KEY AUTOINCREMENT,
  signal_id      TEXT NOT NULL REFERENCES signals(signal_id),
  strategy_id    TEXT NOT NULL,
  action         TEXT NOT NULL,
  rationale      TEXT NOT NULL,
  contracts      INTEGER NOT NULL,
  entry          REAL, stop REAL, tp REAL,
  decided_at     TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS fills (
  fill_id        INTEGER PRIMARY KEY AUTOINCREMENT,
  signal_id      TEXT REFERENCES signals(signal_id),
  strategy_id    TEXT NOT NULL,
  side           TEXT NOT NULL,
  contracts      INTEGER NOT NULL,
  price          REAL NOT NULL,
  fee            REAL NOT NULL,
  broker_order_id TEXT,
  filled_at      TEXT NOT NULL,
  pnl            REAL
);
CREATE INDEX IF NOT EXISTS ix_fills_strat_dt ON fills(strategy_id, filled_at);

CREATE VIEW IF NOT EXISTS v_strategy_perf AS
SELECT
  strategy_id,
  COUNT(*) AS n_trades,
  SUM(CASE WHEN pnl > 0 THEN 1 ELSE 0 END) AS wins,
  SUM(CASE WHEN pnl < 0 THEN 1 ELSE 0 END) AS losses,
  ROUND(AVG(pnl), 2) AS avg_pnl,
  ROUND(SUM(pnl), 2) AS total_pnl
FROM fills WHERE pnl IS NOT NULL GROUP BY strategy_id;
```

### `ace/db/repo.py`

```python
"""SQLite access for bars (Week 1)."""
import os
from pathlib import Path
import pandas as pd
from sqlalchemy import create_engine, text


class BarsRepo:
    def __init__(self, db_path: str | None = None):
        db_path = db_path or os.getenv("DB_PATH", "./data/ace.db")
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        self.engine = create_engine(f"sqlite:///{db_path}")
        self._ensure_schema()

    def _ensure_schema(self):
        schema_sql = (Path(__file__).parent / "schema.sql").read_text()
        with self.engine.begin() as conn:
            for stmt in schema_sql.split(";"):
                if stmt.strip():
                    conn.execute(text(stmt))

    def upsert_bars(self, df: pd.DataFrame, instrument: str, timeframe: str):
        out = df.copy()
        out["instrument"] = instrument
        out["timeframe"] = timeframe
        out["ts"] = out.index.strftime("%Y-%m-%dT%H:%M:%SZ")
        cols = ["instrument", "timeframe", "ts", "open", "high", "low",
                "close", "volume", "active_contract", "raw_close"]
        for c in ("active_contract", "raw_close"):
            if c not in out.columns:
                out[c] = None
        out = out[cols]
        with self.engine.begin() as conn:
            out.to_sql("bars", conn, if_exists="append", index=False,
                       method="multi", chunksize=1000)

    def fetch_bars(self, instrument: str, timeframe: str,
                   start: str | None = None, end: str | None = None) -> pd.DataFrame:
        q = "SELECT * FROM bars WHERE instrument=:i AND timeframe=:tf"
        params = {"i": instrument, "tf": timeframe}
        if start:
            q += " AND ts >= :s"; params["s"] = start
        if end:
            q += " AND ts <= :e"; params["e"] = end
        q += " ORDER BY ts"
        with self.engine.connect() as conn:
            df = pd.read_sql(text(q), conn, params=params, parse_dates=["ts"])
        df = df.set_index("ts")
        if df.index.tz is None:
            df.index = df.index.tz_localize("UTC")
        return df
```

### `scripts/load_data.py`

```python
"""CLI: pull, stitch, and persist continuous data.

Tier 1 (yfinance):
    python scripts/load_data.py --instrument MNQ --start 2025-03-01 \
        --end 2025-04-27 --timeframe 5m --source yfinance

Tier 2 (IBKR) — TWS/Gateway must be running:
    python scripts/load_data.py --instrument MNQ --start 2023-01-01 \
        --end 2024-12-31 --timeframe 5m --source ibkr
"""
import logging
import click
from rich.console import Console
from rich.table import Table

from ace.data.loader import load_continuous
from ace.db.repo import BarsRepo

logging.basicConfig(level=logging.INFO,
                    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
console = Console()


@click.command()
@click.option("--instrument", required=True)
@click.option("--start", required=True)
@click.option("--end", required=True)
@click.option("--timeframe", default="5m", show_default=True)
@click.option("--source", default=None)
@click.option("--force-refresh", is_flag=True)
@click.option("--load-db/--no-load-db", default=True)
def main(instrument, start, end, timeframe, source, force_refresh, load_db):
    console.rule(f"[bold]Loading {instrument} {timeframe} {start} → {end}")
    df = load_continuous(instrument, start, end, timeframe, source,
                         force_refresh=force_refresh)

    table = Table(title=f"{instrument} continuous summary")
    table.add_column("Metric"); table.add_column("Value")
    table.add_row("Bars", f"{len(df):,}")
    table.add_row("Range", f"{df.index[0]} → {df.index[-1]}")
    table.add_row("Mean volume/bar", f"{df['volume'].mean():,.0f}")
    table.add_row("Min close", f"{df['close'].min():.2f}")
    table.add_row("Max close", f"{df['close'].max():.2f}")
    if "active_contract" in df.columns:
        table.add_row("Distinct contracts", f"{df['active_contract'].nunique()}")
    console.print(table)

    if load_db:
        console.print("[cyan]Loading into SQLite...[/cyan]")
        repo = BarsRepo()
        repo.upsert_bars(df, instrument, timeframe)
        console.print("[green]Done.[/green]")


if __name__ == "__main__":
    main()
```

### `scripts/seal_oos.py`

```python
"""Seals the most recent 6 months of data as out-of-sample.

Run this ONCE at project start, after pulling all data.
The OOS file is gitignored. You will not look at it until Week 5.
"""
import os
from pathlib import Path
import click
import pandas as pd
from rich.console import Console

console = Console()


@click.command()
@click.option("--instrument", required=True)
@click.option("--timeframe", default="5m")
@click.option("--oos-months", default=6, show_default=True)
def main(instrument, timeframe, oos_months):
    cache_dir = Path(os.getenv("DATA_DIR", "./data")) / "continuous"
    src = cache_dir / f"{instrument}_continuous_{timeframe}.parquet"
    if not src.exists():
        console.print(f"[red]No cached data at {src}. Run load_data.py first.[/red]")
        return

    df = pd.read_parquet(src)
    cutoff = df.index[-1] - pd.DateOffset(months=oos_months)
    in_sample = df[df.index <= cutoff]
    oos = df[df.index > cutoff]

    is_path = cache_dir / f"{instrument}_IS_{timeframe}.parquet"
    oos_path = Path(os.getenv("DATA_DIR", "./data")) / "oos_SEALED.parquet"

    in_sample.to_parquet(is_path)
    oos.to_parquet(oos_path)

    console.print(f"[green]In-sample:[/green] {is_path}")
    console.print(f"  {len(in_sample):,} bars, {in_sample.index[0]} → {in_sample.index[-1]}")
    console.print(f"[red]OOS SEALED:[/red] {oos_path}")
    console.print(f"  {len(oos):,} bars, [red]DO NOT INSPECT[/red] until Week 5")
    console.print()
    console.print("[yellow]Reminder: per Rule 1 of the curve-fitting commitment,[/yellow]")
    console.print("[yellow]you may NOT view, plot, or run code on the OOS file[/yellow]")
    console.print("[yellow]until all parameters are frozen on in-sample data.[/yellow]")


if __name__ == "__main__":
    main()
```

### `scripts/inspect_data.py`

```python
"""Validation gate: spot-check IN-SAMPLE data against TradingView for 10 random days.

Only uses in-sample data. Does not load oos_SEALED.parquet.
"""
import os
import random
from pathlib import Path
import pandas as pd
from rich.console import Console
from rich.table import Table

from ace.data.sessions import session_high_low, tag_sessions

console = Console()

cache_dir = Path(os.getenv("DATA_DIR", "./data")) / "continuous"
is_files = list(cache_dir.glob("*_IS_*.parquet"))
if not is_files:
    is_files = list(cache_dir.glob("*_continuous_*.parquet"))
    if is_files:
        console.print("[yellow]Using full continuous file (OOS not yet sealed).[/yellow]")
        console.print("[yellow]Run scripts/seal_oos.py before any strategy work.[/yellow]")

if not is_files:
    console.print("[red]No data found. Run scripts/load_data.py first.[/red]")
    raise SystemExit(1)

df = pd.read_parquet(is_files[0])
console.print(f"Loaded {len(df):,} bars from {is_files[0].name}")
console.print(f"Range: {df.index[0]} → {df.index[-1]}")

df = tag_sessions(df)

asia = session_high_low(df, "asia").rename(columns=lambda c: f"asia_{c}")
london = session_high_low(df, "london").rename(columns=lambda c: f"london_{c}")
ny_kz = session_high_low(df, "ny_am_kz").rename(columns=lambda c: f"ny_am_{c}")
daily = pd.concat([asia, london, ny_kz], axis=1).dropna()

if len(daily) < 10:
    console.print(f"[yellow]Only {len(daily)} days available. "
                  f"Likely yfinance limited to ~30-60 days. "
                  f"Switch to IBKR for real validation.[/yellow]")

random.seed(42)
n = min(10, len(daily))
sample_days = random.sample(list(daily.index), n)
sample_days.sort()

table = Table(title="Sanity-check days — verify against TradingView")
table.add_column("Date")
table.add_column("Asia H/L")
table.add_column("London H/L")
table.add_column("NY AM KZ H/L")
table.add_column("Day OHLC (RTH)")

for d in sample_days:
    rth_day = df[(df.index.date == d.date()) & (df["session"] == "rth")]
    if rth_day.empty:
        continue
    rth_oh = (f"O={rth_day['open'].iloc[0]:.2f} H={rth_day['high'].max():.2f} "
              f"L={rth_day['low'].min():.2f} C={rth_day['close'].iloc[-1]:.2f}")
    table.add_row(
        str(d.date()),
        f"{daily.loc[d, 'asia_high']:.2f} / {daily.loc[d, 'asia_low']:.2f}",
        f"{daily.loc[d, 'london_high']:.2f} / {daily.loc[d, 'london_low']:.2f}",
        f"{daily.loc[d, 'ny_am_high']:.2f} / {daily.loc[d, 'ny_am_low']:.2f}",
        rth_oh,
    )

console.print(table)
console.print()
console.print("[bold]Validation procedure:[/bold]")
console.print("1. Open TradingView. Set chart to MNQ1! 5m.")
console.print("2. For each date above, navigate to that day.")
console.print("3. Verify the Asia/London/NY-KZ highs and lows match within 1 tick (0.25).")
console.print("4. PASS GATE: 8+ of 10 days clean. Less than that = data is broken,")
console.print("   do not proceed to Week 2.")
```

### README

```markdown
# ace-local

Local multi-strategy ICT/order-flow trading system. Self-hosted, owns every component.
Built by Ace.

## Status
Week 1: Data pipeline + repo skeleton.

## Setup

### 1. Environment
```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[data-yfinance,data-ibkr,notebook,test,dev]"
```

### 2. Configure
```bash
cp .env.example .env
# Default DATA_SOURCE=yfinance for quick smoke test
# Switch to DATA_SOURCE=ibkr for real backtest data (requires TWS/Gateway running)
```

### 3. Sign the curve-fitting commitment
Open `CURVE_FITTING_COMMITMENT.md`. Fill in your name and today's date. Commit it to git.

### 4. Tier 1 — yfinance smoke test
```bash
python scripts/load_data.py --instrument MNQ --start 2025-03-01 \
    --end 2025-04-27 --timeframe 5m --source yfinance
python scripts/load_data.py --instrument MNQ --start 2025-03-28 \
    --end 2025-04-27 --timeframe 1m --source yfinance
```

### 5. Tier 2 — IBKR real data
1. Open IBKR paper account at interactivebrokers.com
2. Subscribe to free CME Nonprofessional market data
3. Install + run TWS or IB Gateway. Enable API.
4. Set DATA_SOURCE=ibkr in .env
5. Run:
```bash
python scripts/load_data.py --instrument MNQ --start 2023-01-01 \
    --end 2024-12-31 --timeframe 5m --source ibkr
python scripts/load_data.py --instrument MNQ --start 2024-07-01 \
    --end 2024-12-31 --timeframe 1m --source ibkr
```

### 6. Seal OOS data
```bash
python scripts/seal_oos.py --instrument MNQ --timeframe 5m --oos-months 6
python scripts/seal_oos.py --instrument MNQ --timeframe 1m --oos-months 3
```

### 7. Validate (Week 1 GATE)
```bash
python scripts/inspect_data.py
```
For each of the 10 random days, open TradingView and verify session highs/lows.
**8+ of 10 must match within 1 tick to proceed.**
```

---

<a name="week-1-action-plan"></a>
## 9. Week 1 Action Plan

**Day 1 (today):**
1. `mkdir ace-local && cd ace-local && git init`
2. Drop the files in.
3. `python -m venv .venv && source .venv/bin/activate`
4. `pip install -e ".[data-yfinance,data-ibkr,notebook,test,dev]"`
5. **Sign and commit `CURVE_FITTING_COMMITMENT.md`** before writing anything else.
6. Run yfinance Tier 1 to confirm pipeline works end to end.

**Day 2:**
7. Open IBKR paper account. Subscribe to free CME data. Install TWS/Gateway.
8. Get IBKR API working — start with one small request to confirm connectivity.

**Days 3-4:**
9. Pull full 2-year 5m and 6-month 1m datasets via IBKR.
10. Run `seal_oos.py`.

**Day 5:**
11. Run `inspect_data.py`. Open TradingView. **Manually verify 10 days.** This is the gate.
12. Fix any discrepancies before declaring Week 1 done.

**Days 6-7:**
13. Write tests in `tests/test_continuous.py` and `tests/test_sessions.py`. Cover at minimum: roll detection on a hand-built fixture, DST transition days for session tagging.

---

<a name="open-questions"></a>
## 10. Open questions and flags

### Three confirmations needed before Week 2

1. **Free data only is locked in.** Any "validation" produced in Week 5 is provisional, not definitive. Strategies that pass on free data must be re-validated on paid (Databento) data before live wiring.

2. **5-minute primary, 1-minute secondary.** Storage size is reasonable on free data. If you want full 2-year 1m data, that requires Databento later.

3. **Curve-fitting commitment must be signed.** Week 2 doesn't start until `CURVE_FITTING_COMMITMENT.md` exists in the repo with your name and date.

### Top 3 things most likely to break or disappoint

1. **Strategies that look great in IS will mostly fall apart OOS.** Most likely outcome — and the framework is built to catch it. Prepare to disable 3 of 5 strategies. If you don't, you've made a methodology error.

2. **Pine ↔ Python parity.** Your Pine signal logic and your Python backtest logic *will* diverge subtly (timezones, bar-close handling, FVG definitions on edge cases). Backtest will say "edge" while live alerts fire on different bars. Fix: pick one (Python) as ground truth, then port to Pine and validate by running both on the same day's bars and diffing every signal for a week.

3. **Data quality and contract roll handling.** Free data sources have gaps, bad ticks, sloppy roll handling. A bad backtest result built on bad data is worse than no backtest. The IBKR path handles this; the yfinance path does not.

### Single best bet on which strategy validates

**Strategy A — NY AM Killzone FVG + Liquidity Sweep.** Reasoning:
- Most objectively measurable and time-bounded setup
- Most defensible economic story (institutional positioning around NY open is documented)
- Least subjective parameter selection
- Strategy B (PO3) suffers from "every daily candle can be relabeled as PO3"
- Strategy C (OB) has messiest definition
- Strategy D (CVD) hampered by approximate delta on free data
- Strategy E (VP+ICT) stacks too many fragile pieces

**Honest expectation: A passes with Sharpe 0.7–1.1 (borderline), one of B/C/D/E might surprise, and at least 2 will fail outright.** Anything substantially better should make you suspicious of the pipeline.

### Single next action

**Stop planning and go set up the repo.**

Specifically: create the folder, drop in the files from this document, run the Tier 1 smoke test, and verify a single day of MNQ data against TradingView. Don't write strategy code, don't read more ICT material, don't optimize anything. The cost of a 30-minute data setup now is roughly negative 200 hours later.

Everything in this entire document is downstream of data quality. If your data is wrong, your "validated" strategies are illusions and your live system will silently lose money.

---

## Final note

**This system is not designed to make money. It's designed to find out honestly whether any of these 5 strategies have measurable edge after fees, slippage, and multiple-testing correction.**

That's the only thing it's guaranteed to do. The rest is an empirical question — and the answer might be "no, none of them work." If that's the answer, the system has done its job by saving you from blowing a real account.

**Kill the strategy, don't fight the data.**
