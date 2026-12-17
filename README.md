# Payment delays and contractor liquidity in Nepal's public construction

A system dynamics model of how late government payments, variation orders, the monsoon and Nepal's fiscal calendar push public construction contracts into delay and stalling.

> **Status: ongoing independent research. Current version: v3.3.**
> This is a research prototype. **Most parameters are placeholders or assumed ranges, and the model has not been validated against project-level Nepalese construction data.** The latest version is fitted only to five aggregate targets from public reports. Results show how the modelled system behaves; they are not Nepal statistics.

![Conceptual framework](docs/conceptual_framework.png)

## 1. What problem is being investigated?

Public works in Nepal are often late. The Office of the Auditor General reports that 355 of 2,106 Department of Roads contracts had stalled (63rd annual report, 2026), and an earlier OAG report found that 56% of 2,937 contracts across 15 agencies had been extended. Capital spending also bunches at the end of the fiscal year, in Ashadh (mid-June to mid-July).

Late payment by the client is widely blamed. It does not act alone, though: it interacts with thin contractor working capital, variation orders, the monsoon, festival labour absence and the budget calendar. The research questions are:

1. How do delays in the government payment chain (certification, budget release, treasury cash, fiscal-year closing) interact with contractors' limited working capital to slow progress and cause stalling?
2. How much do variation orders, seasons and contractor financing (bank, supplier and informal family credit) amplify or buffer this?
3. What difference might the 2026 payment and bid rule changes make?

## 2. How is it approached?

- **System dynamics modelling.** Stocks (work, unpaid bills, cash, loans, arrears, crew), flows and delays, simulated weekly. The core is a reinforcing *liquidity spiral*: late pay → less cash → fewer workers → less progress → less billing → less cash. Other loops are shown in the diagram above.
- **Nepal-specific features.** Fiscal year ending mid-July, quarterly treasury cash and fiscal-year lapse, monsoon productivity phases, Dashain and Tihar labour absence, federal, provincial and local clients, and several project types.
- **From one contract to a portfolio.** v1 models a single contract in detail. v2 and v3 add a right-skewed contractor population, shared budget heads with several contracts, and policy regimes.
- **Scenario and sensitivity analysis.** Tornado, Monte Carlo with rank correlations, policy levers and rule-regime scenarios.
- **Verification and calibration.** Accounting identities are checked every simulated week, along with extreme-condition and monotonicity tests. v3 uses Latin hypercube sampling with rejection (approximate Bayesian computation) against public targets, and keeps a held-out check.
- **Data: web-sourced only.** OAG reports, Nepal Rastra Bank statistics, ICRA Nepal rating reports, World Bank reports and bid notices. No interviews, surveys or expert elicitation were used. Unsourced values are bounded ranges, labelled as assumptions and tested by sensitivity analysis.

Full details: [**docs/methodology.md**](docs/methodology.md). Every parameter, with its status and source: [**docs/assumptions.md**](docs/assumptions.md).

## 3. What has been developed, and what can it show?

A tested simulation model, written in plain Python, in eight versions (v0 to v3.3). It can show:

- **The threshold behaviour of payment delay.** A contract absorbs moderate delays, then tips into stalling once delays outlast the contractor's cash and credit ([Figure 1](results/figures/fig1_progress_planned_vs_simulated.png), [Figure 3](results/figures/fig3_sensitivity_tornado.png)).
- **Which levers matter most in the model.** Capping payment processing time has more effect than removing the fiscal-year freeze ([Figure 5](results/figures/fig5_policy_levers.png)).
- **That budget execution and contractor liquidity are separate problems that interact.** Late payment alone cannot reproduce year-end spending bunching or low budget execution. Project readiness and year-end billing had to be added (v3.0b, v3.2).
- **How sensitive conclusions are to unsourced inputs.** The stall rate depends more on informal family credit than on anything else, which identifies the most important data gap ([Figure 7](results/figures/fig7_v3_3_family_credit.png)).

<p float="left">
  <img src="results/figures/fig1_progress_planned_vs_simulated.png" width="49%" />
  <img src="results/figures/fig4_montecarlo_finish_weeks.png" width="49%" />
</p>

All figures and what they show: [**results/README.md**](results/README.md).

## Current limitations

Stated plainly, because this is work in progress:

- **Placeholders and assumptions.** All v1 values are placeholders. In v3.3 most inputs are still assumed ranges, and only a few are narrowed by calibration.
- **Thin calibration.** Five aggregate targets, mismatched in time and scope (stalls: DoR roads, 2026; extensions: 15 agencies, 2014). Only 10 of 10,000 parameter sets are kept.
- **Unsourced key input.** Family credit and large-firm buffers come from the author's judgement, not from a web source. As a result, large firms stalling more than small firms is an artifact of the inputs, not a finding.
- **Scenario-only project types.** Buildings, water supply and irrigation have no stall targets.
- **No external validation yet.** Passing the consistency tests shows the model is internally coherent, not that it represents real projects.

## Roadmap

1. Stabilise and document the model: line-by-line review of the code and equations *(ongoing)*
2. Conceptual framework: causal loop diagram *(first version done, see above)*
3. Methodology documentation *(first version done)*
4. Visual outputs: scenario and sensitivity figures *(first set done)*
5. README and documentation *(this page)*
6. Validation and calibration: find more web-sourced data, replace assumed ranges, and rebuild a published system dynamics payment model as a benchmark *(next major step)*

## Version history

| Version | Main addition |
|---|---|
| v0 | Minimal single-contract payment-delay loop |
| v1 | Cash, credit and arrears; IPC → certification → payment chain; fiscal-year freeze; retention and advance; crew dynamics; separate base and VO work; monsoon and festivals; tornado, Monte Carlo, policy levers; accounting tests |
| v2 | Policy regimes with compliance; sampled contractor population |
| v2.1 | Credit from cash and working-capital lines (rating-report ranges); first calibration |
| v3.0 | Annual allocation, mid-year cuts, fiscal-year carried liabilities |
| v3.0b | Shared budget heads, quarterly treasury cash, payment queue; family, bank and supplier credit channels; all project types and government levels |
| v3.2 | Spending readiness and year-end billing; bid discount; cost growth; price adjustment; rework; subcontracting |
| **v3.3** | Contract periods from rounded programmes; extension fitted; stricter acceptance rule; bid-rule and family-credit sweeps |

Each version has notes on what changed, its results and its limits in [docs/version_notes/](docs/version_notes/). These notes record the development history; the model code in this repository is [`Payment delay.py`](Payment%20delay.py).

## How to run

The model code is in [`Payment delay.py`](Payment%20delay.py). It needs Python 3.10 or newer.

```bash
python3 "Payment delay.py"
```

The quotation marks are needed because the file name contains a space.

## Repository layout

```
Payment delay.py       The simulation model (Python)
docs/
  methodology.md       Model structure, equations, simulation, testing and calibration
  assumptions.md       Parameter log: ID, value or range, status (O/D/A/C), source
  conceptual_framework.png / .dot   Causal loop diagram
  version_notes/       What changed in each version, with results and limits
results/
  figures/             Figures produced by the model
  v1/, v3_3/           Small output tables
  console_logs/        Console output of each reported run
data/
  rating_reports_extract.csv   Contractor finance figures from public ICRA Nepal rating reports
```

## Author

Anuska Shreemal, independent research in civil engineering and construction management, Nepal. Feedback is welcome.
