# Project B v3.2 results: readiness, margins, costs, rework and subcontracting

Run: `python3 payment_delay_model_v3_2.py --lhs 2500 --heads 4 --repeats 5 --outdir outputs_v3_2` (about 8 minutes, pure Python).
Console output: `outputs_v3_2_console.txt`. All earlier suites (v1, v2, v2.1, v3.0, v3.0b) pass, plus 8 new tests.

## What was added
| Item | Mechanism | Evidence |
|---|---|---|
| Unready projects | Part of each head's appropriation funds projects that are not ready; some of it is spent in the last month, the rest lapses | Causes listed by World Bank 2025; shares assumed |
| Ashadh rush | From week 24 contractors raise an extra bill; offices certify and pay faster | Assumed strength |
| June signing | Start-date share (from v3.0b) | 45% of value signed in June (OAG 63rd) |
| Bid margin | Discount below the estimate; costs = estimate cost less an "estimate premium" | 15% overhead in estimates (O); discounts and premium assumed |
| 2026 bid rule | Bids >30% below excluded; award nearest the average | Kathmandu Post, 16 Jul 2026 (O) |
| Cost index | Labour and material costs grow 2-8% a year; optional material shock | NSO input index +1.94% in FY 2025/26 (O, low end) |
| Price adjustment | Contracts over 12 months; only beyond a 10% change; capped at 25% | PPA s.55, PPR r.119(3) (O) |
| Rework | Share of billed work found defective, redone unpaid | Assumed |
| Subcontracting | Share of labour/equipment cost, paid when the contractor is paid | Assumed |
| LDs, extensions, termination | Unchanged from v2 | |

**Stall target source confirmed:** 355 of 2,106 DoR contracts comes from the OAG 63rd annual report (published 15 May 2026). Code and log are corrected.
**No stall rates for other project types were found** with a denominator. Only counts exist (CIAA 2019: 906 / 442 / 326 overdue by ministry; OAG 63rd: 118 contracts ended in FY 2081/82). Other types stay as scenario results.

## Calibration
Four fitted figures, common random numbers, 5 fresh seeds per candidate.
- 2,500 sets; 15 fit all four on the common seed; **5 still fit in at least 3 of 5 fresh seeds.** Few, so treat results as indicative.
- Fitted (median [P10-P90] across kept sets and seeds): stall 19% [16-22] vs 17%; arrears 18% [15-24] vs 21%; last-month share 29% [24-35] vs 30%; federal execution 59% [54-67] vs 60%.
- **The two v3.0b failures are fixed by the readiness module**: unready share settles at 0.18-0.44 (median 0.40) and late spending at 0.21-0.68. This is a fit, not a validation, because those parameters were tuned to the two figures.
- Best-identified inputs: allocation share (0.77-0.92), estimate premium (0.16-0.29), cert delay, supplier credit, rework (2-4%), high-priority share.
- **Held-out check fails: extended 94% [78-100] vs 56% observed.** With rework, cost growth and discounts, almost every contract finishes after its contract date. Either the model's schedules are too tight, or "extended" in the 2014 OAG figure means formally granted extensions on a different population. Not yet resolved.

## Regimes, all project types (5 kept sets x 2 seeds)
Stalled: pre-2026 11% → mid-2026 0% → Dec-2026 0%.
**This drop is driven by the assumed bid rule.** Under the 2026 rule the winning discount is capped and drawn near the average bid. With the fitted estimate premium (~23%), almost no 2026 contract is loss-making. The size of the effect depends on assumed discount draws and the estimate premium, so it is a hypothesis to test, not a finding.

Pre-2026 by group: bridges 32%, irrigation 15%, roads/buildings/water 8%; provincial 21%, federal 10%, local 7%; large firms 19%, medium 12%, small 3%; discount 30%+ 26%, 15-30% 12%, under 15% 6%.

## Scenarios (pre-2026, all types; stalled share, median across kept sets)
| Scenario | Low | Base | High |
|---|---|---|---|
| Firms with no bank line (70% / 55% / 40%) | 11% | 12% | 11% |
| Family credit (x0.5 / as given / x1.5) - author judgement | 24% | 12% | 6% |
| Large-firm cash (5-10% / 10-20% / 20-30% of revenue) - author judgement | 19% | 12% | 10% |
| Deepest discount (0 / fitted / 45%) | 0% | 12% | 65% |

- Results are **highly sensitive to the family-credit assumption**: halving it doubles stalls. This is the main limitation to state.
- Bank-line access barely matters once family credit is in.
- A +20% material shock for 26 weeks changes little, with or without price adjustment: most contracts are under 12 months or below the 10% threshold.
- Without the Ashadh rush, stalls rise slightly (14%).

## What predicts stalling (pre-2026, rank correlation)
Weeks waiting for funds +0.45; bid discount +0.16; family credit −0.21; free bank credit −0.12; opening cash −0.10.

## Limits
- Only 5 parameter sets survive; more samples or fewer free parameters are needed for firm numbers.
- The extension check fails (94% vs 56%).
- Family credit and large-firm cash are author judgement; results move strongly with them.
- Discount draws, estimate premium, unready share, Ashadh effect, rework and subcontracting are assumptions.
