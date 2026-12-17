how """
Project B, v1: payment delay and cash-flow feedback model (system dynamics, weekly steps)

WHAT CHANGED FROM v0
  1. Cash: explicit working-capital account plus a credit line with DRAW and REPAY
     transactions, a facility limit, interest on the drawn balance, and a lender
     rule (only draw when cash would otherwise go below a buffer).
  2. Payment delay is split into certification (measure, certify, approve) and
     payment processing (treasury release). Variation-order work has its own,
     longer certification lag.
  3. Workforce: hiring is limited by mobilisation delay and a maximum hiring
     rate, demobilisation by a maximum release rate. Crew is a stock with a
     pipeline of workers who are hired but not yet on site.
  4. Base-contract work and variation-order (VO) work are separate stocks with
     separate billing, certification and payment pipelines. v0 blended them with
     a share applied to every week's bill. That approximation is kept as
     `blended_vo=True` so the two approaches can be compared.
  5. Seasonal productivity is a 52-week table, not a single monsoon switch.
  6. Monte Carlo (random parameters) and sensitivity analysis (one-at-a-time
     tornado plus rank correlations).

STATUS
  ALL PARAMETERS ARE PLACEHOLDERS. Nothing is calibrated to Nepal data.
  Results show model behaviour, not findings. Record a source for every
  parameter before using any number in a paper.

MODELLING DECISIONS TO CONFIRM (each is an assumption, not a fact)
  - The contractor may spend credit only up to `facility`; if cash is still
    negative after drawing the full facility, it is an "arrears" balance owed to
    workers and suppliers (unpaid wages and bills). Arrears are cleared first
    from incoming money. They are tracked separately from borrowing.
  - Wages are paid when due, if cash allows. A shortfall goes into arrears.
  - VO work in progress is paid at the same unit value as base work.
  - Retention, advance payment and price escalation are not modelled yet.

RUN
  python3 payment_delay_model_v1.py            # checks + scenarios + Monte Carlo + sensitivity
  python3 payment_delay_model_v1.py --quick    # fewer Monte Carlo runs
"""
import random
import sys
from collections import deque
from dataclasses import dataclass, replace

HORIZON = 520  # weeks; runs that do not finish by then are censored

def pipeline_step(pipe, amount, delay):
    """Add this week's amount and return the amount whose delay has elapsed.

    A zero delay means the amount is available in the current time step.
    Positive delays use a FIFO queue prefilled with zeros.
    """
    if delay == 0:
        return amount
    pipe.append(amount)
    return pipe.popleft()


@dataclass
class Params:
    # --- contract (normalised units) ---
    scope: float = 1000.0
    planned_weeks: int = 52
    unit_value: float = 1.0
    crew_plan: float = 20.0
    cost_ratio: float = 0.85          # cost of full-crew work / value of that work
    # --- finance ---
    opening_cash_weeks: float = 6.0   # opening cash, in weeks of full-crew cost
    facility_weeks: float = 4.0       # credit facility size, in weeks of full-crew cost
    buffer_weeks: float = 1.0         # contractor draws credit to keep this much cash
    interest_weekly: float = 0.0025   # on drawn balance
    arrears_penalty_weekly: float = 0.004  # cost of unpaid bills (late fees, price premium)
    # --- delays (weeks) ---
    cert_base: int = 3                # measure -> certified bill (base work)
    cert_vo: int = 8                  # measure -> certified bill (VO work, approval needed)
    pay_lag: int = 4                  # certified -> cash received
    # --- workforce ---
    cover_weeks: float = 2.0          # desired cash+credit headroom, in weeks of crew cost
    mobilisation_delay: int = 3       # weeks from hiring decision to on site
    max_hire_rate: float = 3.0        # workers per week
    max_release_rate: float = 6.0     # workers per week
    # --- variation orders ---
    vo_share: float = 0.0             # extra scope as fraction of base scope
    vo_start: int = 8
    vo_end: int = 40
    vo_k: float = 1.5                 # productivity loss per unit of recent change intensity
    vo_floor: float = 0.6
    # --- calendar ---
    start_woy: int = 40
    season: tuple = None              # 52-week productivity multipliers (set in __post_init__)
    freeze_weeks: frozenset = frozenset()   # weeks of year when treasury releases nothing
    blended_vo: bool = False          # v0-style approximation (for comparison only)

    def __post_init__(self):
        if self.season is None:
            self.season = default_season()


