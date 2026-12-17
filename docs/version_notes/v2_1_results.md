# Project B v2.1 results: credit from collateral and turnover

Run: `python3 payment_delay_model_v2_1.py --lhs 1500 --firms 80 --outdir outputs_v2_1` (about 3 minutes, pure Python). Console output is in `outputs_v2_1_console.txt`. All 6 v2.1 tests and all v2 tests pass.

## What changed from v2
- Contractor class is no longer an input. Each firm gets a financial profile: cash on hand, a nominal (sanctioned) working-capital line, and how much of it is already used. Free credit = nominal x (1 - utilisation).
- Range ends come from public ICRA Nepal rating reports where possible (WC limit 13-50% of revenue, utilisation up to 122%, order book 1.3-8x revenue). Everything else is a labelled assumption range (assumption_log.md, section F).
- Bid qualification checks cash plus **nominal** credit, as bid documents do. The firm that wins can still have little **free** credit.
- Contract duration is now season-aware (68 weeks for the reference project, plus 0-8 weeks float). The old 52-week plan was unreachable with monsoon and festivals, so every contract counted as late, and no parameter set could match the OAG extension figure. This was the main calibration fix.
- Stalled contracts are counted inside "extended" (they have run past their end date).

## Calibration (PRE-2026 period)
Targets from OAG: stalled 16.9% (DoR 355 of 2,106), extended 55.6% (1,632 of 2,937). Tolerances +/-6 and +/-12 points.
- 87 of 1,500 Latin-hypercube parameter sets accepted (80 firms each).
- Only cash on hand is clearly narrowed (accepted cash share about 3-7% low end, 9-22% high end of revenue). Every other accepted range is almost as wide as its prior. **Two targets cannot pin down 13 parameters**, so the results below are conditional on the priors and should be read as comparisons, not forecasts.

## Regimes by free-credit category (87 accepted sets x 80 firms)
| Category | Share | PRE stall | PRE ext. | MID stall | MID ext. | DEC stall | DEC ext. |
|---|---|---|---|---|---|---|---|
| none | 54% | 27% | 70% | 10% | 58% | 6% | 47% |
| limited (<2 wk) | 11% | 20% | 66% | 5% | 52% | 2% | 39% |
| moderate (2-6 wk) | 20% | 6% | 41% | 0% | 32% | 0% | 29% |
| high (>6 wk) | 15% | 1% | 28% | 0% | 26% | 0% | 26% |
| all | 100% | 18% | 58% | 6% | 47% | 3% | 39% |

Median finish: 76 weeks (PRE), 73 (MID), 71 (DEC) against a 68-week programme.

## Nominal vs free credit (firms with a line, PRE-2026)
Rank correlation with stalling: nominal line -0.04, free line -0.42, utilisation at start +0.41, opening cash -0.36.
Stall share by free credit: 0-0.5 wk 27%; 0.5-2 wk 18%; 2-4 wk 7%; 4-8 wk 3%; over 8 wk 0%.

So the sanctioned line that bid evaluation looks at says almost nothing about who stalls. What protects a project is the part of the line still undrawn, plus cash. This supports the user's field point that class (and paper resources) is a weak guide to credit.

## Limits
- Category shares (54/11/20/15%) come from assumed ranges (p_no_line 0.4-0.7, utilisation 0.5-1.22), not an observed Nepal distribution. Run low/base/high scenarios before quoting them.
- Weak identification (above). A third target, such as an average overrun in weeks or a VO share from OAG, would help.
- The rating-report ranges come from 6 large, rated firms. Small unrated firms may sit outside them.
- The MID and DEC regimes use the v2 rule parameters (R1-R11), which are mostly placeholders.
- Order book is sampled but not yet used in the dynamics. No portfolio drain (n_other = 0) in v2.1 runs.
