# Methodology

This document explains how the model is built, what each part represents, and how it is tested and calibrated. Parameter IDs in square brackets (for example [B3]) match [`assumptions.md`](assumptions.md).

**Status.** The model is a research prototype. The v1 single-contract model uses placeholder values throughout. The v3 models use assumed ranges, narrowed for a few parameters by fitting to five aggregate Nepal targets. Nothing here has yet been validated against project-level Nepalese construction data.

## 1. Research problem

Public construction contracts in Nepal are frequently delayed, extended or stalled. Late payment by the client is widely blamed, but it interacts with other features of the system: thin contractor working capital, variation orders, the monsoon, festival labour absence and a fiscal year that ends in mid-July with heavy year-end spending. The aim is to represent these mechanisms explicitly, so their separate and combined effects can be explored.

## 2. Research approach

| Component | Approach |
|---|---|
| Research problem | Construction payment delays and contractor liquidity in Nepal's public works |
| Modelling approach | System dynamics (stocks, flows, delays, feedback loops), extended in v2+ with a sampled population of contractors and contracts |
| Simulation method | Discrete-time simulation with a 1-week step (explicit Euler-type update of every stock once per week) |
| Model components | Work (base and VO), billing and certification pipeline, payment queue and budget, contractor cash, bank loan, family and supplier credit, arrears, workforce, seasonal productivity |
| Scenario analysis | Payment lags, VO shares, fiscal-year freezes, policy levers, pre- and post-2026 rule regimes, bid-rule effect, family credit levels |
| Sensitivity analysis | One-at-a-time (tornado), Monte Carlo with Spearman rank correlations, headline sweeps |
| Calibration | Latin hypercube sampling with rejection (approximate Bayesian computation) against aggregate targets, using common random numbers and repeat seeds |
| Verification | Accounting identities checked every week of every run, extreme-condition tests, monotonicity tests |
| Validation | Held-out checks against observations not used in fitting. Full validation against project-level data is still to do |

Why system dynamics? The problem is driven by feedback: late payment reduces cash, which reduces the crew, which reduces progress and therefore billing, which reduces cash again. Delays (certification, processing, hiring) and accumulations (arrears, unpaid bills) are central. These are exactly what stock-and-flow models represent well.

## 3. Conceptual framework

![Conceptual framework](conceptual_framework.png)

Source: [`conceptual_framework.dot`](conceptual_framework.dot) (Graphviz). The diagram is a conceptual summary of the coded mechanisms, not a verified one-to-one map of every equation.

| Loop | Type | Mechanism | Added in |
|---|---|---|---|
| R1 Liquidity spiral | Reinforcing | Late pay → less cash → fewer crew → less progress → less billed → less cash | v1 (steps 2-8 below) |
| R2 Arrears | Reinforcing | Cash shortfall → unpaid wages → extra crew attrition [W4] → less progress | v1 step 7 |
| R3 Finance cost | Reinforcing | Loans and arrears → interest [F4] and penalties [F8]; in v3.0b suppliers go cash-only after 8 weeks of arrears | v1 (step 6); supplier rule in v3.0b |
| B1 Catch-up | Balancing | Behind schedule → higher crew target, limited by site capacity and affordability | v1 step 7 |
| B2 Budget constraint | Balancing | More billing → more bills queued against a fixed appropriation and quarterly cash → longer payment waits | v3.0b |

## 4. Model structure

### 4.1 Single contract (v1, the core)

One contractor, one contract, weekly step, horizon 400 weeks. Work is in normalised units (base contract = 1,000 units, each paid 1 value unit). Money is often reported in "weeks of planned spending".

Each week *t* the model updates, in this order:

1. **Variation orders.** VO scope arrives as a separate stock (evenly or in random batches) [V1-V7]. Recent change intensity reduces productivity:
   `disruption = max(vo_floor, 1 − vo_k × VO arrivals over last vo_window weeks / base scope)`.
2. **Progress.**
   `present crew = crew × attendance(week of year)` (Dashain, Tihar and return weeks [S8-S12])
   `capacity = present crew × productivity per worker × season factor(week of year) × disruption` (monsoon onset, peak and tail [S2-S7])
   `progress = min(remaining work, capacity)`, shared between base and VO work in proportion to what remains.
3. **Billing.** An interim payment certificate (IPC) is raised every [B1] weeks. Base work enters the certification queue with delay [B2]; VO work waits an extra approval delay [B4].
4. **Certification.** Retention [B5] and advance recovery [B7] are deducted; the net amount enters the payment queue with processing delay [B3].
5. **Payment.** Cash due in fiscal-freeze weeks [B9] is held and released after the freeze.
6. **Costs.** Wages for crew present (daily-wage assumption), materials per unit done, overhead (part fixed [K6]), interest on the loan [F4] and a penalty on arrears [F8].
7. **Crew decision.** The contractor compares the crew it needs (schedule pressure, capped by site capacity [C5]) with the crew it can afford:
   `liquidity = cash + unused credit − arrears − buffer + receipt confidence × payments due soon − fixed overhead`
   `affordable crew = liquidity / (cost per worker × cover weeks)`
   The contractor reacts to a smoothed view of affordability (first-order smoothing, time [F7]). Crew moves towards the target with hiring delay [W1] and cap [W2], or demobilisation delay [W3]. Wage arrears add extra attrition [W4].
