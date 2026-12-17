"""
Project B v3.3: fixes for the four limits of v3.2 (same mechanisms; new driver).
 
1. Extension. The contract period is no longer the tightest season-aware programme. The owner sets it
   from the programme times a slack factor, rounded up to whole 6-month blocks (bid notices give round
   periods: 730 days for road packages of 6.4 to 16 km, 3.5 years for a 70 km federal upgrade) [D].
   A contract counts as extended only if it finishes more than a grace period after the original date [A].
   The extension share (OAG: 1,632 of 2,937 contracts, 55.6%) is now a FITTED target. The share extended
   by more than 100% of the original period (581 of 2,937, 19.8%) is held out as a check.
2. Robustness. Parameters ranked by influence on the v3.2 targets (Spearman over the 2,500 v3.2 sets,
   see screen()); the weak ones are fixed at their medians among the v3.2 fits and only the influential
   ones are sampled. More sets, and every result is reported as a range across accepted sets.
3. 2026 bid rule: swept at no / half / full effect instead of one assumed effect.
4. Family credit: headline sensitivity, 0 to 3 months for small firms (medium firms scaled in proportion,
   large firms none), with the threshold reported and charted.
5. Buildings, water and irrigation stay scenario results: every target is a DoR road/bridge figure.
 
Labels: O observed, D derived, A assumed (assumption_log.md, section K). Pure Python (matplotlib only
for the chart, optional).
Run:  python3 payment_delay_model_v3_3.py --tests
      python3 payment_delay_model_v3_3.py --lhs 4000 --outdir outputs_v3_3
"""
import argparse
import csv
import os
import random
 
from payment_delay_model_v1 import pct, spearman
from payment_delay_model_v2 import PRE_2026, MID_2026, DEC_2026, outcome
import payment_delay_model_v3b as vb
import payment_delay_model_v3_2 as v32
 
REGIMES = (PRE_2026, MID_2026, DEC_2026)
 
# ---------------------------------------------------------------------------
# Parameters: influential ones sampled, weak ones fixed (screen() reproduces the split)
# ---------------------------------------------------------------------------
SCREEN_RHO = 0.15            # sampled if |Spearman| >= 0.15 with any v3.2 target or with extension
SAMPLED = {k: v32.RANGES[k] for k in (
    "late_spend", "estimate_premium", "alloc_share", "unready", "disc_max", "cash_share", "rework_share",
    "process_delay", "cut_frac", "ff_withhold", "cut_prob", "vo_share", "p_vo")}
# focused: for the four parameters the v3.2 fits clearly narrowed, sample only the span of the 15 v3.2
# common-seed fits, slightly widened (sequential calibration; the v3.2 prior is in v32.RANGES)
FOCUSED = {"estimate_premium": (0.10, 0.30), "alloc_share": (0.65, 1.0), "unready": (0.15, 0.50),
           "late_spend": (0.15, 0.80)}
SAMPLED.update(FOCUSED)
SAMPLED.update({
    "dur_slack": (0.8, 1.3),     # [A] contract period / season-aware programme, before rounding
    "grace_weeks": (0.0, 8.0),   # [A] overrun not counted as a formal extension
})
# medians among the 15 v3.2 sets that fitted on the common seed (outputs_v3_2/v3_2_calibration.csv)
FIXED_MEDIANS = dict(p_no_line=0.525, cf_req_weeks=5.722, cert_delay=3.322, advance_diversion=0.087,
                     supplier_credit_weeks=8.228, arrears_quit=0.066, cost_growth=0.043, ashadh_speed=0.731,
                     sub_share=0.174, q4_relief=0.554, large_share_lined=0.352, p_high=0.252, june_share=0.161,
                     catch_up=0.556, ration_max=0.226)
FIXED = dict(FIXED_MEDIANS, float_weeks=0.0, period_round=26)
 
TARGETS = dict(v32.TARGETS)
TARGETS["extended"] = (1632 / 2937, 0.08, "OAG annual report, reported Apr 2014: 1,632 of 2,937 contracts "
                                          "(15 agencies) extended")
