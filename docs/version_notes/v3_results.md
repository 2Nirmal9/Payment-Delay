# Project B v3.0 results: government budget-to-payment chain

Scope (user decision, 14 Dec 2026): road and bridge contracts for federal, provincial and local clients.
Run: `python3 payment_delay_model_v3.py --lhs 1500 --firms 60 --outdir outputs_v3` (about 2.5 minutes, pure Python).
Console output: `outputs_v3_console.txt`. All v1, v2 and v2.1 tests pass, plus 8 new v3.0 tests.

## What v3.0 adds
- **Annual allocation** per contract at the start of each FY (Shrawan, about week 29). It is a share (B1) of the planned work in that FY plus liabilities carried in. VOs are not budgeted in advance.
- **Mid-term cut** in January with chance B2 and size B3.
- **Release through the year.** A share (B6) is available from the first week. The rest follows a curve derived from federal capital spending, with a last-month jump (B4, B5).
- **Carried liabilities.** A certified payment that released funds cannot cover waits. Whatever still waits at FY end is carried over and must be covered by the next allocation.
- **Start dates** follow the OAG finding that 45% of the year's DoR contract value is signed in June.
- **Informal credit** (new assumed range, 0 to 10 weeks of spend). See the calibration section for why it was needed.
- The v2 FY-end freeze and random budget holds are switched off. The chain replaces them.

## New tests (all pass)
1. With unlimited funds released at once, results match the simulator without the chain exactly.
2. The release curve rises to 1 and has the set last-month share.
3. Planned work spread over FYs adds up to the contract value.
4. The accounting identities hold with the chain (max error 2e-12).
5. Carried liabilities and allocations are never negative.
6. When the allocation binds, a faster firm is not paid more by week 60.
7. A larger allocation never raises the stall share.
8. About half of contracts start in July.

## Calibration (PRE-2026 rules)
Targets: stalled 16.9%, extended 55.6%, and carried liabilities / allocation 20.9% (DoR arrears / budget, used as a proxy).
- 64 of 1,500 sets match stall and extension. **8 match all three.** That is enough to compare regimes, but too few for firm percentages.
- The third target narrows the budget parameters well. Allocation share: 0.69–0.88, median 0.72 (76% narrower than its prior). Cut size: 0.24–0.39.
- **Without informal credit, almost no set fits.** Stall rates near 17% need firms to keep working while bills wait. Cash plus bank lines in the assumed ranges cannot fund that. The accepted sets need about 6 weeks of spend from somewhere else (median 6.3) and cash near the top of its range. The model says Nepal's contractors must have off-book financing. Its size is an assumption, and no web source was found for it.

## Regimes by free-credit category (8 sets x 60 contracts)
| Category | Share | PRE stall | PRE ext. | MID stall | DEC stall |
|---|---|---|---|---|---|
| none | 56% | 21% | 57% | 9% | 7% |
| limited (<2 wk) | 11% | 43% | 76% | 16% | 14% |
| moderate (2-6 wk) | 19% | 19% | 60% | 4% | 3% |
| high (>6 wk) | 15% | 0% | 52% | 0% | 0% |
| all | 100% | 20% | 59% | 8% | 6% |

The "limited" row has about 50 runs. Its high stall rate is probably noise: informal credit varies by firm and can outweigh a small bank line.

## What the chain changes
- **Waiting for funds now predicts stalling better than credit does.** Rank correlation with stalling: weeks with a payment waiting for funds +0.51, free credit −0.11 (v2.1: free credit −0.42). Once payment depends on the client's money, the firm's own credit matters less.
- **The same 8 sets under v2.1 payment rules stall 5%, not 20%.** In these sets, about three quarters of stalls come from the budget chain, not from processing time.
- Median time with a payment waiting for funds: 26 weeks (P90: 103).
- July starts do not differ from other starts (stalled 18% vs 22%; carried 18% both).

## Limits and next steps
- The 2026 regimes do not yet change the allocation. The May 2026 budget-assurance rule should raise B1 or lower B2 under MID and DEC. Until then, their gains come from VO tiers, deadlines, NRB relief and the extension rule only.
- The release curve comes from aggregate spending, which mixes release timing with when work happens. B6 (front release) covers that, but it is assumed.
- Carried liabilities / allocation is a proxy for DoR arrears / total budget. More years of DoR annual reports would make this target stronger.
- Client level (federal, provincial, local) is not yet a separate draw. It belongs to v3.2.

## Update 14 Dec 2026: family credit by firm size and the budget-assurance rule
- **Family credit** follows the author's field judgement (an assumption, not web data). Small firms (no bank line) get 3 months of spend. Medium firms get 1 to 2 months. Large firms get none. Firms with a bank line split into medium and large by `large_share_lined` (0.2-0.5, assumed). The flat informal-credit range B7 is removed.
- **Budget-assurance rule (R4)** now acts on the chain. Under MID and DEC it closes half the gap between the allocation share and full funding and makes cuts a third as likely (assumed strength, swept 0-100%).
- Recalibration: 2,000 sets x 60 contracts; 96 fit stall and extension, **8 fit all three**. Allocation share is still the best-identified input: 0.55-0.78, median 0.70.
- Stalled: PRE 23%, MID 5%, DEC 4%. Under DEC, the budget rule alone moves stalls from 8% (no effect) to 3% (gap fully closed), and carried liabilities from 22% to 2%.
- **By firm size (PRE): small 4%, medium 23%, large 70%.** This is an artifact, not a finding. Medium and large firms are drawn from the same bank-line ranges, so the only difference between them is the family credit, and large firms have none. In a variant where large firms get 1-2 months from other sources (related companies, larger supplier credit), 19 sets fit and the stall rates are small 7%, medium 29%, large 21%. Under that variant, MID and DEC stalls fall to about 0%. The choice of large-firm buffers is waiting on the author's input.
- Waiting for funds still predicts stalling (rank correlation +0.43). Free credit now has +0.13, because family credit, which the bank-line measure does not see, carries most small firms.

## Update 14 Dec 2026 (2): large firms' own cash and supplier credit
Author's field judgement: large firms hold enough cash, pay workers from it, and have long supplier credit. Coded as cash at 10-20% of revenue (6-12 weeks of spend; assumed) and supplier credit of 10-15 weeks (upper end observed: creditor days >100 in an ICRA-rated firm).
- 19 of 2,000 sets fit all three targets (up from 8).
- Stalled: PRE 18%, MID 1%, DEC 0%. Waiting for funds is still the strongest predictor of stalling (+0.56); free bank credit has almost none (-0.03).
- By size (PRE): small 6%, medium 26%, large 30%. Average buffers in weeks of project spend: small 7.5 cash + 13 family = 20.5; medium 6.5 + 3.2 free credit + 6.5 family = 16.2; large 9.3 + 3.0 free credit = 12.3, plus supplier credit. Under these assumptions, small firms are the best covered, relative to their own project, because 3 months of family credit is large. Large firms would match small ones at a cash share of about 25-30% of revenue.
- The MID and DEC results near 0% are driven by the assumed strength of the budget-assurance rule (B12). With the rule switched off, DEC stalls 2%.
