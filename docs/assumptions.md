# Project B assumption log: payment delay and variation order model

> **Reading this file.** This is the working assumption log, kept since v1. Every parameter has an ID used in the code, a value or range, and a status: **O** observed (published Nepal source, cited), **D** derived from published data, **A** assumed (no source; a range tested by sensitivity), **C** calibrated (an assumed range narrowed by fitting). Most parameters are still **A**. Sections are in the order they were added (A-C for v1, E-K for later versions, D is the change history). Values from the author's own field judgement are marked as such and are not web-sourced data.


Started with v1 (13 Dec 2026). Every parameter in `payment_delay_model_v1.py` carries the ID used here.

**Status key (from v3 design, 13 Dec 2026).** O = observed: read directly from a published Nepal source (cite it). D = derived: computed from published data (say how). A = assumed: no Nepal source, so it is a range tested by sensitivity or scenarios. C = calibrated, added to A when a range was narrowed by fitting to targets. Older labels map as P -> A, R -> A (scenario), S -> O. An assumed value is never reported as a Nepal statistic.

At v1, **every value is P**. When you replace one, change its status, add the source, and note the date. Don't delete old rows: strike them out, so the history stays visible.

## A. Structural assumptions (how the model is built)

| ID | Assumption | Why | Status / to check |
|---|---|---|---|
| A1 | One contractor and one contract, a road or bridge job under a public owner. No subcontractors yet. | Keeps the core loop visible | Planned for v2 |
| A2 | Weekly time step. Delays are whole weeks. | Payments and IPCs work on weekly or monthly cycles | Fine for this purpose |
| A3 | Crew is a "crew-equivalent" bundle of labour and plant, with a single cost rate. | Simplicity | Split labour and equipment if the data allow |
| A4 | Crew is paid daily-wage style, so absent workers (festivals) cost nothing. Overhead is part fixed and part scaling with crew. | Typical of local labour (to verify) | Check with contractors or literature |
| A5 | Crew time goes to base and VO work in proportion to what remains of each. | Neutral default | Alternative: VO first |
| A6 | VO work can be done before formal approval, but can't be certified until approved. | Commonly reported practice (to verify) | Verify against Nepal VO studies |
| A7 | Payment freeze: payments falling due in freeze weeks are held, then released in the first week after. | Simplest fiscal-year representation | Check the FY-end closing and new-FY release rules |
| A8 | The contractor decides crew from a smoothed view of liquidity: cash + unused credit − arrears − buffer + a discounted share of receipts already scheduled. | Standard SD bounded-rationality rule | Note as a modelling choice |
| A9 | Arrears (unpaid wages and suppliers) cost a weekly penalty (F8) and cause extra crew attrition. | Merged from the alternative v1 | The penalty is below the cost of the overdraft, so arrears are still relatively cheap finance |
| A10 | Stall: crew below 5% of plan for 26 weeks running, with nothing left to be paid, is treated as abandonment. | Stops endless runs | The thresholds are placeholders |
| A11 | No liquidated damages, time extensions, price adjustment, or termination. | Scope of v1 | Candidates for v2 |
| A12 | No rework from VOs on completed base work. VOs only disrupt productivity. | Scope of v1 | Candidate for v2 |
| A13 | Retention is held until after completion and isn't released inside the simulation. | Defects liability period lies outside the horizon | OK |

## B. Parameters (all P at v1)

