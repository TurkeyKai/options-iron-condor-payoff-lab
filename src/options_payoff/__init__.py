"""Multi-Leg Options Strategy Payoff, Portfolio Greeks & POP Lab."""

from .engine import OptionLeg, StrategyAnalysis, analyze_strategy, bsm_price_and_greeks, build_iron_condor
from .lm_studio import DEFAULT_LM_STUDIO_URL, explain_options_via_lm_studio
from .report import render_payoff_report_html

__all__ = [
    "DEFAULT_LM_STUDIO_URL",
    "OptionLeg",
    "StrategyAnalysis",
    "bsm_price_and_greeks",
    "build_iron_condor",
    "analyze_strategy",
    "explain_options_via_lm_studio",
    "render_payoff_report_html",
]