def default_season():
    """Placeholder seasonal productivity by week of year (1..52), Nepal-style.
    Weeks 1-12 cool dry; 13-22 hot dry; 23-39 monsoon with a peak-rain dip;
    40-47 post-monsoon peak (festival slowdown in 42-45); 48-52 cool dry.
    Replace with a sourced table."""
    s = []
    for w in range(1, 53):
        if w <= 12:
            f = 0.95
        elif w <= 22:
            f = 0.90
        elif w <= 39:
            f = 0.55 if 28 <= w <= 36 else 0.70
        elif w <= 47:
            f = 0.75 if 42 <= w <= 45 else 1.00
        else:
            f = 0.95
        s.append(f)
    return tuple(s)


def simulate(p: Params, trace: bool = False):
    # Validate parameters before constructing queues or calculating rates.
    for name in ("cert_base", "cert_vo", "pay_lag", "mobilisation_delay"):
        if getattr(p, name) < 0:
            raise ValueError(f"{name} must be zero or greater")
    if p.planned_weeks <= 0 or p.crew_plan <= 0 or p.scope <= 0:
        raise ValueError("scope, planned_weeks and crew_plan must be positive")
    if p.cover_weeks <= 0:
        raise ValueError("cover_weeks must be positive")
    if len(p.season) != 52:
        raise ValueError("season must contain exactly 52 weekly factors")

    # derived constants
    prod = p.scope / (p.planned_weeks * p.crew_plan)            # units per worker-week
    wage = p.cost_ratio * p.unit_value * prod                   # cost per worker-week
    full_cost = p.crew_plan * wage
    facility = p.facility_weeks * full_cost
    buffer = p.buffer_weeks * full_cost
    vo_scope = p.vo_share * p.scope

    # stocks
    base_rem = p.scope
    vo_rem = 0.0                       # VO work released but not yet done
    vo_released = 0.0
    crew = p.crew_plan
    hire_pipe = deque([0.0] * p.mobilisation_delay)
    cash = p.opening_cash_weeks * full_cost
    drawn = 0.0
    arrears = 0.0
    deferred = 0.0                     # payments held back by a freeze
    cert_b = deque([0.0] * p.cert_base)
    cert_v = deque([0.0] * p.cert_vo)
    pay_pipe = deque([0.0] * p.pay_lag)  # certified, awaiting treasury
    vo_hist = deque([0.0] * 8, maxlen=8)

    # accounting totals, for the consistency checks
    t_progress = 0.0
    t_billed = 0.0
    t_received = 0.0
    t_wages_due = 0.0
    t_wages_paid = 0.0  # retained as a diagnostic; cash identity uses all paid obligations
    t_obligations_paid = 0.0
    t_interest = 0.0
    t_draw = 0.0
    t_repay = 0.0
    t_arrears_paid = 0.0
    t_arrears_pen = 0.0
    open_cash = cash
    min_net = cash
    peak_drawn = 0.0
    arrears_weeks = 0
    zero_crew_weeks = 0
    done = None
    rows = []

    for t in range(HORIZON):
        woy = (p.start_woy + t - 1) % 52 + 1

        # 1. variation orders released this week
        vo_add = 0.0
        if vo_scope > 0 and p.vo_start <= t < p.vo_end:
            vo_add = vo_scope / (p.vo_end - p.vo_start)
            vo_rem += vo_add
            vo_released += vo_add
        vo_hist.append(vo_add)
        intensity = sum(vo_hist) / p.scope
        disruption = max(p.vo_floor, 1.0 - p.vo_k * intensity)

        # 2. workforce: arrivals on site
        if p.mobilisation_delay > 0:
            crew += hire_pipe.popleft()

        # 3. progress (base work first, then VO work, with the same capacity)
        capacity = crew * prod * p.season[woy - 1] * disruption
        pb = min(base_rem, capacity)
        pv = min(vo_rem, capacity - pb)
        base_rem -= pb
        vo_rem -= pv
        t_progress += pb + pv

        # 4. billing pipelines
        if p.blended_vo:
            # v0-style: one share applied to every bill, one pipeline mix
            share = vo_released / (p.scope + vo_released) if vo_released > 0 else 0.0
            total = (pb + pv) * p.unit_value
            bill_b = total * (1 - share)
            bill_v = total * share
        else:
            bill_b = pb * p.unit_value
            bill_v = pv * p.unit_value
        t_billed += (pb + pv) * p.unit_value
        certified_b = pipeline_step(cert_b, bill_b, p.cert_base)
        certified_v = pipeline_step(cert_v, bill_v, p.cert_vo)
        due = pipeline_step(pay_pipe, certified_b + certified_v, p.pay_lag)

        # 5. treasury releases (unless frozen)
        if woy in p.freeze_weeks:
            deferred += due
            received = 0.0
        else:
            received = due + deferred
            deferred = 0.0
        cash += received
        t_received += received

        # 6. pay wages, interest, arrears (in that order of priority)
        wages_due = crew * wage
        t_wages_due += wages_due
        interest = p.interest_weekly * drawn
        arr_pen = p.arrears_penalty_weekly * arrears
        t_interest += interest
        t_arrears_pen += arr_pen
        obligations = wages_due + interest + arr_pen
        cash -= obligations
        # clear old arrears with whatever cash remains above buffer
        if arrears > 0 and cash > 0:
            pay = min(arrears, cash)
            arrears -= pay
            cash -= pay
            t_arrears_paid += pay
        # 7. credit: repay if flush, draw if below buffer
        if drawn > 0 and cash > buffer:
            rep = min(drawn, cash - buffer)
            drawn -= rep
            cash -= rep
            t_repay += rep
        if cash < buffer:
            room = facility - drawn
            d = min(room, buffer - cash)
            if d > 0:
                drawn += d
                cash += d
                t_draw += d
        # 8. any remaining shortfall becomes arrears (unpaid wages and bills)
        if cash < 0:
            unpaid_obligations = -cash
            arrears += unpaid_obligations
            t_obligations_paid += max(0.0, obligations - unpaid_obligations)
            cash = 0.0
        else:
            t_obligations_paid += obligations
            t_wages_paid += wages_due

        # 9. workforce decision: hire towards what finances can sustain
        headroom = cash + (facility - drawn) - arrears
        affordable = max(0.0, headroom) / (wage * p.cover_weeks)
        pipeline = sum(hire_pipe)
        gap = min(p.crew_plan, affordable) - (crew + pipeline)
        if gap > 0:
            hire = min(gap, p.max_hire_rate)
            if p.mobilisation_delay == 0:
                # Hiring is decided at the end of the week; workers are on site
                # for the following week's production.
                crew += hire
            else:
                hire_pipe.append(hire)
        else:
            release = min(-gap, p.max_release_rate, crew)
            crew -= release
            if p.mobilisation_delay > 0:
                hire_pipe.append(0.0)

        net = cash - drawn - arrears
        min_net = min(min_net, net)
        peak_drawn = max(peak_drawn, drawn)
        if arrears > 1e-9:
            arrears_weeks += 1
        if crew < 0.5 and (base_rem + vo_rem) > 1e-6:
            zero_crew_weeks += 1

        if trace:
            rows.append((t, crew, cash, drawn, arrears, base_rem, vo_rem))

        total_work_done = (base_rem + vo_rem) <= 1e-6 and (vo_released >= vo_scope - 1e-9)
        if total_work_done:
            done = t + 1
            break

    # drain remaining payments so the cash identity can be tested at the end
    out = {
        "done": done,
        "min_net_weeks": min_net / full_cost,
        "peak_drawn_weeks": peak_drawn / full_cost,
        "arrears_weeks": arrears_weeks,
        "zero_crew_weeks": zero_crew_weeks,
        "interest_cost": (t_interest + t_arrears_pen) / (p.scope * p.unit_value),
        # checks
        "_progress": t_progress,
        "_expected_scope": p.scope + vo_released,
        "_billed": t_billed,
        "_in_pipes": sum(cert_b) + sum(cert_v) + sum(pay_pipe) + deferred,
        "_received": t_received,
        "_cash_check": (open_cash + t_received + t_draw
                        - t_repay - t_obligations_paid - t_arrears_paid - cash),
        "_trace": rows,
    }
    return out