| ID | Parameter | v1 value | Unit | Meaning | Where to look |
|---|---|---|---|---|---|
| C1 | base_scope | 1000 | work units | Normalised contract size | n/a (normalised) |
| C2 | planned_weeks | 52 | weeks | Contract period | Typical DoR / DoLIDAR contract periods |
| C3 | unit_value | 1 | value/unit | Normalisation | n/a |
| C4 | crew_plan | 20 | crew-eq | Crew to meet the plan | Normalised |
| C5 | crew_max | 28 | crew-eq | Site absorption limit | Assumed 1.4 × plan |
| C6 | crew_initial | 6 | crew-eq | Crew present at start | Mobilisation practice |
| K1 | labour_equip_ratio | 0.55 | of value | Crew-related cost | Rate analysis norms (to find) |
| K2 | material_ratio | 0.25 | of value | Materials | Rate analysis norms |
| K3 | overhead_ratio | 0.05 | of value | Site overhead over the planned period | Contractor overhead studies |
| K4 | hire_cost_wk | 0.5 | weekly wages | Mobilisation cost per worker | Assumed |
| K5 | demob_cost_wk | 0.5 | weekly wages | Demobilisation cost per worker | Assumed |
| K6 | overhead_fixed_share | 0.5 | share | Overhead that runs with no crew | Assumed |
| B1 | billing_interval | 4 | weeks | Interval between IPCs | Contract conditions (to verify) |
| B2 | cert_delay | 3 (MC 1–6) | weeks | IPC → engineer's certificate | Contract conditions, surveys |
| B3 | process_delay | 4; reference 6 (MC 2–16) | weeks | Certificate → cash | Reports of ~2 months for large bills (needs primary source) |
| B4 | vo_approval_delay | 8 (MC 4–20) | weeks | Extra wait for VO work | Nepal VO studies (e.g. the Karnali rural roads work) |
| B5 | retention_rate | 0.05 | share | Retention on certificates | Public Procurement Act / Regulations (to verify) |
| B6 | advance_rate | 0 (lever 0.10) | of contract | Mobilisation advance | Procurement rules (to verify) |
| B7 | advance_recovery | 0.20 | of certificate | Advance recovery rate | Contract conditions |
| B8 | advance_delay | 2 | weeks | Start → advance paid | Assumed |
| B9 | fy_freeze | none; reference weeks 27–28 | week of year | Fiscal year-end closing (mid-July) | FY rules, news reports (to verify) |
| B10 | delay_noise | 0 (MC 0.3) | relative | Per-IPC delay randomness | Assumed |
| F1 | opening_cash_wk | 6 (MC 2–10) | weeks of spend | Contractor working capital | Contractor finance surveys |
| F2 | credit_limit_wk | 4 (MC 0–8) | weeks of spend | Overdraft limit | Bank lending practice |
| F3 | cash_buffer_wk | 0.5 | weeks of spend | Minimum cash kept | Assumed |
| F4 | interest_weekly | 0.0025 (MC 0.0015–0.0035) | per week | ≈ 13.9% a year | NRB lending rate data |
| F5 | cover_weeks | 2 | weeks | Crew cost the contractor wants funded | Assumed (behavioural) |
| F6 | receipt_confidence | 0.5 | share | Trust in scheduled receipts | Assumed (behavioural) |
| F7 | perception_time | 4 | weeks | Smoothing of the affordability signal | Assumed (behavioural) |
| F8 | arrears_penalty_weekly | 0.004 | per week | Late fees and supplier price premium on arrears | Assumed (from the alternative v1) |
| W1 | hire_delay | 3 (MC 1–6) | weeks | Time to close a crew gap upwards | Assumed |
| W2 | hire_cap | 4 | workers/week | Labour market limit | Assumed. Migration abroad may tighten it |
| W3 | demob_delay | 2 | weeks | Time to close a crew gap downwards | Assumed |
| W4 | arrears_quit | 0.10 | per week | Extra attrition when wages are unpaid | Assumed |
| W5 | min_window | 8 | weeks | Shortest horizon for schedule pressure | Assumed |
| S1 | start_woy | 40 | week of year | Start, early October (same as v0) | A (scenario) |
| S2–S4 | monsoon onset / peak / tail | 23–24 / 25–36 / 37–39 | week of year | Monsoon phases | DHM monsoon onset and withdrawal records |
| S5–S7 | f_onset / f_peak / f_tail | 0.80 / 0.55 (MC 0.40–0.75) / 0.80 | multiplier | Productivity of the crew on site | Weather-productivity literature, site diaries |
| S8–S9 | Dashain / Tihar weeks | 41–42 / 44 | week of year | Festival timing (moves each year) | Nepali calendar for each year simulated |
| S10–S12 | att_dashain / att_tihar / att_return | 0.40 (MC 0.20–0.60) / 0.60 / 0.85 | share present | Labour absence and return | Contractor interviews, literature |
| S13–S14 | winter weeks / factor | none / 1.0 | — | High-altitude cold season | Only for hill and mountain sites |
| V1 | vo_share | 0 (MC 0–0.30) | of base scope | VO size | Nepal VO studies |
| V2–V3 | vo_start / vo_end | 8 / 40 | week | Window for VO arrivals | Assumed |
| V4 | vo_k | 1.5 (MC 0.5–2.5) | — | Disruption per unit of change intensity | Change-order productivity literature |
| V5 | vo_floor | 0.6 | multiplier | Worst-case disruption | Assumed |
| V6 | vo_window | 8 | weeks | Memory of change intensity | Assumed |
| V7 | vo_batches | 0 (MC 4) | count | Random VO batches | Assumed |
| V8 | blended_vo | False | switch | v0-style VO billing, for comparison only | n/a |

