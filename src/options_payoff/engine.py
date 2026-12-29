"""Multi-Leg Options Strategy Lab: BSM T+0 & Expiration P&L, Portfolio Greeks, Breakevens & POP."""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Literal, Sequence

_INV_SQRT_2 = 1.0 / math.sqrt(2.0)
_INV_SQRT_2PI = 1.0 / math.sqrt(2.0 * math.pi)


def _norm_cdf(x: float) -> float:
    return 0.5 * (1.0 + math.erf(x * _INV_SQRT_2))


def _norm_pdf(x: float) -> float:
    return _INV_SQRT_2PI * math.exp(-0.5 * x * x)


@dataclass(frozen=True)
class OptionLeg:
    """Single option leg in a multi-leg strategy (qty > 0 long, qty < 0 short)."""

    side: Literal["call", "put"]
    strike: float
    qty: int                  # +1 long 1 contract, -1 short 1 contract
    maturity_years: float
    iv: float
    multiplier: int = 100


@dataclass(frozen=True)
class StrategyAnalysis:
    """Full multi-leg P&L curve, portfolio Greeks, breakevens & lognormal Probability of Profit."""

    strategy_name: str
    spot: float
    net_entry_credit: float   # Positive = net credit received ($); Negative = net debit paid ($)
    max_profit: float
    max_loss: float
    net_delta: float
    net_gamma: float
    net_theta_daily: float
    net_vega_per_1pct: float
    breakevens: list[float]
    prob_of_profit_pct: float
    spot_grid: list[float]
    expiry_pnl_grid: list[float]
    t0_pnl_grid: list[float]


def bsm_price_and_greeks(
    spot: float,
    strike: float,
    t: float,
    iv: float,
    side: Literal["call", "put"],
    rate: float = 0.045,
) -> tuple[float, float, float, float, float]:
    """Return (price, delta, gamma, theta_daily, vega_per_1pct)."""
    if t <= 1e-8 or iv <= 1e-8:
        intrinsic = max(0.0, spot - strike) if side == "call" else max(0.0, strike - spot)
        delta = (1.0 if spot > strike else 0.0) if side == "call" else (-1.0 if spot < strike else 0.0)
        return intrinsic, delta, 0.0, 0.0, 0.0

    sqt = math.sqrt(t)
    d1 = (math.log(spot / strike) + (rate + 0.5 * iv * iv) * t) / (iv * sqt)
    d2 = d1 - iv * sqt
    pdf = _norm_pdf(d1)
    disc = math.exp(-rate * t)

    if side == "call":
        px = spot * _norm_cdf(d1) - strike * disc * _norm_cdf(d2)
        delta = _norm_cdf(d1)
        theta = (-(spot * pdf * iv) / (2.0 * sqt) - rate * strike * disc * _norm_cdf(d2)) / 365.0
    else:
        px = strike * disc * _norm_cdf(-d2) - spot * _norm_cdf(-d1)
        delta = _norm_cdf(d1) - 1.0
        theta = (-(spot * pdf * iv) / (2.0 * sqt) + rate * strike * disc * _norm_cdf(-d2)) / 365.0

    gamma = pdf / (spot * iv * sqt)
    vega_1pct = spot * pdf * sqt * 0.01
    return px, delta, gamma, theta, vega_1pct


def build_iron_condor(
    spot: float = 590.0,
    short_put: float = 570.0,
    long_put: float = 560.0,
    short_call: float = 610.0,
    long_call: float = 620.0,
    dte: int = 30,
    iv: float = 0.18,
) -> list[OptionLeg]:
    """Construct a defined-risk 4-leg Iron Condor (short OTM put spread + short OTM call spread)."""
    t = dte / 365.0
    return [
        OptionLeg("put", long_put, +1, t, iv + 0.015),
        OptionLeg("put", short_put, -1, t, iv + 0.010),
        OptionLeg("call", short_call, -1, t, iv - 0.005),
        OptionLeg("call", long_call, +1, t, iv - 0.010),
    ]


