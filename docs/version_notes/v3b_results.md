# Project B v3.0b results: shared budget heads, treasury cash, all project types

Run: `python3 payment_delay_model_v3b.py --lhs 1000 --repeats 5 --outdir outputs_v3b` (about 2.5 minutes, pure Python).
Console output: `outputs_v3b_console.txt`. All earlier suites (v1, v2, v2.1, v3.0) pass, plus 8 new tests.
v3.0b replaces v3.0. The v3.0 file stays for comparison only.

## What changed (author's review, 14 Dec 2026)
| Review point | Done |
|---|---|
| Release formula wrong | Release curve removed |
| Allocation, authority, cash, payment mixed | Separate: appropriation (full authority at FY start), quarterly treasury cash, payment queue, payment |
| Budget counted per contract | Budget heads of 8 contracts share one appropriation, cash pool and queue |
| Independent cuts | One government-wide cut draw per FY; head-level size varies |
| Family credit on the bank line | Own channel: no interest, no bank squeeze, repaid first. Suppliers go cash-only for 26 weeks after 8 weeks of arrears |
| Calibration robustness | Common random numbers; 5 repeat seeds; fit 2 targets, hold out 3 checks |
| June signing by value | `june_share` sampled 0-45% and reported as a sensitivity |
| Even planned work | Planned work follows each type's season-aware programme curve |
| Government levels, foreign funding | Head level (federal / provincial / local); foreign-funded contracts can lose Q3-Q4 cash |
| All project types | Roads, bridges, buildings, water supply, irrigation (profiles assumed) |

New tests: one contract with unlimited funds matches the stand-alone simulator exactly; queue pays liabilities first; payments never exceed appropriation; accounting holds in every contract; a cut never raises payments; family credit kept off the bank line is not worse under a squeeze (0 of 40 worse); programme curves sum to 1; a larger allocation never raises stalls.

## Calibration (DoR heads, pre-2026 rules)
- 79 of 1,000 sets fit both targets on the common seed. **22 still fit in at least 3 of 5 fresh seeds.**
- Only the allocation share is narrowed: 0.63-1.05, median 0.77. Every other kept range is close to its prior. The two targets constrain the budget side, not the firm side.
- Out of sample, the same kept sets give a DoR stall rate of 11%, against the 17% target. Selection on noisy runs still flatters the fit; more contracts per world would reduce this.

## Held-out checks (not fitted)
| Check | Model, median [P10-P90] | Observed | Verdict |
|---|---|---|---|
| Contracts extended | 70% [48-96%] | 56% (OAG, 2014) | Consistent, wide |
| Last month's share of the year's capital spending | 6% [4-8%] | about 30% (FY 2025/26 federal) | **Fails** |
| Federal execution (paid / original appropriation) | 73% [60-84%] | about 60% (World Bank 2025) | Only at the low end |
| Provincial / local execution | 78% / 79% | about 70% / below 70% | Too high |

**What the failures say.** Paying contractors for the work they do cannot produce year-end bunching or 60% execution. The model's appropriations cover only contracted work. Real budgets also fund projects that are not ready or are stuck in land acquisition or procurement. Bills are also pushed into Ashadh, and 45% of contract value is signed in June. These are outside the payment chain. The World Bank report lists the same causes. This supports the research question in your review: budget execution and contractor liquidity are separate problems that interact. A spending-readiness module (unready share of appropriation, year-end billing) is the candidate fix.

## All project types (scenario results: no stall targets exist for types other than roads)
Stalled, pre-2026 → mid-2026 → Dec-2026 rules: **all 9% → 3% → 2%**.
- By type (pre-2026): bridges 22%, irrigation 15%, roads 7%, water 7%, buildings 3%. Bridges and irrigation lose the most to the monsoon in the assumed profiles.
- By level: federal 9%, provincial 15%, local 4%. Levels differ only through project mix, size and foreign funding, so these gaps are not evidence about governments.
- By firm size: small 0%, medium 10%, large 24%. Small firms carry 3 months of family credit in the assumed profiles, so the ordering follows the assumptions.
- Foreign-funded 13% vs 9% overall.

## What predicts stalling (pre-2026, all types; rank correlation)
Weeks waiting for funds +0.41; family credit −0.32; free bank credit −0.04; opening cash −0.06; high priority 0.00.

## Start-date sensitivity
July-start share 0% / 25% / 45%: DoR stalls 12% / 16% / 17%; carried liabilities 16% / 16% / 18%. The start pattern matters a little, mainly through contracts that start just before the monsoon.

## Limits
- Type profiles, head composition, rationing, catch-up and priority shares are assumptions (assumption_log.md, section I).
- Family credit and large-firm buffers come from the author's judgement, not web data.
- The payment-queue order (liabilities first, then priority) has not been verified against the financial procedure rules.
