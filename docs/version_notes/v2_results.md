# Payment delay model v2: rules regimes and contractor types

v2 adds Nepal's 2026 procurement regimes and a sampled population of A to D contractors on top of v1. To run it: `python3 payment_delay_model_v2.py --outdir out2`. Keep it in the same folder as v1. It takes about 25 seconds and runs 13 tests first.

**Read this first.** Every number is still a placeholder, and the **absolute** outcome rates are not believable yet. Under PRE-2026, about three in four sampled firms stall. Nepal's evidence points the other way: most projects finish, but late (Tanahun: 11 of 15 overran by 21–304%). So use v2 for **comparisons** (between regimes, classes and compliance levels), not for levels, until it is calibrated.

## What is in v2

- **Three regimes:** PRE-2026, MID-2026 (May to November rules plus NRB relief) and DEC-2026 (adds the 30-day payment deadline and the workload check). A project can switch regime partway through.
- **Compliance draws:** each IPC meets the 30-day deadline only with probability p (0.6 by default).
- **Budget-shortfall holds** near fiscal year-end, released about 4 weeks into the new year.
- **Performance guarantee:** 5%, which uses up part of the credit line. A firm without enough line posts a 25% cash margin instead.
- **Bank credit squeeze** after 4 weeks of arrears, unless the NRB relief applies.
- **Other sites:** cash moves to and from the firm's other contracts as a mean-reverting position. Under DEC-2026 the number of other contracts is capped.
- **Contract end:** under PRE, LDs apply (if enforced, p = 0.3). Under MID and DEC, a project at 50% or more is extended without LDs. A project below 50% is terminated with p = 0.5.
- **Planned monsoon demobilisation:** the crew target drops to 60% in peak monsoon (v1 kept the full crew).
- **Contractor sampler:** class shares, then a latent firm strength z, then correlated cash, credit line, interest rate, other workload and behaviour.

## Results (300 firms per cell, same firms in every regime)

| Class | Regime | Finished | Stalled | Terminated | Median finish (wk) |
|---|---|---|---|---|---|
| A | PRE → DEC | 57% → 86% | 43% → 10% | 0% → 4% | 121 → 71 |
| B | PRE → DEC | 40% → 72% | 60% → 22% | 0% → 6% | 400 → 86 |
| C | PRE → DEC | 29% → 53% | 71% → 32% | 0% → 15% | 400 → 143 |
| D | PRE → DEC | 22% → 40% | 78% → 43% | 0% → 17% | 400 → 400 |

The table shows only PRE and DEC. MID results fall between the two for every class and are in the full console output.

1. **The 2026 rules help every class, but the gap between big and small firms stays.** D-class firms gain 18 points in completion and A-class firms 29 points. Small firms stay far behind because of their thin cash and credit.
2. **The reforms only work together.** Adding one change at a time to PRE does little (completion 26% to at most 32%), but all of them together reach 48%. This is the same non-additive pattern v1 showed for late payment combined with VOs, and it's a strong point for the paper.
3. **The extension rule mostly turns stalls into terminations.** On its own it cuts stalls from 74% to 39%, but 31% of projects get terminated. Whether that counts as an improvement depends on P3 and P9, which are pure assumptions.
4. **Compliance with the 30-day rule matters roughly in a straight line.** Going from p = 0 to 1 raises completion by 9 points (A), 13 (B), 14 (C) and 14 (D). No threshold showed up at these settings.
5. **Switching regime partway gives only part of the benefit.** A project that starts under PRE and switches to DEC at week 30 finishes 32% of the time, against 48% for a project under DEC from the start. Damage done early, such as a diverted advance or a credit squeeze, isn't undone by the switch.
6. **Opening cash is the strongest firm attribute** (ρ = −0.84 with finish week under DEC), more than the credit line (−0.48). Number of other jobs looks protective, but that's because class is mixed into the pooled sample, so don't read it causally.
7. **Budget holds barely matter here,** because they overlap the monsoon, when the firm is demobilising anyway. Without seasons they delay 45 of 60 firms and speed up none (that's one of the tests). This is a testable claim: **when** a payment hold falls in the year may matter more than how long it lasts.

## Known limits

- **The stall rates are too high.** The model has no way back from insolvency: no equity injection, no supplier credit beyond the arrears, and no owner bailout. This is the first thing to fix or calibrate.
- **The model isn't monotone near the tipping point.** One firm in 60 does worse with full compliance, because faster payment makes it over-hire and it then collapses before the contract end. Treat that as a property to report.
- **Termination and LD rules (P3, P9, P10) are assumptions** built on news summaries of the 15th amendment.
- **Class bands come from a law-firm article.** The class shares, credit access by class and project-to-capital ratios are all assumed.