## C. Reference case and Monte Carlo set-up

- Reference case: process_delay 6, vo_share 0.10, FY freeze weeks 27–28, other values as in the table above.
- Monte Carlo: 11 parameters drawn from triangular (low, mode, high) distributions (the MC ranges above). Per-IPC delay noise is 0.3, and VOs arrive in 4 random batches. Seed 42 and 500 runs by default.
- Policy levers are compared with the same random draws (common random numbers), so differences between levers aren't sampling noise.

## E. v2 parameters (rules regimes and contractor population), added 2026-12-13

Rule sources are listed in the design doc "Project B: Nepal rules and contractor population design". S = sourced from secondary reports (to verify against the gazetted text). P = placeholder.

| ID | Parameter | Value | Status | Note |
|---|---|---|---|---|
| R1 | pay_deadline_wk | DEC: 30 days | O | Dec 2026 ordinance (news) |
| R2 | deadline_compliance | DEC: 0.6 (swept 0–1) | A | The main experiment |
| R3 | vo_tiers | PRE: 12 wk flat. MID/DEC: ≤5% 2 wk, ≤10% 3 wk, ≤15% 4 wk, otherwise 8 wk | Tiers O, weeks A | Jul 2026 PPA amendment |
| R4 | budget_hold_prob | PRE 0.30, MID/DEC 0.10 | A | Budget-assurance rule from May 2026 |
| R5 | advance_rate | 0.10 | A (cap 20% O) | |
| R6 | advance_diversion | PRE 0.15, MID/DEC 0 | A | Criminal penalty for misuse from Jul 2026 |
| R7 | perf_security | 0.05 | O for Dec 2026, A before | |
| R8 | workload_cap | DEC only | O (rule), cap A | Dec 2026 ordinance |
| R9 | nrb_relief | MID/DEC | O | NRB, Jul 2026 |
| R10 | extension_rule | MID/DEC | O (rule) | 15th amendment, Jul 2026 |
| R11 | max_bid_discount | PRE 0.40, MID/DEC 0.30 | O (30%) | Not yet used in the dynamics |
| P1–P2 | LD rate / cap | 0.05%/day, 10% | A (**not verified**) | Commonly cited; check PPR and the SBD |
| P3 | term_threshold | 0.5 progress | A | Built on the 50% extension rule |
| P4, P8 | other-site cash sd / persistence | 1.0 wk per contract, 0.9 | A | |
| P5–P6 | squeeze after / cut | 4 wk, 50% | A | |
| P7, P12 | hold release week / hold window | week 33 / weeks 16–28 | A | |
| P9 | term_enforce | 0.5 | A | |
| P10 | ld_enforce | 0.3 | A | |
| P11 | guarantee_margin | 0.25 | A | |
| P13 | monsoon_crew_share | 0.6 | A | |
| Q1 | class shares A/B/C/D | 5/10/25/60% | A | Use FCAN/DUDBC counts |
| Q2 | class mean firm strength | 1.0/0.4/−0.2/−0.7 | A | |
| Q3 | project value / capital | A,B 3–8; C 3–9; D 3–10 | A | |
| Q4 | P(credit line) | 0.95/0.85/0.60/0.30 | A | |
| Q5 | credit line median (wk) | 6/4/3/1.5 | A | |
| Q6–Q7 | lending rate | 9.5% + 1–4 pt premium | A | Check NRB average lending rate |
| Q8–Q9 | other contracts (mean) / cap | 4/3/2/1, cap 3/2/1/1 | A | |
| Q10–Q11 | liquid share of capital / copula loading | 0.25–0.65 / 0.7 | A | |
| — | class capital bands | A ≥20, B 10–20, C 5–10, D 0.3–5 NPR M | O (law firm) | Verify against the Construction Business Rules 2056 |