8. **Settlement.** Receipts come in; arrears and this week's costs are paid; the contractor borrows up to its credit limit [F2] to keep a cash buffer [F3]; anything still unpaid becomes arrears; surplus cash repays the loan.
9. **Stall rule.** If crew stays below 5% of plan for 26 weeks with nothing left to be paid, the contract is counted as stalled (abandoned).

### 4.2 Population and policy regimes (v2, v2.1)

Many contracts are simulated, each with a sampled contractor. Firm size is right-skewed. Credit is drawn from cash and working-capital ranges taken from public ICRA Nepal rating reports ([`../data/rating_reports_extract.csv`](../data/rating_reports_extract.csv)); licence class is not used, because it is only weakly linked to financial strength. Policy regimes (pre-2026, mid-2026, December 2026) change payment and VO rules, with compliance probabilities.

### 4.3 Budget chain and project portfolio (v3.0 to v3.3)

- **Budget heads.** Several contracts share one appropriation, quarterly treasury cash and a payment queue (liabilities first, then priority). One government-wide mid-year cut is drawn per fiscal year. Unpaid bills at fiscal-year end are carried forward as liabilities.
- **Credit channels.** Bank line, family credit (no interest, repaid first; small firms only, an author assumption) and supplier credit (withdrawn after long arrears).
- **Project types and levels.** Roads, bridges, buildings, water supply and irrigation, with assumed season-aware programme curves; federal, provincial and local clients; foreign-funded contracts can lose late-year cash.
- **Spending readiness (v3.2).** Unready share of the appropriation, late spending and an Ashadh billing rush, needed to reproduce year-end bunching.
- **Bids and costs (v3.2).** Bid discount, estimate premium, cost growth (NSO index), price adjustment, rework and pay-when-paid subcontracting.
- **Contract periods (v3.3).** Period = programme × slack, rounded up to whole 6-month blocks, with a grace period before an overrun counts as an extension.

## 5. Scenario and sensitivity analysis

- **Deterministic scenarios (v1):** payment lags of 4 to 24 weeks, VO shares of 0-20%, fiscal-year freeze with and without carry-over.
- **One-at-a-time sensitivity (v1):** each uncertain parameter set to its low and high value around a reference case ([figure](../results/figures/fig3_sensitivity_tornado.png)).
- **Monte Carlo (v1):** 500 runs with triangular parameter distributions, per-IPC delay noise and random VO batches; Spearman rank correlation of each parameter with finish week ([figure](../results/figures/fig4_montecarlo_finish_weeks.png)).
- **Policy levers (v1):** processing cap, fast VO approval, no freeze and a mobilisation advance, compared using common random numbers ([figure](../results/figures/fig5_policy_levers.png)).
- **Regimes and bid rule (v3.3):** pre-2026 vs mid- and December-2026 rules, with the bid-rule effect swept at none, half and full ([figure](../results/figures/fig6_v3_3_policy_regimes.png)).
- **Family credit (v3.3):** 0 to 3 months of spending for small firms ([figure](../results/figures/fig7_v3_3_family_credit.png)).

## 6. Verification, calibration and validation

**Verification (is the code doing what it says?).** Every run checks, every week, that work, the billing pipeline and the cash balance add up (maximum error about 1e-12). Extreme-condition tests include: unlimited cash makes payment delay irrelevant; a client who never pays leads to a stall without negative cash; no seasons and full resources finish exactly on plan. Monotonicity tests check, for example, that longer processing delays never finish earlier and more credit never finishes later. During development, each new version re-ran all earlier test suites.

**Passing these tests does not show that the model represents real Nepalese projects.** It only shows that the model is internally consistent and behaves sensibly at the extremes.

**Calibration (v3.x).** Parameter sets are drawn by Latin hypercube sampling. A set is kept if its mean over 5 fresh random seeds matches every target within a tolerance. Targets (DoR roads, pre-2026 rules):

| Target | Observed | Source | Use in v3.3 |
|---|---|---|---|
| Contracts stalled | 355 of 2,106 (17%) | OAG 63rd annual report (2026) | Fitted |
| Arrears / budget | about 21% | Department of Roads budget data | Fitted |
| Last-month share of capital spending | about 30% | Federal spending, FY 2025/26 | Fitted |
| Federal execution | about 60% | World Bank (2025) | Fitted |
| Contracts extended | 56% of 2,937 | OAG, reported 2014 | Fitted |
| Extended by more than 100% | 20% | OAG, reported 2014 | Held out (passes) |

Only 10 of 10,000 sets are kept, and only a few parameters are narrowed (allocation share, bid discount, estimate premium, contract slack, grace). The fit relies heavily on family credit, which is the author's assumption, not a web-sourced value.

**Validation still to do.**
1. Find more independent web-sourced data (agency-level stall counts, payment processing times, contractor finance) to replace assumed ranges and provide out-of-sample checks.
2. Rebuild a published system dynamics model of construction payment delays and compare behaviour.
3. Test the payment-queue order against Nepal's financial procedure rules.

## 7. Data policy

All data come from publicly available web sources. No interviews, surveys or expert elicitation are used. Values with no source are given as bounded ranges and tested by sensitivity analysis, and they are labelled as assumptions (A) in [`assumptions.md`](assumptions.md). Values based on the author's own field judgement are labelled as such and are never reported as Nepal statistics.
