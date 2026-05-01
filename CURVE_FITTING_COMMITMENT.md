# Curve-Fitting Prevention Commitment

I, Ace, commit to the rules below before running any strategy validation.

## Rule 1 — Strict OOS Lock

The most recent **6 months (5m)** and **3 months (1m)** are sealed as out-of-sample (OOS).
I will not view, plot, summarize, or run strategy code on sealed OOS data until all parameters are frozen from in-sample work.

## Rule 2 — Bounded Search Space

Each strategy may use at most:

- **4 free parameters**
- **<= 5 values per parameter**
- Max combinations per strategy: **625**
No “just one extra parameter” exceptions.

## Rule 3 — One OOS Pass

After in-sample parameter freeze, OOS is run exactly once.
If strategy fails OOS thresholds, it is disabled.
No retune-and-rerun on same OOS window.

## Rule 4 — Walk-Forward Required

Use rolling walk-forward on in-sample:

- **6 months IS / 1 month validation**
- Step forward by 1 month
No single-split optimization as final evidence.

## Rule 5 — Multi-Testing Correction

Because multiple strategies are tested in parallel, apply **Deflated Sharpe Ratio (DSR)** or equivalent multiple-testing correction before declaring pass.

## Rule 6 — Reality Checks Before Pass

Any strategy that appears to pass must survive:

1. **Shuffled-returns test** (should fail if no real structure)
2. **Related instrument test** (MNQ -> MES/NQ/ES)
3. **Unrelated instrument sanity test** (CL/GC should fail cleanly)

## Rule 7 — OOS Is Single-Use

Once OOS is evaluated, that window is burned.
Future development requires a new unseen OOS period.

## Rule 8 — No Look-Ahead Leakage

All features/signals must be bar-close valid only:

- No future bars
- No pivot confirmation leaks
- No same-bar hindsight logic
Any leakage invalidates results and requires full rerun.

## Rule 9 — Hard Disable Policy

If any strategy fails required OOS criteria, set `enabled: false`.
No discretionary override based on “it looks good live.”

## Rule 10 — Evidence Over Narrative

Mentor claims, screenshots, and payout stories are not validation.
Only reproducible OOS stats with this protocol count.

Signed: Ace
Date: 4/28/2026