def analyze_strategy(
    strategy_name: str,
    spot: float,
    legs: Sequence[OptionLeg],
    rate: float = 0.045,
) -> StrategyAnalysis:
    """Evaluate multi-leg option strategy P&L, portfolio Greeks, breakevens & lognormal POP."""
    if not legs or spot <= 0:
        raise ValueError("legs must not be empty and spot must be positive.")

    entry_cost = 0.0
    net_d = net_g = net_th = net_v = 0.0
    for leg in legs:
        px, d, g, th, v = bsm_price_and_greeks(spot, leg.strike, leg.maturity_years, leg.iv, leg.side, rate)
        scale = leg.qty * leg.multiplier
        entry_cost += px * scale
        net_d += d * scale
        net_g += g * scale
        net_th += th * scale
        net_v += v * scale

    net_credit = -entry_cost

    lo_s = max(1.0, min(spot * 0.85, min(l.strike for l in legs) * 0.94))
    hi_s = max(spot * 1.15, max(l.strike for l in legs) * 1.06)
    n_pts = 160
    step = (hi_s - lo_s) / (n_pts - 1)
    grid = [lo_s + i * step for i in range(n_pts)]

    exp_pnl: list[float] = []
    t0_pnl: list[float] = []
    for s in grid:
        val_exp = 0.0
        val_t0 = 0.0
        for leg in legs:
            intr = max(0.0, s - leg.strike) if leg.side == "call" else max(0.0, leg.strike - s)
            val_exp += intr * leg.qty * leg.multiplier
            px_s, *_ = bsm_price_and_greeks(s, leg.strike, leg.maturity_years * 0.5, leg.iv, leg.side, rate)
            val_t0 += px_s * leg.qty * leg.multiplier
        exp_pnl.append(round(val_exp - entry_cost, 2))
        t0_pnl.append(round(val_t0 - entry_cost, 2))

    # Find breakevens via sign changes
    breakevens: list[float] = []
    for i in range(1, n_pts):
        if exp_pnl[i - 1] * exp_pnl[i] <= 0 and (exp_pnl[i] != exp_pnl[i - 1]):
            frac = abs(exp_pnl[i - 1]) / (abs(exp_pnl[i - 1]) + abs(exp_pnl[i]))
            breakevens.append(round(grid[i - 1] + frac * step, 2))

    # Lognormal Probability of Profit (POP) using average IV & maturity
    avg_iv = sum(l.iv for l in legs) / len(legs)
    avg_t = max(1e-6, sum(l.maturity_years for l in legs) / len(legs))
    sqt = math.sqrt(avg_t)
    pop = 0.0
    for i in range(n_pts - 1):
        if 0.5 * (exp_pnl[i] + exp_pnl[i + 1]) > 0:
            s0, s1 = grid[i], grid[i + 1]
            z0 = (math.log(s0 / spot) - (rate - 0.5 * avg_iv * avg_iv) * avg_t) / (avg_iv * sqt)
            z1 = (math.log(s1 / spot) - (rate - 0.5 * avg_iv * avg_iv) * avg_t) / (avg_iv * sqt)
            pop += max(0.0, _norm_cdf(z1) - _norm_cdf(z0))

    return StrategyAnalysis(
        strategy_name=strategy_name,
        spot=round(spot, 2),
        net_entry_credit=round(net_credit, 2),
        max_profit=round(max(exp_pnl), 2),
        max_loss=round(min(exp_pnl), 2),
        net_delta=round(net_d, 2),
        net_gamma=round(net_g, 3),
        net_theta_daily=round(net_th, 2),
        net_vega_per_1pct=round(net_v, 2),
        breakevens=breakevens,
        prob_of_profit_pct=round(min(99.9, pop * 100.0), 1),
        spot_grid=[round(s, 2) for s in grid],
        expiry_pnl_grid=exp_pnl,
        t0_pnl_grid=t0_pnl,
    )