## F. v2.1 parameters (credit from collateral and turnover), added 2026-12-13

Standing rule: web-sourced data only, no interviews or elicitation. O = range end taken from a public rating report (ICRA Nepal; see data/rating_reports_extract.csv, 6 reports, not a sample). A = assumption, given as a range and calibrated. Class is no longer an input.

| ID | Parameter | Range | Status | Note |
|---|---|---|---|---|
| P14 | guarantee_on_separate_limit | True in v2.1 | O (structure) | Rating reports show guarantees on separate non-fund-based limits |
| P15 | supplier_credit_weeks | 4–15 | Upper O, lower A | Creditor days >100 in one report |
| P16 | contract_weeks | season-aware programme (68 wk) + float | A | Plan of 52 wk at full productivity is not achievable with monsoon and festivals |
| T1 | wc_limit_share (WC limit / revenue) | 0.13–0.50 | O | Kalika 0.13, Binita 0.33, Shiva Shakti 0.50 |
| T2 | utilisation of line at start | 0.50–1.22 | Upper O, lower A | Rabina 1.22, Manokamana 1.11 |
| T3 | order book / revenue | 1.3–8 | O | Rabina 1.3x to Binita 8x (not yet used in dynamics) |
| T4 | cash on hand / revenue | 0.02–0.15 (firm draws ±50% around set value) | A | |
| T5 | p_no_line | 0.40–0.70 | A (scenario) | Share of winning-eligible firms with no bank line |
| T6 | cf_req_weeks | 2–10 | A (structure O) | Bid documents check cash + sanctioned credit, not free credit |
| T7 | process_delay, cert_delay | 2–10, 1–6 wk | A | PRE-2026 period |
| T8 | vo_share, p_vo | 0–0.25, 0.4–1.0 | A | p_vo = share of contracts with any VO |
| T9 | budget_hold_prob, advance_diversion | 0.1–0.5, 0–0.3 | A | PRE-2026 only; later regimes keep R4/R6 |
| T10 | arrears_quit | 0.02–0.10 per wk | A | |
| T11 | float_weeks | 0–8 | A | |
| — | Free credit = nominal × max(0, 1 − utilisation) | | A (structure) | What bids check (nominal) differs from what protects (free) |
| — | Credit categories (free credit, weeks of spend) | none 0; limited <2; moderate 2–6; high >6 | A | Shares come out of the sampler, not input |
| — | Targets | stalled 16.9% ±6 pt; extended 55.6% ±12 pt | O (OAG) | Stalled: DoR 355/2,106 (OAG 63rd annual report (published 15 May 2026; confirmed: same report gives Rs 54.1 m of unforfeited guarantees in both Ratopati and Kantipur)). Extended: 1,632/2,937 (OAG, reported 2014). Stalled contracts counted as extended (A) |

## G. v3 inputs found so far (design stage, not yet in code)

