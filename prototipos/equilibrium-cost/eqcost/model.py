"""Shop observations and inventory experiments for one consumer good (Algoritmos §4).

Many runs are simulated at once: numpy arrays over runs, a Python loop over days. Every run in a
batch shares one noise path (same seed), so variants are compared on the same demand.

Within a day: latent demand; available = opening stock + deliveries; withdrawal = min(latent,
available); closing stock; stockout = latent >= available; the stock past its shelf life spoils (FIFO); δ and Δ; the cost for the next day; the
informal-market diagnostic; then replanning (decided at the end of the day: the new planned supply
counts from the next day, deliveries follow `lag` days later, and the cost may be reset to P*).
The plan cost P* is 1 and latent demand at P* is 1 unit per day; only ratios matter.
"""
from dataclasses import dataclass, fields

import numpy as np

VARIANTS = ("timed", "stockout", "stock_target", "oracle", "proposed")
SCENARIOS = {
    "noise": {"demand_step": 1.0, "plan_error": 1.0, "supply_factor": 1.0},
    "demand_up": {"demand_step": 1.2, "plan_error": 1.0, "supply_factor": 1.0},
    "plan_short": {"demand_step": 1.0, "plan_error": 0.8, "supply_factor": 1.0},
    "supply_shock": {"demand_step": 1.0, "plan_error": 1.0, "supply_factor": 0.7},
    "demand_down": {"demand_step": 0.8, "plan_error": 1.0, "supply_factor": 1.0},
    "plan_long": {"demand_step": 1.0, "plan_error": 1.2, "supply_factor": 1.0},
}
GRID_SCENARIOS = ("noise", "demand_up", "plan_short", "supply_shock")  # the scenarios of the current grids
SHOCK_DAY = 180   # demand steps and supply shocks start here
SHOCK_DAYS = 60   # length of the supply shock
O_FLOOR = 1e-9    # planned supply never goes below this (a run that hits it, or whose replanning
                  # target is set by a measured demand at the floor, is "collapsed")
TARGET_CAP = 1e12  # the replanning target is clipped to [O_FLOOR, TARGET_CAP] (overflow guard)
UNDER_BAND = 0.01  # a plan within 1% of latent demand at P* does not count as under-planned


