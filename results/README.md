# Results

All figures were produced from model runs (plotted with matplotlib); none are illustrative mock-ups. Numbers below come from those runs and from the console logs in [`console_logs/`](console_logs/).

**How to read these results.** Figures 1-5 come from the v1 single-contract model with **placeholder parameters**: they show how the model behaves, not what happens on real Nepalese projects. Figures 6-7 come from v3.3, whose inputs are mostly **assumed ranges** fitted to five aggregate targets; they are scenario results, not forecasts.

## 1. Planned vs simulated progress (v1)

![Progress](figures/fig1_progress_planned_vs_simulated.png)

A 52-week contract finishes in week 60 with a short payment lag. With a 6-week processing delay, 10% variation orders and a fiscal-year freeze it finishes in week 91. With a 24-week lag the contractor runs out of liquidity and the contract stalls at about 74% complete. Progress flattens each monsoon and around Dashain.

## 2. Contractor cash flow (v1)

![Cash flow](figures/fig2_contractor_cash_flow.png)

Opening cash is used up within about 10 weeks. After that the contractor lives at its credit limit, and every late payment shows up as unpaid wages and suppliers. With a 24-week lag the arrears never clear.

## 3. One-at-a-time sensitivity (v1)

![Tornado](figures/fig3_sensitivity_tornado.png)

Processing delay, opening cash, credit limit, VO share and monsoon productivity can each tip the reference contract into stalling. The response is strongly non-linear: a threshold, not a gradual slope.

## 4. Monte Carlo (v1, 500 runs)

![Monte Carlo](figures/fig4_montecarlo_finish_weeks.png)

Median finish is week 132 (planned 52); 36% of runs stall. Rank correlation with finish week: opening cash −0.57, processing delay +0.44, credit limit −0.43, VO share +0.25. The stall share is high because the placeholder ranges are wide and v1 has no recovery after insolvency.

## 5. Policy levers (v1)

![Policy levers](figures/fig5_policy_levers.png)

Capping payment processing at 2 weeks has the largest single effect (stalls 36% → 11%). Removing the fiscal-year freeze alone does little. All four levers together cut stalls to 3%.

## 6. Pre- and post-2026 rules (v3.3)

![Regimes](figures/fig6_v3_3_policy_regimes.png)

The 2026 payment rules alone roughly halve stalls (10% → 5-6%). Anything below that depends on how much the bid rule raises winning margins, which is unknown and swept from none to full.

## 7. Family credit (v3.3)

![Family credit](figures/fig7_v3_3_family_credit.png)

Without family credit about half of contracts stall; the share halves by 1.5 months and flattens from about 2 months. Because this input is the author's assumption, the calibrated stall level depends heavily on an unsourced value. This is the main limitation of the current version.

## Files

| Path | Contents |
|---|---|
| `figures/` | Figures above |
| `v1/` | v1 reference-case time series and 500 Monte Carlo runs |
| `v3_3/` | Kept parameter sets, regime and family-credit results |
| `console_logs/` | Full console output of each version's reported run |

Large raw CSVs (every calibration set and run) are not committed; rerunning the model regenerates them.