# ---------------------------------------------------------------- checks

def run_checks():
    print("CONSISTENCY CHECKS")
    ok = True

    def check(name, cond, detail=""):
        nonlocal ok
        ok = ok and cond
        print(f"  [{'PASS' if cond else 'FAIL'}] {name} {detail}")

    # frictionless: no lags, huge cash, no seasonality, no VO -> finishes at plan
    flat = tuple([1.0] * 52)
    p = Params(pay_lag=0, cert_base=0, cert_vo=0, mobilisation_delay=0,
               opening_cash_weeks=1000, season=flat, start_woy=1)
    r = simulate(p)
    check("frictionless baseline finishes at the planned duration",
          r["done"] == p.planned_weeks, f"(finish week {r['done']}, plan {p.planned_weeks})")

    # work conservation
    p = Params(vo_share=0.15)
    r = simulate(p)
    check("work done equals base scope plus released VO scope",
          abs(r["_progress"] - r["_expected_scope"]) < 1e-6,
          f"({r['_progress']:.3f} vs {r['_expected_scope']:.3f})")

    # billing conservation: billed = received + still in pipes
    check("billed work equals cash received plus bills still in the pipeline",
          abs(r["_billed"] - r["_received"] - r["_in_pipes"]) < 1e-6,
          f"(billed {r['_billed']:.3f}, received+pipe {r['_received'] + r['_in_pipes']:.3f})")

    # cash identity under stress
    p = Params(pay_lag=14, vo_share=0.1, freeze_weeks=frozenset(range(27, 35)))
    r = simulate(p)
    check("cash balance reconciles with all inflows and outflows",
          abs(r["_cash_check"]) < 1e-6, f"(residual {r['_cash_check']:.2e})")

    # monotonic in pay lag
    finishes = []
    for lag in [2, 6, 10, 14, 18, 22]:
        d = simulate(Params(pay_lag=lag))["done"]
        finishes.append(d if d else HORIZON)
    check("delay never decreases as payment lag increases",
          all(b >= a for a, b in zip(finishes, finishes[1:])), f"({finishes})")

    # monotonic in facility
    finishes = []
    for f in [0, 2, 4, 6, 10]:
        d = simulate(Params(pay_lag=14, facility_weeks=f))["done"]
        finishes.append(d if d else HORIZON)
    check("delay never increases as the credit facility grows",
          all(b <= a for a, b in zip(finishes, finishes[1:])), f"({finishes})")

    # more VO never finishes earlier
    finishes = []
    for v in [0.0, 0.1, 0.2, 0.3]:
        d = simulate(Params(vo_share=v))["done"]
        finishes.append(d if d else HORIZON)
    check("delay never decreases as VO share increases",
          all(b >= a for a, b in zip(finishes, finishes[1:])), f"({finishes})")
    print()
    return ok