| ID | Input | Value | Label | Source |
|---|---|---|---|---|
| G1 | DoR arrears / budget | NPR 27.79 bn, ~20.9% | O | New Business Age, newbusinessage.com/Articles/view/14379 (new calibration target) |
| G2 | Federal capital budget, FY 2025/26 | original 407.89 bn, revised 243.30 bn, 46.8% of original spent | O | Kathmandu Post, 17 Jul 2026 |
| G3 | Capital spent after 11 months, FY 2025/26 | 132.67 of 407.88 bn (32.5%) | O | NRB macroeconomic report (user) |
| G4 | Share of capital spending in the last month | over 40% | O | World Bank feature, 13 Mar 2026 |
| G5 | Monthly release profile | from cumulative series | D | FCGO daily budgetary analysis page, NRB monthly reports |
| G6 | Provincial capital spending, FY 2025/26 | 54.1-72.2%, mean 61.3% | O | Kathmandu Post, 4 Aug 2026 |
| G7 | Local-level capital spending | not found | A (scenario) | |
| G8 | Liability carry-over rule | prior-year liabilities paid first | O (case report), verify in rules | Postal Highway case, New Business Age |
| G9 | Interest on late payment | 7% claimed; 28-day limit cited | A (unverified) | New Business Age (two articles) |
| G10 | Construction input price index weights | materials 70.5%, labour 29.5% | O | NSO via Himal Press |
| G11 | Construction input inflation, FY 2025/26 | 1.94% (materials 1.34%, wages 2.92%) | O | NSO via Himal Press |
| G12 | DoR contract value signed in June | 45% (NPR 8.96 bn) | O | OAG 63rd report via Ratopati (auto-translated) |
| G13 | Pre-2026 bid discount distribution | not yet extracted | A until e-GP awards are extracted | bolpatra.gov.np award notices |
| G14 | Allocation share, mid-year cut chance, terrain profiles, compensation chance | ranges | A | |

Sources not used as a statistical basis: World Bank Enterprise Survey 2023 (only 2 construction firms in the Nepal sample; background only); NRB construction credit 190.17 / 202.96 / 208.00 bn (Jul 2022/23/24; scale check only).

## H. v3.0 budget chain (in code from 14 Dec 2026)

| ID | Parameter | Range | Accepted (8 sets) | Label | Note |
|---|---|---|---|---|---|
| B1 | alloc_share | 0.5-1.2 | 0.69-0.88 | A, C | Allocation / (planned work this FY + carried liabilities) |
| B2 | cut_prob | 0.1-0.8 | 0.24-0.78 | A | Chance of a mid-term cut (January, week 3) |
| B3 | cut_frac | 0.1-0.4 | 0.24-0.39 | A (upper O) | Federal capital budget cut 40% in FY 2025/26 |
| B4 | last_month_share | 0.30-0.45 | 0.30-0.41 | D | 31% (FY 2025/26 NRB + Kathmandu Post) to >40% (World Bank) |
| B5 | release_k | 1.0-2.5 | 1.27-2.45 | D | Fitted shape of release before the last month |
| B6 | front_release | 0.2-1.0 | 0.42-0.96 | A | Spending curve mixes release with work timing |
| B7 | ~~informal_wk~~ | ~~0-10 weeks~~ | | | Replaced 14 Dec by B10 |
| B10 | family credit by size | small 3 mo; medium 1-2 mo; large 0 | | A (author field judgement, not web data) | Months x 52/12 weeks of this project's spend |
| B13 | large-firm cash share | 10-20% of revenue | | A (author field judgement) | Wages paid from own cash |
| B14 | large-firm supplier credit | 10-15 weeks | | O upper (creditor days >100, ICRA) / A lower | |
| B11 | large_share_lined | 0.2-0.5 | 0.22-0.47 | A | Firms with a bank line that are large; small = no line |
| B12 | budget-assurance rule (R4 in chain) | MID/DEC: half the allocation gap closed, cut chance x1/3 | | A | Swept 0-100% |
| B8 | FY start / review week | 29 / 3 | | O | Shrawan 1; mid-term review |
| B9 | June signing share | 45% | | O | OAG 63rd via Ratopati; start = June + 4 wk mobilisation (A) |
| T12 | carried / allocation target | 20.9% +/- 7 pt | | O (proxy) | DoR arrears / budget |

## I. v3.0b (in code from 14 Dec 2026)

