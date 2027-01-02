"""Unit tests for Multi-Leg Options Strategy Payoff & Greeks Lab."""

from __future__ import annotations

import io
import json
import math
import tempfile
import unittest
import urllib.error
from pathlib import Path
from unittest.mock import patch

from options_payoff import OptionLeg, analyze_strategy, bsm_price_and_greeks, build_iron_condor, explain_options_via_lm_studio, render_payoff_report_html
from options_payoff.cli import main as cli_main


class TestOptionsPayoffLab(unittest.TestCase):
    def test_put_call_parity_exact(self) -> None:
        c_px, *_ = bsm_price_and_greeks(100.0, 100.0, 0.5, 0.20, "call", rate=0.05)
        p_px, *_ = bsm_price_and_greeks(100.0, 100.0, 0.5, 0.20, "put", rate=0.05)
        self.assertAlmostEqual(c_px - p_px, 100.0 - 100.0 * math.exp(-0.025), places=6)

    def test_iron_condor_is_positive_theta_negative_vega_defined_risk(self) -> None:
        legs = build_iron_condor(spot=590.0)
        ana = analyze_strategy("Iron Condor", 590.0, legs)
        self.assertGreater(ana.net_entry_credit, 0.0)
        self.assertGreater(ana.net_theta_daily, 0.0)
        self.assertLess(ana.net_vega_per_1pct, 0.0)
        self.assertEqual(len(ana.breakevens), 2)
        self.assertGreater(ana.prob_of_profit_pct, 50.0)

    def test_iron_condor_max_profit_plus_abs_max_loss_equals_wing_width(self) -> None:
        # 10-point wing ($1,000 width) -> MaxProfit + |MaxLoss| == $1,000
        legs = build_iron_condor(spot=590.0, short_put=570, long_put=560, short_call=610, long_call=620)
        ana = analyze_strategy("10-Wide Condor", 590.0, legs)
        self.assertAlmostEqual(ana.max_profit + abs(ana.max_loss), 1000.0, delta=5.0)

    def test_long_bull_call_spread_has_positive_delta_and_one_breakeven(self) -> None:
        legs = [OptionLeg("call", 100.0, +1, 30 / 365.0, 0.22), OptionLeg("call", 110.0, -1, 30 / 365.0, 0.22)]
        ana = analyze_strategy("Bull Call Spread", 102.0, legs)
        self.assertGreater(ana.net_delta, 0.0)
        self.assertLess(ana.net_entry_credit, 0.0)  # Debit spread
        self.assertEqual(len(ana.breakevens), 1)

    def test_empty_legs_raises_value_error(self) -> None:
        with self.assertRaises(ValueError):
            analyze_strategy("Empty", 100.0, [])

    def test_warm_svg_payoff_report_generation(self) -> None:
        ana = analyze_strategy("SPY Condor", 590.0, build_iron_condor(590.0))
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "condor.html"
            html = render_payoff_report_html(ana, out)
            self.assertTrue(out.exists())
            self.assertIn("<svg", html)
            self.assertIn("SPY Condor", html)

    def test_lm_studio_offline_fallback(self) -> None:
        ana = analyze_strategy("SPY Condor", 590.0, build_iron_condor(590.0))
        with patch("urllib.request.urlopen", side_effect=urllib.error.URLError("offline")):
            txt, live = explain_options_via_lm_studio(ana)
        self.assertFalse(live)
        self.assertIn("Offline Options Strategy Note", txt)

    def test_lm_studio_live_mock(self) -> None:
        ana = analyze_strategy("SPY Condor", 590.0, build_iron_condor(590.0))
        class _R(io.BytesIO):
            def __enter__(self): return self
            def __exit__(self, *a): return None
        with patch("urllib.request.urlopen", return_value=_R(json.dumps({"choices": [{"message": {"content": "Iron condor captures positive theta decay."}}]}).encode())):
            txt, live = explain_options_via_lm_studio(ana)
        self.assertTrue(live)
        self.assertIn("theta decay", txt)

    def test_cli_with_lm_studio_and_report(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "condor_cli.html"
            with patch("urllib.request.urlopen", side_effect=urllib.error.URLError("offline")):
                rc = cli_main(["--lm-studio", "--report", str(out)])
            self.assertEqual(rc, 0)
            self.assertIn("Options Strategy Desk Memo", out.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