@dataclass(frozen=True)
class Config:
    variant: str
    epsilon: float
    g: float
    lag: int
    replan: int          # days between replanning decisions; 0 = no replanning
    reset: bool          # the cost goes back to P* when a new plan starts
    scenario: str
    stock_days: float    # initial stock, in days of initial planned supply
    noise: float         # σ of the multiplicative demand noise
    delta_max: float = 0.10
    kappa: float = 0.1
    stock_target_days: float = 3.0
    level_cap: float = 1.5
    seed: int = 1
    horizon: int = 3650
    # Partial waiting list for inventory experiments. All single-good
    # forecasts use a trailing observation window.
    queue_capture: float = 0.5     # share of unmet demand a waiting list records
    elasticity_error: float = 1.0  # estimated ε / true ε
    replan_step: float = 0.5       # share of the log-distance to the target closed at each replanning
    safety_days: float = 7.0       # safety-stock target, in days of deliveries
    smooth_days: int = 30          # window of the averages used at replanning
    # product classes
    shelf_days: int = 0            # a unit can be withdrawn on the day it arrives and the shelf_days − 1 after; 0 = no limit
    limit_days: float = 3.0        # overproduction alarm, in days of planned supply (k_s, per product class)
    stock_band: bool = False       # proposed only: no stock push between the safety stock and limit_days,
                                   # and a weaker push (clear_share of κ) above limit_days
    clear_share: float = 0.25
    clear_by: str = "cost"         # with stock_band: clear the stock above the limit through the cost ("cost"),
                                   # or, as a buffer, by producing less ("plan": the cost goes back to P* once the
                                   # stock is inside the band, and the plan is cut at a replanning)
    max_cut: float = 0.5           # "plan": the largest share of the new planned supply cut at a replanning
    # many goods (plan-br): per-run noise and a budget that couples the runs of a group, one economy
    noise_stream: int = 0          # 0: the batch's shared noise path; k > 0: a path of its own
    budget_group: int = -1         # runs with the same group >= 0 share a voucher budget; -1 = none
    budget_weight: float = 0.0     # the good's plan cost per day of demand at P*, its weight in the budget
    budget_mode: str = "none"      # "plan": the budget is the plan's value at plan cost (d computed);
                                   # "fixed": it is the 2015 value, sum of the weights (d fixed)

    def __post_init__(self):
        checks = [
            (self.variant in VARIANTS, f"unknown variant '{self.variant}'"),
            (self.scenario in SCENARIOS, f"unknown scenario '{self.scenario}'"),
            (0 < self.delta_max < 1, f"delta_max must be in (0, 1), got {self.delta_max}"),
            (self.epsilon > 0, f"epsilon must be positive, got {self.epsilon}"),
            (self.g > 0, f"g must be positive, got {self.g}"),
            (self.lag >= 0 and self.replan >= 0, "lag and replan must not be negative"),
            (self.stock_days >= 0 and self.stock_target_days > 0, "stock days must be positive"),
            (self.noise >= 0 and self.horizon > 0, "noise must not be negative, horizon must be positive"),
            (0 <= self.queue_capture <= 1, f"queue_capture must be in [0, 1], got {self.queue_capture}"),
            (self.elasticity_error > 0, f"elasticity_error must be positive, got {self.elasticity_error}"),
            (0 < self.replan_step <= 1, f"replan_step must be in (0, 1], got {self.replan_step}"),
            (self.safety_days > 0 and self.smooth_days >= 1, "safety_days and smooth_days must be positive"),
            (self.replan == 0
             or self.smooth_days <= self.replan,
             f"smooth_days ({self.smooth_days}) must not exceed replan ({self.replan}): the averages at a "
             "replanning cover at most the days since the last one"),
            (self.shelf_days >= 0, f"shelf_days must not be negative, got {self.shelf_days}"),
            (self.limit_days > 0, f"limit_days must be positive, got {self.limit_days}"),
            (0 < self.clear_share <= 1, f"clear_share must be in (0, 1], got {self.clear_share}"),
            (not self.stock_band or self.variant == "proposed", "stock_band applies only to the proposed variant"),
            (self.clear_by in ("cost", "plan"), f"unknown clear_by '{self.clear_by}'"),
            (self.clear_by == "cost" or self.stock_band, "clear_by 'plan' needs stock_band"),
            (0 < self.max_cut < 1, f"max_cut must be in (0, 1), got {self.max_cut}"),
            (self.noise_stream >= 0, f"noise_stream must not be negative, got {self.noise_stream}"),
            (self.budget_mode in ("none", "plan", "fixed"), f"unknown budget_mode '{self.budget_mode}'"),
            ((self.budget_mode == "none") == (self.budget_group < 0),
             "budget_mode and budget_group go together: a group needs a mode, a mode needs a group"),
            (self.budget_mode == "none" or self.budget_weight > 0, "a grouped run needs a positive budget_weight"),
            (not self.stock_band or self.limit_days >= self.safety_days,
             f"limit_days ({self.limit_days}) must not be below safety_days ({self.safety_days})"),
            (self.variant != "proposed" or self.shelf_days == 0 or self.safety_days < self.shelf_days - 1,
             f"safety_days ({self.safety_days}) must be below shelf_days − 1 ({self.shelf_days - 1}): the "
             "stock never holds more than shelf_days − 1 days of deliveries, so it could not reach its safety "
             "target"),
        ]
        for ok, message in checks:
            if not ok:
                raise ValueError(message)


