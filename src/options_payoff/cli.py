"""CLI entrypoint for Multi-Leg Options Payoff & Greeks Lab."""

from __future__ import annotations

import argparse
from typing import Sequence

from .engine import analyze_strategy, build_iron_condor
from .lm_studio import DEFAULT_LM_STUDIO_URL, explain_options_via_lm_studio
from .report import render_payoff_report_html


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="options-payoff", description="Zero-dependency Multi-Leg Options Strategy Lab.")
    parser.add_argument("--spot", type=float, default=590.0)
    parser.add_argument("--dte", type=int, default=30)
    parser.add_argument("--iv", type=float, default=0.18)
    parser.add_argument("--lm-studio", action="store_true")
    parser.add_argument("--lm-studio-url", default=DEFAULT_LM_STUDIO_URL)
    parser.add_argument("--model", default="local-model")
    parser.add_argument("--report", default=None)
    args = parser.parse_args(argv)

    legs = build_iron_condor(spot=args.spot, short_put=args.spot - 20, long_put=args.spot - 30, short_call=args.spot + 20, long_call=args.spot + 30, dte=args.dte, iv=args.iv)
    ana = analyze_strategy("SPY 30DTE Defined-Risk Iron Condor", args.spot, legs)
    print(f"=== {ana.strategy_name} (Spot=${ana.spot:,.2f}) ===")
    print(f"Credit=${ana.net_entry_credit:+,.2f} | MaxProfit=${ana.max_profit:+,.2f} | MaxLoss=${ana.max_loss:+,.2f} | POP={ana.prob_of_profit_pct:.1f}%")
    print(f"Greeks: Delta={ana.net_delta:+.2f} | Gamma={ana.net_gamma:+.3f} | Theta=${ana.net_theta_daily:+.2f}/day | Vega=${ana.net_vega_per_1pct:+.2f}/1%")
    brief, live = (None, False)
    if args.lm_studio:
        brief, live = explain_options_via_lm_studio(ana, base_url=args.lm_studio_url, model=args.model)
        print(f"\n{brief}")
    if args.report:
        render_payoff_report_html(ana, args.report, briefing=brief, used_lm_studio=live)
        print(f"Saved HTML report to {args.report}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