# ------------------------------------------------------------- scenarios

def describe(label, p, base_done):
    r = simulate(p)
    d = r["done"]
    dtxt = f"{d - base_done:+d}" if d else "n/a"
    print(f"{label:46s} {str(d if d else '>' + str(HORIZON)):>7s} {dtxt:>7s} "
          f"{r['min_net_weeks']:>9.1f} {r['peak_drawn_weeks']:>9.1f} "
          f"{r['arrears_weeks']:>9d} {r['interest_cost'] * 100:>8.2f}%")
    return r


def run_scenarios():
    base = simulate(Params())
    T0 = base["done"]
    print(f"SCENARIOS (deterministic). Reference: lag 4 cert 3, no VO, no freeze: finish week {T0}")
    print(f"{'Scenario':46s} {'Finish':>7s} {'Delay':>7s} {'MinNet*':>9s} {'PeakDraw*':>9s} "
          f"{'Arrears':>9s} {'FinCost':>9s}")
    for lag in [4, 8, 12, 16, 24]:
        describe(f"Payment lag {lag}", Params(pay_lag=lag), T0)
    for v in [0.1, 0.2]:
        describe(f"VO +{int(v * 100)}%", Params(vo_share=v), T0)
    describe("Lag 12 + VO +10%", Params(pay_lag=12, vo_share=0.1), T0)
    describe("Lag 12 + VO +10%, bigger facility (8 wk)", Params(pay_lag=12, vo_share=0.1, facility_weeks=8), T0)
    describe("Lag 8, 2-week year-end freeze", Params(pay_lag=8, freeze_weeks=frozenset({27, 28})), T0)
    describe("Lag 8, 14-week freeze (stress)", Params(pay_lag=8, freeze_weeks=frozenset(range(27, 41))), T0)
    print("* weeks of full-crew cost. MinNet = lowest (cash - borrowing - arrears). "
          "PeakDraw = highest credit drawn. Arrears = weeks with unpaid bills.\n")

    print("BLENDED (v0-style) vs SEPARATE (v1) VO TREATMENT")
    print(f"{'Case':46s} {'Separate':>9s} {'Blended':>9s}")
    for lag, v in [(4, 0.1), (8, 0.2), (12, 0.1), (12, 0.2)]:
        s = simulate(Params(pay_lag=lag, vo_share=v))["done"]
        b = simulate(Params(pay_lag=lag, vo_share=v, blended_vo=True))["done"]
        print(f"{'Lag ' + str(lag) + ', VO +' + str(int(v * 100)) + '%':46s} {str(s):>9s} {str(b):>9s}")
    print()


# ------------------------------------------------------ Monte Carlo / sensitivity

