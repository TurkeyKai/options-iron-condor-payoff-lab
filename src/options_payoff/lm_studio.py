"""Zero-dependency local LM Studio client for Multi-Leg Options Payoff Lab."""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from typing import Tuple

from .engine import StrategyAnalysis

DEFAULT_LM_STUDIO_URL = "http://localhost:1234/v1"


def _offline_briefing(ana: StrategyAnalysis) -> str:
    return (
        "Offline Options Strategy Note (LM Studio not detected):\n"
        f"- {ana.strategy_name} (Spot=${ana.spot:,.2f}): Credit=${ana.net_entry_credit:+,.2f}, MaxProfit=${ana.max_profit:+,.2f}, MaxLoss=${ana.max_loss:+,.2f}, POP={ana.prob_of_profit_pct:.1f}%.\n"
        f"- Greeks: Delta={ana.net_delta:+.2f}, Gamma={ana.net_gamma:+.3f}, Theta=${ana.net_theta_daily:+.2f}/day, Vega=${ana.net_vega_per_1pct:+.2f}/1%."
    )


def explain_options_via_lm_studio(
    ana: StrategyAnalysis,
    base_url: str = DEFAULT_LM_STUDIO_URL,
    model: str = "local-model",
    timeout: float = 15.0,
) -> Tuple[str, bool]:
    payload = json.dumps(
        {
            "model": model,
            "temperature": 0.2,
            "max_tokens": 300,
            "messages": [
                {"role": "system", "content": "You are an Options Desk Risk Manager. Summarize defined-risk Iron Condor POP, Theta/Vega tradeoff, and breakeven range in 3 crisp bullets."},
                {"role": "user", "content": f"Strategy={ana.strategy_name}, Spot=${ana.spot:,.2f}, Credit=${ana.net_entry_credit:+,.2f}, MaxLoss=${ana.max_loss:+,.2f}, POP={ana.prob_of_profit_pct:.1f}%, Theta=${ana.net_theta_daily:+.2f}/d, Vega=${ana.net_vega_per_1pct:+.2f}"},
            ],
        }
    ).encode("utf-8")
    req = urllib.request.Request(f"{base_url.rstrip('/')}/chat/completions", data=payload, headers={"Content-Type": "application/json"}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        text = data["choices"][0]["message"]["content"].strip()
        return (text or _offline_briefing(ana), True)
    except (urllib.error.URLError, TimeoutError, KeyError, IndexError, ValueError, OSError):
        return (_offline_briefing(ana), False)
