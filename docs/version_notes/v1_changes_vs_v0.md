# Payment delay model: what changed from v0 to v1

Every parameter is still a placeholder, so these are statements about how the model behaves, not findings about Nepal. To reproduce: `python3 payment_delay_model_v1.py --outdir out`. It runs in about 4 seconds and uses only standard Python.

## What was added

1. **Working capital and credit.** v0 set the crew size from cash plus credit, but never actually borrowed. v1 has cash, a loan (overdraft) and arrears stocks. Each week the contractor borrows to keep a minimum cash buffer, repays when cash is above it, and pays interest. When the credit line is used up, unpaid wages and supplier bills build up as arrears, and some workers leave each week while wages are owed.
2. **The payment chain is split into steps.** Work becomes a monthly IPC, then waits for the engineer's certificate, then for payment processing, and finally passes the fiscal-freeze check. Retention (5%) and an optional mobilisation advance are deducted on certificates.
3. **Hiring and demobilisation.** The crew starts small (6 of 20) and mobilises over time. Hiring is limited by an adjustment delay and a weekly cap, demobilisation is faster, both have a cost, and there is a schedule-pressure rule (crew up to 28 when behind). The contractor reacts to a smoothed view of affordability, which stops hire-and-fire swings driven by lumpy monthly receipts.
4. **Separate base and VO work.** VO work is its own stock, and the VO part of each IPC waits for approval before it can be certified. This replaces v0's rule, which split every week's bill by the VO share of total scope.
5. **Seasonal productivity in more detail.** The monsoon now has onset, peak and tail phases. Dashain and Tihar cut attendance, with a partial-return week afterwards, and there is an optional winter factor for high sites.
6. **Many runs and sensitivity analysis.** v1 includes a deterministic scenario table, a one-at-a-time tornado, a 500-run Monte Carlo with Spearman rank correlations, and policy levers compared on the same random draws.
7. **Checks.** Four accounting identities (work, value pipeline, cash, bounds) are checked every week of every run, and the largest error was about 1e-11. Six extreme-condition tests also run before any result is printed.

## Merged from the alternative v1 (13 Dec 2026)

- **Arrears penalty** [F8]: 0.4% a week on unpaid wages and bills.
- **Monotonicity tests**: finish week never improves as processing delay, certification delay or VO share grows, and never worsens as opening cash or credit grows. All of them pass.
- **Blended-VO switch** [V8] (`blended_vo=True`), so v0's method can be compared directly. Separate billing finishes 0 to 3 weeks later than blended, because VO money arrives later.
- **Input validation**: impossible parameter values raise an error.
- Not merged: the alternative's single cost rate tied to the crew. Combined with its season table, that rate made the contractor lose about 4% on every unit of work.

The tables below are from the merged version. The numbers moved by at most 3 weeks.

## How the behaviour changed

Same scenarios, with v1 delays mapped so the average time from work to cash matches the v0 lag:

| Scenario | v0 delay (wk) | v1 delay (wk) |
|---|---|---|
| Baseline finish week | 59 | 60 |
| Lag 8 | +0 | +0 |
| Lag 12 | +11 | +20 |
| Lag 16 | +30 | +36 |
| Lag 24 | +57 | **stall** (contractor insolvent) |
| VO +10% | +7 | +3 |
| VO +20% | +13 | +8 |
| Lag 12 + VO +10% | +23 | **+45** |
| Lag 8, 14-week freeze | +6 | +3 |

**1. The threshold is still there, but the slope past it is steeper and there is a new failure mode.** Up to a lag of about 8 weeks there is still no delay, but the contractor now runs at 97% of the credit line. Past the threshold, v1 delays grow faster than v0 because two new costs pile up: interest, and overhead that runs on through the extra weeks. Together they eat into the margin, which shrinks the contractor's capacity further. At a 24-week lag the losses exceed working capital plus credit, and the project stalls. v0 couldn't produce that outcome.

**2. Arrears are now the main symptom.** At lag 12 the contractor spends 31 weeks at the credit limit and 24 weeks with unpaid wages or suppliers. v0 had no such state. This matches what is reported anecdotally in Nepal, but our parameters for it are guesses (see A9 in the log).

**3. VOs alone hurt less, while VOs combined with late payment hurt much more.** With fast payment, separate VO tracking costs only +3 weeks for 10% extra scope (v0: +7). The extra work is paid in full, just later. Combined with a 12-week lag, the delay is +45, about twice the sum of the two effects alone (+23). In v0 the excess over additive was only 5 weeks. Separating the VO payment stream made the interaction much stronger, and that interaction is the central story for the paper.

**4. Liquidity matters more than any single delay.** In the Monte Carlo, opening working capital (ρ = −0.57), payment processing delay (+0.44) and credit limit (−0.43) dominate the finish week. VO share comes next (+0.25), with certification delay and monsoon severity behind it. Festival absence and hiring delay barely matter at this scale. The tornado shows the same ranking, and the three top parameters can each tip the reference case into a stall.

**5. Policy levers (500 runs each, same random draws).** In this table, a P90 of 400 means the worst 10% of runs stalled or never finished.

| Lever | P50 finish (wk) | P90 finish (wk) | P(stall) |
|---|---|---|---|
| None | 132 | 400 | 36% |
| Processing delay capped at 2 weeks | 71 | 400 | 11% |
| 10% mobilisation advance | 104 | 400 | 28% |
| VO approval within 2 weeks | 120 | 400 | 33% |
| No FY freeze | 133 | 400 | 37% |
| All four | 66 | 88 | 3% |

Faster processing is by far the strongest single lever. A 2-week year-end freeze makes no difference at these settings because working capital absorbs it, though the 14-week carry-over stress test does cost time. The P50 of 132 is above the deterministic reference (91) because the triangular ranges are skewed towards longer delays, and because stalled runs count as week 400.

## Things to watch before trusting any number

- **The stall rate (36%) is driven by placeholders**, mainly working capital, credit and processing delay. The fact that the model has a tipping point is robust. Where the tipping point lies is not.
- **Arrears now carry a penalty** (0.4% a week, merged in from the alternative v1). This narrowed the margin anomaly, but the lag 16 margin (2.5%) is still slightly above lag 12's (1.3%). Arrears are still cheaper than the overdraft at these placeholder values, so the penalty rate needs a source.
- **Finish week is not monotonic in hiring delay** (87, 89, 90, 86, 85 weeks for 1 to 6 weeks). Slower hiring also burns less cash, so this may be real behaviour rather than a bug, but check it before relying on it.
- **The v0-to-v1 lag mapping is approximate**, since v1 adds about 1.5 weeks of average wait before the monthly IPC.
- **v1 starts with a small crew and mobilises over time.** Its baseline happens to finish near v0's (60 vs 59 weeks), but for different reasons.

## Suggested next steps

Rebuild a published payment-delay SD model in this code as a validation benchmark. Then replace placeholders in the order of the sensitivity ranking: working capital, credit, processing delay, VO share. After that, add rework, and time extensions or liquidated damages.