HELD_OUT = {"over100": (581 / 2937, "same report: 581 extended by more than twice the original period")}
 
 
def screen(path="outputs_v3_2/v3_2_calibration.csv"):
    """Influence ranking that chose SAMPLED (printed for reproducibility)."""
    rows = list(csv.DictReader(open(path)))
    outs = ("stall", "arrears", "last_month", "execution", "extended")
    keys = [k for k in rows[0] if k not in outs + ("fit_common_seed", "cash_hi")]
    res = []
    for k in keys:
        x = [float(r[k]) for r in rows]
        res.append((max(abs(spearman(x, [float(r[t]) for r in rows])) for t in outs), k))
    return sorted(res, reverse=True)
 
 
def theta_of(th):
    out = dict(FIXED, **th)
    c = out.pop("cash_share", None)
    if c is not None:
        out["cash_lo"], out["cash_hi"] = 0.5 * c, 1.5 * c
    return v32.theta_full(out)
 
 
def calib_world(th, regime, seed, n_heads=4):
    heads, cs = vb.run_world(theta_of(th), regime, ["DoR division"] * n_heads, seed)
    st, _ = vb.contract_rates(cs)
    ex, over = vb.extension_bands(cs)
    hm = vb.head_metrics(heads)
    return dict(stall=st, arrears=hm["arrears"], last_month=hm["last_month"], execution=hm["execution"],
                extended=ex, over100=over)
 
 
def fits(r):
    return all(abs(r[k] - v) <= tol for k, (v, tol, _) in TARGETS.items())
 
 
def lhs(n, rng):
    cols = {}
    for k, (lo, hi) in SAMPLED.items():
        cells = list(range(n))
        rng.shuffle(cells)
        cols[k] = [lo + (hi - lo) * (c + rng.random()) / n for c in cells]
    return [{k: cols[k][j] for k in SAMPLED} for j in range(n)]
 
 
def mix_runs(th, regime, seed, **over):
    return vb.run_world(theta_of(dict(th, **over)), regime, list(vb.HEAD_MIX), seed)
 
 
# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------
BASE = dict(late_spend=0.4, estimate_premium=0.2, alloc_share=0.8, unready=0.35, disc_max=0.25, cash_share=0.08,
            rework_share=0.02, process_delay=6.0, cut_frac=0.25, ff_withhold=0.5, cut_prob=0.5, vo_share=0.1,
            p_vo=0.7, dur_slack=1.0, grace_weeks=4.0)
 
 