RANGES = {
    # name: (low, mode, high) triangular. PLACEHOLDER ranges.
    "pay_lag": (2, 6, 20),
    "cert_base": (1, 3, 8),
    "cert_vo": (4, 8, 20),
    "opening_cash_weeks": (2, 6, 12),
    "facility_weeks": (0, 3, 8),
    "vo_share": (0.0, 0.08, 0.30),
    "vo_k": (0.5, 1.5, 3.0),
    "cost_ratio": (0.78, 0.85, 0.93),
    "interest_weekly": (0.001, 0.0025, 0.006),
    "mobilisation_delay": (1, 3, 8),
}
INT_PARAMS = {"pay_lag", "cert_base", "cert_vo", "mobilisation_delay"}


def draw(rng):
    kw = {}
    for k, (lo, mo, hi) in RANGES.items():
        v = rng.triangular(lo, hi, mo)
        kw[k] = int(round(v)) if k in INT_PARAMS else v
    return kw


def pct(sorted_vals, q):
    i = min(len(sorted_vals) - 1, max(0, int(round(q * (len(sorted_vals) - 1)))))
    return sorted_vals[i]


def spearman(x, y):
    def ranks(a):
        order = sorted(range(len(a)), key=lambda i: a[i])
        r = [0.0] * len(a)
        i = 0
        while i < len(order):
            j = i
            while j + 1 < len(order) and a[order[j + 1]] == a[order[i]]:
                j += 1
            avg = (i + j) / 2 + 1
            for k in range(i, j + 1):
                r[order[k]] = avg
            i = j + 1
        return r
    rx, ry = ranks(x), ranks(y)
    n = len(x)
    mx, my = sum(rx) / n, sum(ry) / n
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    den = (sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry)) ** 0.5
    return num / den if den else 0.0


def run_monte_carlo(n, seed=1):
    rng = random.Random(seed)
    T0 = simulate(Params())["done"]
    draws, delays, stops = [], [], []
    cens = 0
    for _ in range(n):
        kw = draw(rng)
        r = simulate(Params(**kw))
        d = r["done"] if r["done"] else HORIZON
        if not r["done"]:
            cens += 1
        draws.append(kw)
        delays.append(d - T0)
        stops.append(r["zero_crew_weeks"])
    s = sorted(delays)
    print(f"MONTE CARLO: {n} runs, parameters drawn from triangular placeholder ranges (seed {seed})")
    print(f"  delay vs reference (weeks): mean {sum(delays) / n:.1f}, median {pct(s, .5)}, "
          f"P10 {pct(s, .1)}, P90 {pct(s, .9)}, max {s[-1]}")
    print(f"  share of runs with delay > 26 weeks: {sum(1 for d in delays if d > 26) / n * 100:.0f}%")
    print(f"  share with a work stoppage (crew near zero): {sum(1 for x in stops if x > 0) / n * 100:.0f}%")
    print(f"  runs not finished by week {HORIZON} (censored): {cens}")
    print("  Spearman rank correlation of each input with delay (sign shows direction):")
    corrs = [(k, spearman([d[k] for d in draws], delays)) for k in RANGES]
    for k, c in sorted(corrs, key=lambda kv: -abs(kv[1])):
        print(f"    {k:22s} {c:+.2f}")
    print()


def run_tornado():
    T0 = simulate(Params())["done"]
    print("ONE-AT-A-TIME SENSITIVITY (other inputs at the mode)")
    print(f"{'Input':22s} {'Low':>8s} {'High':>8s} {'Delay @low':>11s} {'Delay @high':>12s} {'Swing':>7s}")
    mode_p = Params(**{k: (RANGES[k][1] if k not in INT_PARAMS else int(RANGES[k][1])) for k in RANGES})
    base = simulate(mode_p)["done"]
    rows = []
    for k, (lo, mo, hi) in RANGES.items():
        vlo = int(lo) if k in INT_PARAMS else lo
        vhi = int(hi) if k in INT_PARAMS else hi
        dl = simulate(replace(mode_p, **{k: vlo}))["done"] or HORIZON
        dh = simulate(replace(mode_p, **{k: vhi}))["done"] or HORIZON
        rows.append((k, vlo, vhi, dl - base, dh - base, abs(dh - dl)))
    for k, vlo, vhi, dl, dh, sw in sorted(rows, key=lambda r: -r[5]):
        print(f"{k:22s} {vlo:>8} {vhi:>8} {dl:>+11d} {dh:>+12d} {sw:>7d}")
    print(f"  (delay measured against the all-modes case, which finishes in week {base})\n")


def main():
    quick = "--quick" in sys.argv
    ok = run_checks()
    if not ok:
        print("A consistency check failed: fix the accounting before using any result.\n")
    run_scenarios()
    run_monte_carlo(300 if quick else 2000)
    run_tornado()


if __name__ == "__main__":
    main()
    # Testing automatic GitHub push