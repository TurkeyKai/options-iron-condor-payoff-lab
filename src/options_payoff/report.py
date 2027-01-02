"""Warm editorial HTML & inline SVG Payoff Diagram for Multi-Leg Options Strategy Lab."""

from __future__ import annotations

from html import escape
from pathlib import Path

from .engine import StrategyAnalysis


def render_payoff_report_html(
    ana: StrategyAnalysis,
    output_path: str | Path | None = None,
    briefing: str | None = None,
    used_lm_studio: bool = False,
) -> str:
    """Render warm editorial HTML with Expiration vs Mid-Life T+0 SVG Payoff Diagram."""
    w, h = 860, 230
    pl, pr, pt, pb = 62, 24, 28, 30
    pw, ph = w - pl - pr, h - pt - pb
    lo_y = min(min(ana.expiry_pnl_grid), min(ana.t0_pnl_grid), -10.0)
    hi_y = max(max(ana.expiry_pnl_grid), max(ana.t0_pnl_grid), 10.0)
    span_y = max(hi_y - lo_y, 1e-6)
    lo_x, hi_x = ana.spot_grid[0], ana.spot_grid[-1]
    span_x = max(hi_x - lo_x, 1e-6)

    def sx(x: float) -> float:
        return pl + ((x - lo_x) / span_x) * pw

    def sy(y: float) -> float:
        return pt + (1.0 - (y - lo_y) / span_y) * ph

    p_exp = " ".join(f"{sx(x):.1f},{sy(y):.1f}" for x, y in zip(ana.spot_grid, ana.expiry_pnl_grid))
    p_t0 = " ".join(f"{sx(x):.1f},{sy(y):.1f}" for x, y in zip(ana.spot_grid, ana.t0_pnl_grid))
    y0 = sy(0.0)
    x_spot = sx(ana.spot)

    svg = (
        f'<svg viewBox="0 0 {w} {h}" style="width:100%;height:auto;display:block;background:#fffdf9;border:1px solid #f0dfd0;border-radius:12px">'
        f'<text x="{pl}" y="18" font-size="13" font-weight="700" fill="#7c2d12">{escape(ana.strategy_name)} — Expiration P&amp;L (Solid) vs Mid-Life T+0 Curve (Dashed)</text>'
        f'<line x1="{pl}" y1="{y0:.1f}" x2="{w - pr}" y2="{y0:.1f}" stroke="#a88b76" stroke-dasharray="4 4"/>'
        f'<line x1="{x_spot:.1f}" y1="{pt}" x2="{x_spot:.1f}" y2="{h - pb}" stroke="#d97706" stroke-dasharray="3 3"/>'
        f'<polyline fill="none" stroke="#c2410c" stroke-width="2.5" points="{p_exp}"/>'
        f'<polyline fill="none" stroke="#15803d" stroke-width="2.0" stroke-dasharray="6 4" points="{p_t0}"/>'
        f'<text x="8" y="{pt + 8}" font-size="10" fill="#8b6b58">${hi_y:+,.0f}</text>'
        f'<text x="8" y="{h - pb}" font-size="10" fill="#8b6b58">${lo_y:+,.0f}</text>'
        f'<text x="{x_spot:.1f}" y="{h - 8}" text-anchor="middle" font-size="10" fill="#b45309">Spot ${ana.spot:.0f}</text>'
        "</svg>"
    )

    brief_card = ""
    if briefing:
        src = "Local LM Studio Live" if used_lm_studio else "Offline Deterministic Fallback"
        brief_card = f'<div class="card"><h2 style="margin:0 0 8px;font-size:16px;color:#7c2d12">Options Strategy Desk Memo ({src})</h2><pre style="white-space:pre-wrap;font-family:inherit;margin:0;font-size:13px;">{briefing}</pre></div>'

    be_str = ", ".join(f"${b:,.2f}" for b in ana.breakevens) or "N/A"
    html = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{escape(ana.strategy_name)} — Options Payoff &amp; Greeks Lab</title>
<style>
body{{margin:0;padding:28px;font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;
background:linear-gradient(155deg,#fdfaf5 0%,#fff4e6 55%,#fae8d0 100%);color:#3d2b1f}}
.wrap{{max-width:960px;margin:0 auto}}.card{{background:#fffcf8;border:1px solid #efd8c2;border-radius:16px;
padding:20px 22px;margin-bottom:18px;box-shadow:0 8px 24px rgba(124,45,18,.06)}}
h1{{margin:0 0 6px;color:#7c2d12;font-size:26px}}.sub{{color:#785a46;font-size:14px;margin:0 0 14px}}
.kpis{{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:12px}}
.kpi{{background:#fff7ed;border:1px solid #fed7aa;border-radius:12px;padding:12px 14px}}
.kpi .lbl{{font-size:11px;text-transform:uppercase;letter-spacing:.06em;color:#9a3412}}
.kpi .val{{font-size:19px;font-weight:700;color:#431407;margin-top:4px}}
</style></head><body><div class="wrap">
<div class="card">
  <h1>{escape(ana.strategy_name)} (Spot ${ana.spot:,.2f})</h1>
  <p class="sub">Breakevens: <b>{be_str}</b> · Lognormal Probability of Profit: <b>{ana.prob_of_profit_pct:.1f}%</b> · <b>options-iron-condor-payoff-lab</b></p>
  <div class="kpis">
    <div class="kpi"><div class="lbl">Net Credit / Debit</div><div class="val">${ana.net_entry_credit:+,.2f}</div></div>
    <div class="kpi"><div class="lbl">Max Profit / Max Loss</div><div class="val">${ana.max_profit:+,.0f} / ${ana.max_loss:+,.0f}</div></div>
    <div class="kpi"><div class="lbl">Net Delta / Gamma</div><div class="val">{ana.net_delta:+.2f} / {ana.net_gamma:+.3f}</div></div>
    <div class="kpi"><div class="lbl">Daily Theta / 1% Vega</div><div class="val">${ana.net_theta_daily:+.2f} / ${ana.net_vega_per_1pct:+.2f}</div></div>
  </div>
</div>
<div class="card">{svg}</div>
{brief_card}
</div></body></html>"""

    if output_path is not None:
        p = Path(output_path)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(html, encoding="utf-8")
    return html