| ID | Item | Value / range | Label | Note |
|---|---|---|---|---|
| H1 | Full spending authority from FY start | rule | O | FPFRR Rule 28; World Bank 2025 p.17 |
| H2 | Quarterly treasury cash, rationed | ration_max 0-0.5; Q4 relief 0.2-1; catch-up 0-1 | Rule O; values A | World Bank 2025 pp.16-17 (revenue 25% short FY 2023/24; Q4 borrowing ~40%) |
| H3 | Mid-year cut | one government draw per FY; head size x U(0.5,1.5) | Rule O; values A | FPFRA cl. 21 |
| H4 | Payment queue | liabilities, then priority, then longest wait | A (to verify) | |
| H5 | FY lapse of cash and authority | rule | O (to verify) | |
| H6 | Foreign-funded Q3-Q4 withholding | ff_withhold 0.2-0.8; foreign share by head 0-30% | Rule O; values A | World Bank 2025 p.17 |
| H7 | Budget heads | 8 contracts each; DoR, DUDBC, DWSSM, DoWRI, provincial, local mixes | A | 8 = Postal Highway office case |
| H8 | Project types | durations, cost shares, monsoon factors, size | A | Replace with e-GP awards and agency norms |
| H9 | Family credit channel | no interest, no squeeze, repaid first | A | |
| H10 | Supplier cut | cash-only for 26 weeks after 8 weeks of arrears | A | |
| H11 | june_share | 0-45% of contracts start in July | A | 45% is a share of value (O), not of count |
| H12 | Held-out checks | extension 56%; last-month share ~30%; execution federal ~60%, provincial ~70%, local <70% | O | Not fitted |

## J. v3.2 (in code from 14 Dec 2026)

| ID | Item | Range / value | Label | Source or note |
|---|---|---|---|---|
| J1 | unready share of appropriation | 0.1-0.5 | A | Projects not ready (land, design, procurement); World Bank 2025 lists these causes |
| J2 | late_spend (share of unready money spent in the last month) | 0-0.8 | A | June-signed contracts' advances, land compensation, year-end purchases |
| J3 | Ashadh rush | weeks 24-27; delay multiplier 0.3-1.0; extra bill at week 24 | A | |
| J4 | Overhead and profit in estimates | 15% | O | Municipal rate analysis FY 2081/82 ("Contractor's Overhead 15%") |
| J5 | estimate_premium (estimate above market cost) | 0-0.3 | A | |
| J6 | disc_max (deepest winning discount) | 0.15-0.45 | A | 15-30% "low" per a 42-person survey (background only, not used as data) |
| J7 | 2026 bid rule | bids >30% below excluded; award nearest the average | O | Kathmandu Post, 16 Jul 2026 |
| J8 | Winning discount draw | PRE: U(0.5,1) x disc_max; 2026: U(0.25,0.75) x min(disc_max,0.3) | A | |
| J9 | cost_growth | 2-8% a year | O low (NSO +1.94% FY 2025/26) / A high | |
| J10 | Price adjustment | contracts >12 months; beyond 10% change; cap 25% | O | PPA s.55; PPR r.119(3) (Niti Partners guide) |
| J11 | rework_share | 0-5% | A | |
| J12 | sub_share (pay-when-paid) | 0-30% of labour/equipment cost | A | |
| J13 | Fitted targets | stall 16.9%, arrears 20.9%, last-month share 30%, federal execution 60% | O | Extension (56%) held out |
| J14 | Scenario ranges | family credit x0.5/1/1.5; large-firm cash 5-10/10-20/20-30%; no-line share 70/55/40% | A | Author-judgement inputs tested as a limitation |
| - | Stall rates by ministry with totals | not found | | Only counts: CIAA 2019 overdue 906 / 442 / 326; OAG 63rd: 118 contracts ended FY 2081/82 |

## K. v3.3 (in code from 14 Dec 2026)