def run_tests(verbose=True):
    results = []
 
    def ok(name, cond, detail=""):
        results.append(bool(cond))
        if verbose:
            print(f"  [{'PASS' if cond else 'FAIL'}] {name} {detail}")
 
    if verbose:
        print("Earlier tests")
    ok("v1, v2, v2.1, v3.0, v3.0b and v3.2 test suites still pass", v32.run_tests(verbose=False))
    if verbose:
        print("v3.3 tests")
 
    # 1. contract periods are whole 6-month blocks and at least slack x programme
    bad = 0
    for k in range(40):
        for slack in (0.8, 1.0, 1.3):
            f, p, x, reg, info = vb.make_contract(theta_of(dict(BASE, dur_slack=slack)), PRE_2026,
                                                  "DoR division", k, "t1")
            prog = vb.programme(info["ptype"], info["start_woy"])[0]
            bad += info["contract_weeks"] % 26 != 0 or info["contract_weeks"] < round(prog * slack) - 1e-9
    ok("contract periods are whole 6-month blocks covering slack x programme", bad == 0, f"({bad} bad)")
 
    # 2. a longer grace period never raises the extension share; slack never raises it either
    cs = vb.run_world(theta_of(BASE), PRE_2026, ["DoR division"] * 3, "t2")[1]
    shares = []
    for g in (0, 4, 8):
        for c in cs:
            c["info"]["grace"] = g
        shares.append(vb.extension_bands(cs)[0])
    ok("a longer grace period never raises the extension share", shares[0] >= shares[1] >= shares[2],
       "(" + " -> ".join(f"{s:.0%}" for s in shares) + ")")
    e = [calib_world(dict(BASE, dur_slack=s), PRE_2026, "t2b", 3)["extended"] for s in (0.8, 1.3)]
    ok("longer contract periods never raise the extension share", e[1] <= e[0] + 1e-9, f"({e[0]:.0%} -> {e[1]:.0%})")
 
    # 3. the >100% band is inside the extended share
    r = calib_world(BASE, PRE_2026, "t3", 3)
    ok("contracts extended by more than 100% are a subset of extended ones", r["over100"] <= r["extended"] + 1e-12,
       f"({r['over100']:.0%} <= {r['extended']:.0%})")
 
    # 4. bid-rule effect: 0 = pre-2026 discounts, more effect never deepens a discount
    worse, same = 0, 0
    for k in range(40):
        d = [vb.make_contract(theta_of(dict(BASE, disc_max=0.45, rule_effect=w)), MID_2026, "DoR division", k,
                              "t4")[0]["discount"] for w in (0.0, 0.5, 1.0)]
        pre = vb.make_contract(theta_of(dict(BASE, disc_max=0.45)), PRE_2026, "DoR division", k, "t4")[0]["discount"]
        worse += not (d[0] >= d[1] >= d[2])
        same += abs(d[0] - pre) < 1e-12
    ok("bid-rule effect 0 reproduces pre-2026 discounts and more effect never deepens one",
       worse == 0 and same == 40, f"({worse} non-monotone, {same}/40 equal)")
 
    # 5. more family credit never raises the stall share (same random numbers)
    s = [calib_world(dict(BASE, family_mult=m), PRE_2026, "t5", 3)["stall"] for m in (0.0, 0.5, 1.0)]
    ok("more family credit never raises the stall share", s[0] >= s[1] - 1e-9 and s[1] >= s[2] - 1e-9,
       "(" + " -> ".join(f"{v:.0%}" for v in s) + ")")
 
    # 6. accounting identities still hold
    heads, cs = vb.run_world(theta_of(BASE), PRE_2026, ["DoR division", "DUDBC division", "Local body"], "t6")
    err = max(c["result"]["max_check_err"] for c in cs)
    ok("accounting identities hold with v3.3 contract periods", err < 1e-6, f"(max error {err:.1e})")
    return all(results)
 
 
# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def band(vals):
    vals = [v for v in vals if v == v]                # a set can have no firm of a size (e.g. no small winners)
    if not vals:
        return "n/a"
    return f"{pct(vals, .5):>4.0%} [{pct(vals, .1):.0%}-{pct(vals, .9):.0%}]"
 
 
def family_sweep(thetas, seed):
    """Headline sensitivity: stall share against months of family credit for small firms."""
    print("\n3. Family credit (author field judgement, not web data): small firms m months, medium firms "
          "m/3 x 1-2 months, large none.\n   PRE-2026, all types, kept sets x 2 seeds: stall share median [P10-P90]")
    months = [0.0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0]
    fam = []
    for m in months:
        per_all, per_small, per_med = [], [], []
        for th in thetas:
            cs = []
            for r in range(2):
                cs += mix_runs(th, PRE_2026, f"{seed}-fam{r}", family_mult=m / 3.0)[1]
            per_all.append(vb.contract_rates(cs)[0])
            per_small.append(vb.contract_rates([c for c in cs if c["firm"]["size"] == "small"])[0])
            per_med.append(vb.contract_rates([c for c in cs if c["firm"]["size"] == "medium"])[0])
        per_small = [v for v in per_small if v == v]
        fam.append((m, per_all, per_small, per_med))
        print(f"   {m:3.1f} months   all {band(per_all)}   small firms {band(per_small)}   "
              f"medium firms {band(per_med)}")
    med = [pct(v, .5) for _, v, _, _ in fam]
    drops = [med[i] - med[i + 1] for i in range(len(med) - 1)]
    steep = max(range(len(drops)), key=lambda i: drops[i])
    half = next((months[i] for i in range(len(med)) if med[i] <= med[0] / 2), None)
    flat = next((months[i] for i in range(len(drops)) if i > steep and drops[i] < max(drops) / 3), None)
    print(f"   Steepest fall: {months[steep]:.1f} -> {months[steep + 1]:.1f} months "
          f"({med[steep]:.0%} -> {med[steep + 1]:.0%}).  Stall share halves by: "
          f"{'%.1f months' % half if half is not None else 'not within 3 months'}.  "
          f"Gains flatten (< 1/3 of the steepest step) from: {'%.1f months' % flat if flat is not None else 'n/a'}.")
    return fam
 
 
