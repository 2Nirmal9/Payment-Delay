# Project B v3.3 results: fixing the limits of v3.2

Run: `python3 payment_delay_model_v3_3.py --lhs 10000 --outdir outputs_v3_3` (console in `outputs_v3_3_console.txt`; family sweep rerun in `outputs_v3_3_family_console.txt`). All earlier test suites pass, plus 7 new v3.3 tests.

## What changed

| Limit in v3.2 | Change in v3.3 | Label |
|---|---|---|
| Extension 94% vs 56% observed (held out) | Contract period = season-aware programme x slack (0.8-1.3), rounded up to whole 6-month blocks. Overruns within a grace period (0-8 weeks) are not counted as extensions. Extension is now a **fitted** target. The share extended by more than 100% is **held out**. | Rounding D; slack and grace A |
| Only 5 sets survived; results rested on a few points | 15 parameters with little influence (max Spearman < 0.15 with any v3.2 target) are fixed at their v3.2 fit medians. 13 are sampled, plus slack and grace, and 4 use focused ranges from the v3.2 fits. 10,000 sets. A set is kept if its **mean over 5 fresh seeds** (160 contracts) fits every target. | D |
| One assumed effect of the 2026 bid rule | Swept at no, half and full effect | A |
| Family credit only tested at x0.5 / 1 / 1.5 | Headline sweep: 0 to 3 months for small firms, medium firms scaled in proportion | A (author field judgement) |

**Sources for contract periods.** Bid notices give round periods:
- 730 days for Bagmati road packages of 6.4, 6.7 and 16 km ([ADB notice, Jul 2023](https://www.adb.org/node/899436));
- 3.5 years for the 70 km Narayangadh-Hetauda upgrade ([Kathmandu Post, Sep 2026](https://kathmandupost.com/national/2026/09/10/nepal-invites-international-bids-for-narayangadh-hetauda-upgrade)).

The same period covers a 2.5-fold difference in length, so the period is a round norm rather than a schedule. That is why the model rounds up.

**Extension target.** [Sharesansar / Kathmandu Post, Apr 2014](https://www.sharesansar.com/newsdetail/56pc-of-dev-project-contracts-extended-last-fiscal-year), from the OAG annual report: 1,632 of 2,937 contracts across 15 agencies were extended. By how much:
- up to 50%: 535 contracts;
- 51-100%: 516;
- more than 100%: 581.

## 1. Calibration (DoR heads, pre-2026 rules)

- 10,000 sets were run.
- 186 fit the four v3.2 targets on the common seed, and 48 also fit extension.
- **10 sets are kept**: the mean over fresh seeds fits all five targets. Under the stricter v3.2 rule (fit in 3 of 5 single seeds) only 2 would be kept. A single world has only 32 contracts, so one contract moves the stall rate by 3 points, and that rule rejected sets for noise.

| Measure | Model, median [P10-P90] across kept sets x seeds | Observed | |
|---|---|---|---|
| Stalled | 19% [12-22%] | 17% | fitted |
| Arrears / budget | 17% [12-25%] | 21% | fitted |
| Last-month share of spending | 28% [24-34%] | 30% | fitted |
| Federal execution | 59% [54-66%] | 60% | fitted |
| Extended | 56% [47-69%] | 56% | fitted (was 94%) |
| Extended by >100% | 19% [12-25%] | 20% | **held out: passes** |

**What the data pin down:**
- contract slack 0.92-1.04: periods are set close to a realistic programme, then rounded;
- disc_max 0.23-0.34;
- estimate premium 0.17-0.28;
- allocation share 0.79-0.95;
- grace 2.6-6.5 weeks.

Budget cut size, cut probability and foreign-fund withholding are not identified (they narrowed by 10% or less).

## 2. Regimes and the 2026 bid rule (all types, 10 heads)

Stall share, median across kept sets:

| | Pre-2026 | MID, rule none | MID, half | MID, full | DEC, rule none | DEC, half | DEC, full |
|---|---|---|---|---|---|---|---|
| All | 10% | 6% | 2% | 0% | 5% | 1% | 0% |
| Road | 10% | 6% | 1% | 0% | 4% | 0% | 0% |
| Bridge | 22% | 11% | 0% | 0% | 11% | 0% | 0% |
| Building (scenario) | 3% | 0% | 0% | 0% | 0% | 0% | 0% |
| Water (scenario) | 7% | 4% | 0% | 0% | 4% | 0% | 0% |
| Irrigation (scenario) | 16% | 16% | 11% | 0% | 11% | 5% | 0% |

- **Payment rules alone** (rule none) cut stalls by about half: 10% to 5-6%. Everything beyond that depends on how far the bid rule actually raises winning margins. The 0% figure in v3.2 was the full-effect case.
- **Buildings, water and irrigation are scenario results.** No agency-level stall or extension denominator was found on the web.
- **Large firms stall most** (32% pre-2026), against medium 9% and small 2%. This comes from the author-judgement inputs: small firms get 3 months of family credit and large firms none. It is not an observed pattern.

## 3. Family credit (headline sensitivity)

Chart: `outputs_v3_3/v3_3_family_credit.png`. Pre-2026 rules, all types.

| Family credit for small firms | All firms | Small firms | Medium firms |
|---|---|---|---|
| 0 months | 51% | 58% | 51% |
| 1 month | 34% | 24% | 39% |
| 2 months | 21% | 6% | 27% |
| 3 months (as coded) | 15% | 0% | 17% |

- **Threshold:** the steepest fall is between 0.5 and 1 month. The stall share halves by 1.5 months, and the gains flatten from about 2 months.
- **Without family credit, about half of contracts stall.** The calibrated stall rate depends on this unsourced input more than on any other.
- **Seed noise:** the same setting gives 10-15% across different random seeds (160 contracts per set), so differences under about 5 points are not meaningful.

## 4. Predictors of stalling (pre-2026, rank correlation)

| Predictor | Rank correlation |
|---|---|
| Weeks waiting for funds | +0.45 |
| Family credit | -0.28 |
| Bid discount | +0.16 |
| Contract period | -0.03 |

## Remaining limits

1. **Target timing and scope.** The extension target is from a 2014 report covering 15 agencies of all types. The stall target is DoR only, for FY 2081/82. Both are matched with DoR heads.
2. **Grace period and slack** are assumed and not sourced. Only their combination is constrained, through the extension target.
3. **Family credit** (author field judgement) drives the level of stalls. Results should be shown as a curve, not a point.
4. **Large firms** stalling more than small firms is an artifact of the inputs. It should not be reported as a finding.
5. **Only 10 sets are kept.** The ranges above are across those 10 sets.