| ID | Item | Value | Label | Source / note |
|---|---|---|---|---|
| K1 | Contract period | programme x dur_slack, rounded up to whole 26-week blocks | D | Notices give round periods: 730 days for road packages of 6.4, 6.7 and 16 km (ADB RCIP-AF, Bagmati, Jul 2023); 3.5 years for the 70 km Narayangadh-Hetauda upgrade (Kathmandu Post, 10 Sep 2026). Same period for a 2.5x length difference means the period is a round norm, not a schedule |
| K2 | dur_slack | 0.8-1.3 | A | Owner's period relative to the season-aware programme, before rounding |
| K3 | grace_weeks | 0-8 weeks | A | Overrun not counted as a formal extension (e.g. absorbed by LDs or a completion date at substantial completion). Not sourced |
| K4 | Extension target | 55.6% (1,632 of 2,937), tolerance 8 points, FITTED | O | OAG annual report, reported Apr 2014 (Sharesansar/Kathmandu Post); 15 agencies, all types, year before 2014. Older and wider than the DoR stall target: a known mismatch |
| K5 | Extended >100% of the original period | 19.8% (581 of 2,937), HELD OUT | O | Same report; bands: up to 50% 535, 51-100% 516, >100% 581 |
| K6 | Stalled / terminated / unfinished contracts | counted in the >100% band | A | OAG 63rd: 782 contracts with up to 300% extension still unfinished |
| K7 | Parameter screen | sampled if max Spearman >= 0.15 with any v3.2 target or extension; others fixed at medians of the 15 v3.2 common-seed fits | D | From outputs_v3_2/v3_2_calibration.csv |
| K8 | Focused ranges | estimate_premium 0.10-0.30, alloc_share 0.65-1.0, unready 0.15-0.50, late_spend 0.15-0.80 | D | Span of the v3.2 fits, slightly widened (sequential calibration) |
| K9 | 2026 bid-rule effect | none / half / full (discount = (1-w) x pre-2026 draw + w x rule draw) | A | Replaces the single assumed effect (J8) in scenario reporting |
| K10 | Family credit sweep | small firms 0-3 months; medium m/3 x 1-2 months; large none | A | Author field judgement, not web data; headline sensitivity |
| K11 | Buildings, water, irrigation | scenario results only | - | No stall, extension or arrears target by agency found on the web |

## D. Change history

| Date | Change |
|---|---|
| 2026-12-13 | Log created with v1. All values are placeholders. |
| 2026-12-13 | Merged from the alternative v1: F8 arrears penalty, V8 blended-VO switch, input validation, monotonicity tests. |
| 2026-12-13 | v2: regimes (R), project extras (P), contractor population (Q) added. All placeholders unless marked S. |
| 2026-12-13 | v2.1: class removed as a credit input; firm financial profiles (T), qualification on nominal resources, P14–P16, ABC calibration to OAG targets (87 of 1,500 sets accepted). |
| 2026-12-13 | Labels changed to O / D / A (observed, derived, assumed). Section G: v3 inputs found at design stage. Stall-target report number flagged for checking. |
| 2026-12-14 | v3.0: budget chain (B1-B9), informal credit, third target; scope fixed to roads and bridges at all three levels. |
| 2026-12-14 | B7 replaced by size-based family credit (B10, author judgement) and B11; budget-assurance rule acts on the chain (B12). Large firms' buffer open. |
| 2026-12-14 | Large firms: own cash (B13) and supplier credit (B14), author judgement. |
| 2026-12-14 | v3.0b: budget heads, treasury cash, payment queue, separate credit channels, all project types; release curve (B4-B6) removed. Calibration: 22 of 1,000 sets survive repeats; last-month and execution checks fail. |
| 2026-12-14 | v3.2: readiness, Ashadh rush, discounts and estimate premium, cost index and price adjustment, rework, subcontracting; 4 fitted targets; stall target confirmed as OAG 63rd report. |
| 2026-12-14 | v3.3: contract periods from bid notices (K1-K3), extension fitted (K4), >100% band held out (K5), parameter screen and focused ranges (K7-K8), bid-rule and family-credit sweeps (K9-K10). |