def write_family(fam, outdir, n_sets):
    with open(os.path.join(outdir, "v3_3_family_credit.csv"), "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["small_firm_months", "group", "stall_median", "stall_p10", "stall_p90", "n_sets"])
        for m, al, sm, me in fam:
            for g, v in (("all", al), ("small", sm), ("medium", me)):
                w.writerow([m, g, round(pct(v, .5), 4), round(pct(v, .1), 4), round(pct(v, .9), 4), len(v)])
    chart(fam, os.path.join(outdir, "v3_3_family_credit.png"), n_sets)
 
 
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lhs", type=int, default=4000)
    ap.add_argument("--heads", type=int, default=4)
    ap.add_argument("--repeats", type=int, default=5)
    ap.add_argument("--seed", type=int, default=43)
    ap.add_argument("--outdir", default=None)
    ap.add_argument("--tests", action="store_true")
    ap.add_argument("--family-only", action="store_true", help="rerun section 3 from <outdir>/v3_3_kept_sets.csv")
    a = ap.parse_args()
    if a.family_only:
        rows = list(csv.DictReader(open(os.path.join(a.outdir, "v3_3_kept_sets.csv"))))
        thetas = [{k: float(v) for k, v in r.items()} for r in rows]
        write_family(family_sweep(thetas, a.seed), a.outdir, len(thetas))
        return
    if not run_tests():
        raise SystemExit("A test failed: do not trust the results below.")
    if a.tests:
        return
 
    print("\n0. Influence screen of the v3.2 runs (max |Spearman| with any target)")
    try:
        for v, k in screen():
            print(f"   {k:22s} {v:.2f}  {'sampled' if v >= SCREEN_RHO else 'fixed at v3.2 fit median'}")
    except FileNotFoundError:
        print("   (v3.2 calibration CSV not found; using the stored split)")
 
    rng = random.Random(a.seed)
    thetas = lhs(a.lhs, rng)
    scored = [(th, calib_world(th, PRE_2026, f"{a.seed}-crn", a.heads)) for th in thetas]
    first = [(th, r) for th, r in scored if fits(r)]
    print(f"\n1. Calibration: {len(thetas)} sets of {len(SAMPLED)} sampled parameters, {a.heads} DoR heads x 8 "
          f"contracts, PRE-2026, common random numbers")
    for k, (v, tol, src) in TARGETS.items():
        vals = [r[k] for _, r in scored]
        print(f"   {k:11s} target {v:.1%} +/-{tol:.0%}  prior runs {min(vals):.0%}-{max(vals):.0%} "
              f"(median {pct(vals, .5):.0%})  [{src}]")
    four = [1 for _, r in scored if all(abs(r[k] - v) <= t for k, (v, t, _) in v32.TARGETS.items())]
    print(f"   Fit the four v3.2 targets: {len(four)};  fit all five (with extension): {len(first)}")
    # Acceptance (changed in v3.3): a target is a population rate, so the set's EXPECTED value must fit.
    # The mean over fresh seeds (repeats x heads x 8 contracts) must fit all targets. The v3.2 rule (fit in
    # a majority of single 32-contract worlds) is also reported; with 32 contracts one contract = 3 points.
    kept, strict = [], 0
    need = (a.repeats + 1) // 2
    for th, _ in first:
        reps = [calib_world(th, PRE_2026, f"{a.seed}-rep{r}", a.heads) for r in range(a.repeats)]
        strict += sum(fits(r) for r in reps) >= need
        if fits({k: sum(r[k] for r in reps) / len(reps) for k in reps[0]}):
            kept.append((th, reps))
    print(f"   Mean over {a.repeats} fresh seeds ({a.repeats * a.heads * 8} contracts) fits all targets: {len(kept)}"
          f"   (v3.2 rule, fit in {need} of {a.repeats} single seeds: {strict})")
    if not kept:
        print("   No set survives the repeats; widen ranges before using results.")
        return
    print(f"   {'Parameter':20s} {'prior':>13s} {'kept P10-P90':>14s} {'median':>7s} {'narrowed':>9s}")
    for k in SAMPLED:
        allv = [th[k] for th, _ in scored]
        vals = [th[k] for th, _ in kept]
        w = (pct(vals, .9) - pct(vals, .1)) / max(1e-12, pct(allv, .9) - pct(allv, .1))
        print(f"   {k:20s} {SAMPLED[k][0]:>5.2f}-{SAMPLED[k][1]:<6.2f} {pct(vals, .1):>6.2f}-{pct(vals, .9):<7.2f} "
              f"{pct(vals, .5):>7.2f} {1 - w:>8.0%}")
    allreps = [r for _, reps in kept for r in reps]
    print("\n   Across kept sets x fresh seeds: median [P10-P90]")
    for k in list(TARGETS) + list(HELD_OUT):
        vals = [r[k] for r in allreps]
        obs = TARGETS[k][0] if k in TARGETS else HELD_OUT[k][0]
        print(f"   {k:11s} {band(vals)}  observed {obs:.0%}  ({'fitted' if k in TARGETS else 'HELD OUT'})")
 
    # 2. regimes, with the 2026 bid-rule effect swept
    print(f"\n2. All types and levels ({len(vb.HEAD_MIX)} heads x 8 contracts), kept sets x 2 seeds."
          "\n   Stall share per kept set: median [P10-P90]. Buildings, water, irrigation = SCENARIO (no target).")
    cases = [("PRE-2026", PRE_2026, None)] + [(f"{reg.name} rule {lab}", reg, w) for reg in (MID_2026, DEC_2026)
                                              for lab, w in (("none", 0.0), ("half", 0.5), ("full", 1.0))]
    runs = {}
    for lab, reg, w in cases:
        runs[lab] = []
        for th, _ in kept:
            cs = []
            for r in range(2):
                over = {} if w is None else {"rule_effect": w}
                cs += mix_runs(th, reg, f"{a.seed}-mix{r}", **over)[1]
            runs[lab].append(cs)
    groups = [("all", lambda c: True)] + [(t + (" (scenario)" if t in ("building", "water", "irrigation") else ""),
                                           lambda c, t=t: c["info"]["ptype"] == t) for t in vb.TYPES] + \
             [(lvl, lambda c, l=lvl: c["info"]["level"] == l) for lvl in ("federal", "provincial", "local")] + \
             [(s + " firms", lambda c, s=s: c["firm"]["size"] == s) for s in ("small", "medium", "large")]
    table = []
    print(f"   {'':22s}" + "".join(f"{lab:>22s}" for lab, _, _ in cases))
    for g, sel in groups:
        cells = []
        for lab, _, _ in cases:
            vals = [vb.contract_rates([c for c in cs if sel(c)])[0] for cs in runs[lab]]
            vals = [v for v in vals if v == v]
            cells.append(band(vals) if vals else "n/a")
            table.append((g, lab, pct(vals, .5) if vals else "", pct(vals, .1) if vals else "",
                          pct(vals, .9) if vals else ""))
        print(f"   {g:22s}" + "".join(f"{c:>22s}" for c in cells))
    ex_pre = [vb.extension_bands(cs)[0] for cs in runs["PRE-2026"]]
    print(f"   Extended, PRE-2026, all types: {band(ex_pre)}")
 
    fam = family_sweep([th for th, _ in kept], a.seed)
 
    # 4. predictors
    pre = [c for cs in runs["PRE-2026"] for c in cs]
    bad = [1.0 if outcome(c["result"]) != "finished" else 0.0 for c in pre]
    print("\n4. Rank correlation with stalling (PRE-2026, all types)")
    for lab, f in (("weeks waiting for funds", lambda c: c["result"].get("budget_wait_weeks", 0)),
                   ("bid discount", lambda c: c["firm"]["discount"]),
                   ("family credit", lambda c: c["firm"]["family_wk"]),
                   ("free bank credit", lambda c: c["firm"]["free_wk"]),
                   ("opening cash", lambda c: c["firm"]["cash_wk"]),
                   ("contract period", lambda c: c["info"]["contract_weeks"])):
        print(f"   {lab:26s} {spearman([f(c) for c in pre], bad):+.2f}")
 
    if a.outdir:
        os.makedirs(a.outdir, exist_ok=True)
        with open(os.path.join(a.outdir, "v3_3_calibration.csv"), "w", newline="") as fh:
            w = csv.writer(fh)
            keys = list(SAMPLED)
            w.writerow(keys + list(scored[0][1]) + ["fit_common_seed"])
            for th, r in scored:
                w.writerow([round(th[k], 4) for k in keys] + [round(v, 4) for v in r.values()] + [int(fits(r))])
        with open(os.path.join(a.outdir, "v3_3_kept_sets.csv"), "w", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(list(SAMPLED))
            for th, _ in kept:
                w.writerow([round(th[k], 4) for k in SAMPLED])
        with open(os.path.join(a.outdir, "v3_3_regimes.csv"), "w", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(["group", "case", "stall_median", "stall_p10", "stall_p90"])
            for row in table:
                w.writerow([row[0], row[1]] + [round(v, 4) if v != "" else "" for v in row[2:]])
        write_family(fam, a.outdir, len(kept))
        print(f"\nCSV and chart written to {a.outdir}/")
 
 
def chart(fam, path, n_sets):
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("   (matplotlib not installed: chart skipped, CSV written)")
        return
    ink, ink2, grid, base = "#191919", "#666666", "#e7e7e7", "#c2c2c2"
    series = (("All firms", 1, "#257de0"), ("Small firms", 2, "#f47230"), ("Medium firms", 3, "#00b894"))
    fig, ax = plt.subplots(figsize=(7.2, 4.4), dpi=150)
    x = [m for m, *_ in fam]
    for lab, i, col in series:
        md = [pct(f[i], .5) * 100 for f in fam]
        if i == 1:
            ax.fill_between(x, [pct(f[i], .1) * 100 for f in fam], [pct(f[i], .9) * 100 for f in fam],
                            color=col, alpha=0.15, linewidth=0)
        ax.plot(x, md, color=col, linewidth=2, marker="o", markersize=4)
        dy = {1: -4, 2: 0, 3: 5}[i]
        ax.annotate(lab, (x[-1], md[-1]), xytext=(6, dy), textcoords="offset points", va="center",
                    color=ink, fontsize=9)
    ax.set_xlabel("Family credit available to a small firm (months of spending)", color=ink2, fontsize=9)
    ax.set_ylabel("Contracts stalled (%)", color=ink2, fontsize=9)
    ax.text(0, 1.09, "Stalled contracts by family credit available (pre-2026 rules, all types)",
            transform=ax.transAxes, fontsize=10, color=ink, va="bottom")
    ax.text(0, 1.02, f"Median over {n_sets} calibrated parameter sets; band = P10-P90 for all firms. "
                     "Medium firms get m/3 x 1-2 months; large firms none.", transform=ax.transAxes,
            fontsize=7.5, color=ink2, va="bottom")
    ax.grid(axis="y", color=grid, linewidth=0.8)
    ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(base)
    ax.tick_params(colors=ink2, labelsize=8)
    ax.set_ylim(bottom=0)
    ax.set_xlim(0, 3.7)
    ax.set_xticks(x)
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)
 
 
if __name__ == "__main__":
    main()
 