@dataclass
class Trajectories:
    cost: np.ndarray          # P/P* during day t
    delta: np.ndarray         # Δ applied at the end of day t
    latent: np.ndarray
    observed: np.ndarray      # demand observation for this shop, NaN on interruption
    withdrawn: np.ndarray
    unmet: np.ndarray
    stock: np.ndarray         # closing stock
    deliveries: np.ndarray
    o_planned: np.ndarray
    o_base: np.ndarray        # the plan the rule would have without the buffer's deliberate cut (= o_planned otherwise)
    stockout: np.ndarray      # bool
    underplanned: np.ndarray  # bool: planned supply below latent demand at P* (no noise)
    overplanned: np.ndarray   # bool: planned supply above latent demand at P* (no noise)
    spoiled: np.ndarray       # stock lost at the end of day t, past its shelf life
    fired_rate: np.ndarray    # bool: diagnostic, "at the cap" = Δ at +Δ_max
    fired_level: np.ndarray   # bool: diagnostic, "at the cap" = P/P* >= level_cap
    fired_persist: np.ndarray # bool: monitor, >= 3 stockout days in the last 7 with deliveries on plan
    lam: np.ndarray           # the budget factor on latent demand (1 for runs outside a group)
    q_errors: np.ndarray      # ln(planned supply / latent demand at P*) after each replanning, NaN-padded
    collapsed: np.ndarray     # bool per run


def exposure_fraction(first: np.ndarray, wanted: np.ndarray) -> np.ndarray:
    """Simulate the observed time in stock, rounded up to 1/24 of a day."""
    fraction = np.divide(first, wanted, out=np.ones_like(first, dtype=float), where=wanted > 0)
    return np.ceil(24 * fraction) / 24


def deliveries_on_plan(deliveries: np.ndarray, o_planned: np.ndarray, lag: np.ndarray,
                       o_init: np.ndarray) -> np.ndarray:
    """Per run and day: deliveries at least the supply planned `lag` days earlier, the plan they
    belong to (so a production lag after an expansion is not read as a supply shortfall)."""
    n, horizon = deliveries.shape
    source = np.arange(horizon)[None, :] - lag[:, None]
    planned = np.where(source >= 0, np.take_along_axis(o_planned, np.maximum(source, 0), axis=1), o_init[:, None])
    return deliveries >= planned - 1e-12


def stock_levels(deliveries: np.ndarray, planned: np.ndarray, safety_days: np.ndarray,
                 limit_days: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """The safety stock S_safe (in days of deliveries) and the limit S_lim (in days of planned supply, never
    below S_safe), in units."""
    s_safe = safety_days * np.maximum(deliveries, O_FLOOR)
    return s_safe, np.maximum(limit_days * planned, s_safe)


def buffer_weight(stock: np.ndarray, s_safe: np.ndarray, s_lim: np.ndarray) -> np.ndarray:
    """How far the stock is inside the band, for the buffer: 0 at or below S_safe, rising linearly to 1 at
    S_ramp = min(2·S_safe, S_lim) and 1 above (1 above S_safe when the band has closed)."""
    width = np.minimum(2 * s_safe, s_lim) - s_safe
    open_band = width > 0
    w = np.where(open_band, (stock - s_safe) / np.where(open_band, width, 1.0), np.where(stock > s_safe, 1.0, 0.0))
    return np.clip(w, 0.0, 1.0)


def stock_push(stock: np.ndarray, deliveries: np.ndarray, planned: np.ndarray, safety_days: np.ndarray,
               limit_days: np.ndarray, kappa: np.ndarray, clear_share: np.ndarray, band: np.ndarray) -> np.ndarray:
    """The proposed rule's stock term, added to δ. Without the band, κ·(S_safe − S)/S_safe. With it, the
    same push below the safety stock, none up to the limit, and clear_share of it above the limit:
    κ·max(S_safe − S, 0)/S_safe − κ·clear_share·max(S − S_lim, 0)/S_safe. S_safe is in days of deliveries;
    S_lim is in days of planned supply (as k_s is), but never below S_safe, so that right after a
    contraction, while deliveries still follow the older and larger plan, the band closes instead of
    inverting."""
    s_safe, s_lim = stock_levels(deliveries, planned, safety_days, limit_days)
    plain = kappa * (s_safe - stock) / s_safe
    banded = (kappa * np.maximum(s_safe - stock, 0.0) - kappa * clear_share * np.maximum(stock - s_lim, 0.0)) / s_safe
    return np.where(band, banded, plain)


def replan_target(demand: np.ndarray, cost_avg: np.ndarray, eps_hat: np.ndarray) -> np.ndarray:
    """Estimated latent demand at P*: average measured demand times the average cost to the power of the
    estimated elasticity, clipped to [O_FLOOR, TARGET_CAP]."""
    with np.errstate(over="ignore", under="ignore"):
        target = np.maximum(demand, O_FLOOR) * np.power(cost_avg, eps_hat)
    return np.clip(np.nan_to_num(target, nan=O_FLOOR, posinf=TARGET_CAP), O_FLOOR, TARGET_CAP)


def _column(configs: list[Config], name: str, dtype=float) -> np.ndarray:
    return np.array([getattr(c, name) for c in configs], dtype=dtype)


def simulate(configs: list[Config]) -> Trajectories:
    if not configs:
        raise ValueError("no configs")
    horizon, seed = configs[0].horizon, configs[0].seed
    if any(c.horizon != horizon or c.seed != seed for c in configs):
        raise ValueError("all configs in a batch must share horizon and seed")
    n = len(configs)
    rows = np.arange(n)
    eps, g, dmax = (_column(configs, k) for k in ("epsilon", "g", "delta_max"))
    kappa, target_days, level_cap, sigma = (_column(configs, k) for k in
                                            ("kappa", "stock_target_days", "level_cap", "noise"))
    lag, replan = _column(configs, "lag", int), _column(configs, "replan", int)
    reset = _column(configs, "reset", bool)
    variant = np.array([VARIANTS.index(c.variant) for c in configs])
    step = np.array([SCENARIOS[c.scenario]["demand_step"] for c in configs])
    o_init = np.array([SCENARIOS[c.scenario]["plan_error"] for c in configs])
    supply = np.array([SCENARIOS[c.scenario]["supply_factor"] for c in configs])
    proposed = variant == VARIANTS.index("proposed")
    timed = variant == VARIANTS.index("timed")
    q_capture, eps_hat = _column(configs, "queue_capture"), _column(configs, "elasticity_error") * eps
    step_size, safety = _column(configs, "replan_step"), _column(configs, "safety_days")
    limit_days, clear_share = _column(configs, "limit_days"), _column(configs, "clear_share")
    band = _column(configs, "stock_band", bool)
    buffer = band & np.array([c.clear_by == "plan" for c in configs])
    max_cut = _column(configs, "max_cut")
    window = _column(configs, "smooth_days", int)  # at most the replanning interval (Config checks it)
    shelf = _column(configs, "shelf_days", int)
    spoils = shelf > 0

    days = np.arange(horizon)
    shocked = days >= SHOCK_DAY
    in_supply_shock = (days >= SHOCK_DAY) & (days < SHOCK_DAY + SHOCK_DAYS)
    z = np.random.default_rng(seed).standard_normal(horizon)
    level = np.where(shocked[None, :], step[:, None], 1.0)              # latent demand at P*, no noise
    stream = _column(configs, "noise_stream", int)
    if (stream > 0).any():  # runs with a noise path of their own (stream 0 keeps the shared one)
        zz = np.tile(z, (n, 1))
        for k in np.flatnonzero(stream > 0):
            zz[k] = np.random.default_rng([seed, int(stream[k])]).standard_normal(horizon)
    else:
        zz = z[None, :]
    noise = np.exp(sigma[:, None] * zz - sigma[:, None] ** 2 / 2)

    # the budget: runs of one group share it; per group, the sum of the weights and its mode
    group_id, weight = _column(configs, "budget_group", int), _column(configs, "budget_weight")
    grouped = group_id >= 0
    groups = np.unique(group_id[grouped])
    n_groups = groups.size
    gi = np.searchsorted(groups, group_id[grouped])                     # group index of each grouped run
    plan_mode = np.zeros(n_groups, dtype=bool)
    for gx, gid in enumerate(groups):  # (not g: that is the gain)
        members = [c for c in configs if c.budget_group == gid]
        if len({c.replan for c in members}) > 1 or len({c.budget_mode for c in members}) > 1:
            raise ValueError(f"the runs of budget group {gid} must share replan and budget_mode")
        plan_mode[gx] = members[0].budget_mode == "plan"
    weight_sum = np.bincount(gi, weights=weight[grouped], minlength=n_groups)

    def group_sum(x: np.ndarray) -> np.ndarray:
        return np.bincount(gi, weights=x[grouped], minlength=n_groups)

    def budget(o: np.ndarray) -> np.ndarray:
        """Per group: the plan's value at plan cost ("plan") or the sum of the weights ("fixed")."""
        return np.where(plan_mode, group_sum(weight * o), weight_sum)

    def on_runs(per_group: np.ndarray) -> np.ndarray:
        out_runs = np.ones(n)
        out_runs[grouped] = per_group[gi]
        return out_runs

    shape = (n, horizon)
    out = {f.name: np.zeros(shape, dtype=bool if f.name in ("stockout", "underplanned", "overplanned",
                                                            "fired_rate", "fired_level") else float)
           for f in fields(Trajectories) if f.name not in ("q_errors", "collapsed", "fired_persist")}
    min_replan = min((c.replan for c in configs if c.replan > 0), default=horizon)
    q_errors = np.full((n, horizon // min_replan + 1), np.nan)
    q_count = np.zeros(n, dtype=int)
    collapsed = np.zeros(n, dtype=bool)

    cost = np.ones(n)
    o_cur = o_init.copy()
    o_base = o_init.copy()  # the buffer's plan before its deliberate cut; equal to o_cur for every other run
    stock = _column(configs, "stock_days") * o_init
    # cum_in[:, t] = initial stock + deliveries of days 0..t, for the shelf life (FIFO)
    cum_in = np.zeros(shape)
    cum_before = stock.copy()  # the initial stock counts as arriving on day 0
    prev_cap = np.zeros(n, dtype=bool)
    prev_level = np.zeros(n, dtype=bool)
    prev_stockout = np.zeros(n, dtype=bool)
    for t in range(horizon):
        out["o_planned"][:, t] = o_cur
        out["o_base"][:, t] = o_base
        source = t - lag
        planned_then = np.where(source >= 0, out["o_planned"][rows, np.maximum(source, 0)], o_init)
        deliveries = planned_then * np.where(in_supply_shock[t], supply, 1.0)
        latent = level[:, t] * noise[:, t] * cost ** (-eps)
        lam = ref = np.ones(n)
        if n_groups:
            # λ = B / Σ w·level·noise·P^(1−ε): the group spends exactly its budget at the costs of the day
            b_g = budget(o_base)
            with np.errstate(over="ignore", invalid="ignore", divide="ignore"):
                spend = group_sum(weight * level[:, t] * noise[:, t] * cost ** (1 - eps))
                lam = on_runs(np.nan_to_num(b_g / spend, nan=0.0, posinf=0.0))
            latent = np.where(grouped, lam * latent, latent)
            ref = on_runs(b_g / group_sum(weight * level[:, t]))  # λ* at P*, without noise
        ref_level = np.where(grouped, ref * level[:, t], level[:, t])
        out["lam"][:, t] = lam
        available = stock + deliveries
        withdrawn = np.minimum(latent, available)
        stockout = latent >= available
        stock = available - withdrawn
        cum_in[:, t] = cum_before + deliveries
        cum_before = cum_in[:, t]
        # what is still sellable tomorrow arrived on days t − shelf + 2 .. t (FIFO sells the oldest first)
        cut = t - shelf + 1
        older = np.where(cut >= 0, cum_in[rows, np.clip(cut, 0, t)], 0.0)  # runs without a shelf life: unused
        spoiled = np.where(spoils, np.maximum(stock - (cum_in[:, t] - older), 0.0), 0.0)
        stock = stock - spoiled

        # Generate a clock observation under uniform arrivals. The timing
        # estimator uses units and the clock, and never credits lost sales.
        exposure = exposure_fraction(withdrawn, latent)
        estimate = np.divide(withdrawn, exposure, out=np.zeros(n), where=exposure > 0)
        observed = np.where(timed, estimate, withdrawn)
        observed = np.where(variant == VARIANTS.index("oracle"), latent, observed)
        observed = np.where(proposed, withdrawn + q_capture * (latent - withdrawn), observed)
        usable = (deliveries > 0) & (exposure > 0)
        dev = np.divide(observed - deliveries, deliveries, out=np.zeros(n), where=usable)
        s_target = target_days * o_cur
        dev = np.where(variant == VARIANTS.index("stock_target"), dev + kappa * (s_target - stock) / s_target, dev)
        push = stock_push(stock, deliveries, o_base, safety, limit_days, kappa, clear_share, band)
        prop_dev = dev + push
        # the buffer: inside the band the cost goes back to P* instead of following the flow (blended from the
        # safety stock up, so that the rule does not switch regime from one day to the next)
        s_safe_u, s_lim_u = stock_levels(deliveries, o_base, safety, limit_days)
        wgt = buffer_weight(stock, s_safe_u, s_lim_u)
        with np.errstate(divide="ignore", over="ignore", invalid="ignore"):
            buffer_dev = (1 - wgt) * prop_dev - wgt * np.log(cost)
        dev = np.where(proposed, np.where(buffer, buffer_dev, prop_dev), dev)
        delta = np.clip(g * dev, -dmax, dmax)
        delta = np.where((variant == VARIANTS.index("stockout")) & stockout, dmax, delta)
        delta = np.where(usable, delta, 0.0)
        out["observed"][:, t] = np.where(usable, observed, np.nan)
        new_cost = cost * (1 + delta)

        at_cap = delta >= dmax - 1e-12
        out["fired_rate"][:, t] = at_cap & stockout & prev_cap & prev_stockout
        # the level reading tests the cost set at the end of the day (before any replanning reset), as
        # the rate reading tests the day's Δ
        at_level = new_cost >= level_cap
        out["fired_level"][:, t] = at_level & stockout & prev_level & prev_stockout
        prev_cap, prev_level, prev_stockout = at_cap, at_level, stockout

        for name, value in (("cost", cost), ("delta", delta), ("latent", latent), ("withdrawn", withdrawn),
                            ("unmet", latent - withdrawn), ("stock", stock), ("deliveries", deliveries),
                            ("stockout", stockout), ("underplanned", o_base < ref_level * (1 - UNDER_BAND)),
                            ("overplanned", o_base > ref_level * (1 + UNDER_BAND)), ("spoiled", spoiled)):
            out[name][:, t] = value

        due = (replan > 0) & ((t + 1) % np.maximum(replan, 1) == 0)
        if due.any() and t + 1 < horizon:
            # Single-good forecasting experiment. The joint constrained
            # choice of the basket lives in convergence-br.
            o_new = o_base.copy()
            due_rows = np.flatnonzero(due)
            for w in np.unique(window[due_rows]):
                subset = due_rows[window[due_rows] == w]
                lo = t + 1 - int(w)
                observations = out["observed"][subset, lo:t + 1]
                valid = np.isfinite(observations)
                complete = valid.all(1)
                # A window without any usable day leaves the plan unchanged.
                if complete.all():
                    k = subset
                    demand = observations.mean(1)
                    cost_avg = out["cost"][k, lo:t + 1].mean(1)
                else:
                    count = valid.sum(1)
                    mask = count > 0
                    k = subset[mask]
                    if not len(k):
                        continue
                    demand = np.nansum(observations[mask], axis=1) / count[mask]
                    prices = out["cost"][k, lo:t + 1]
                    cost_avg = np.where(valid[mask], prices, 0.0).sum(1) / count[mask]
                collapsed[k] |= demand <= O_FLOOR
                target = replan_target(demand, cost_avg, eps_hat[k])
                o_new[k] = np.exp(np.log(o_base[k]) + step_size[k] * (np.log(target) - np.log(o_base[k])))
            next_level = level[:, t + 1]
            if n_groups:
                # "fixed": the group's new base plan is scaled to keep its value at plan cost (Algoritmos §5)
                kf = due & grouped & on_runs(~plan_mode).astype(bool)
                if kf.any():
                    value = group_sum(np.where(kf, weight * o_new, 0.0))
                    scale = on_runs(np.where(value > 0, weight_sum / np.where(value > 0, value, 1.0), 1.0))
                    o_new = np.where(kf, o_new * scale, o_new)
                ref_next = on_runs(budget(np.where(due, o_new, o_base)) / group_sum(weight * next_level))
                next_level = np.where(grouped, ref_next * next_level, next_level)
            collapsed |= due & (o_new < O_FLOOR)
            o_new = np.maximum(o_new, O_FLOOR)
            k = np.flatnonzero(due)
            # A positive plan against zero reference demand has infinite log error.
            relative = np.divide(o_new[k], next_level[k], out=np.full(k.shape, np.inf),
                                 where=next_level[k] != 0)
            q_errors[k, q_count[k]] = np.log(relative)
            q_count[k] += 1
            o_base = np.where(due, o_new, o_base)
            # the buffer clears the stock above the limit by producing less: the planned supply is the new base
            # plan cut by the share that would remove the excess by the next replanning, at most max_cut. The
            # base plan, not the cut one, is what the next replanning starts from and what q_errors records, so a
            # deliberate cut is not read as a plan error and cuts do not compound
            kb = np.flatnonzero(due & buffer)
            if kb.size:
                _, s_lim_b = stock_levels(deliveries[kb], o_new[kb], safety[kb], limit_days[kb])
                excess = np.maximum(stock[kb] - s_lim_b, 0.0)
                cut = np.minimum(excess / (replan[kb] * o_new[kb]), max_cut[kb])
                o_new[kb] = np.maximum(o_new[kb] * (1 - cut), O_FLOOR)
            o_cur = np.where(due, o_new, o_cur)
            new_cost = np.where(due & reset, 1.0, new_cost)
        cost = new_cost

    # monitor: >= 3 stockout days in the last 7, with deliveries on plan on every one of those 7 days
    # (on plan = at least the supply planned `lag` days earlier, the plan those deliveries belong to)
    def trailing_sum(x: np.ndarray, n: int = 7) -> np.ndarray:
        c = np.cumsum(np.pad(x.astype(float), ((0, 0), (1, 0))), axis=1)
        lo = np.maximum(np.arange(1, horizon + 1) - n, 0)
        return c[:, 1:] - c[:, lo]
    on_plan = deliveries_on_plan(out["deliveries"], out["o_planned"], lag, o_init)
    days_in = np.minimum(np.arange(1, horizon + 1), 7)
    fired_persist = (trailing_sum(out["stockout"]) >= 3) & (trailing_sum(on_plan) >= days_in)
    return Trajectories(**out, fired_persist=fired_persist, q_errors=q_errors, collapsed=collapsed)
