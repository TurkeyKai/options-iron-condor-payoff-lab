# Multi-Leg Options Strategy Payoff, Greeks & POP Lab

[![CI](https://github.com/TurkeyKai/options-iron-condor-payoff-lab/actions/workflows/ci.yml/badge.svg)](https://github.com/TurkeyKai/options-iron-condor-payoff-lab/actions/workflows/ci.yml)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Zero Dependencies](https://img.shields.io/badge/Dependencies-Zero-15803d.svg)](pyproject.toml)
[![License: MIT](https://img.shields.io/badge/License-MIT-orange.svg)](LICENSE)

> **Defined-Risk Iron Condor, Vertical Spread, Strangle & Portfolio Greeks Lab (English + 中文详解)**  
> Zero-dependency Python options strategy laboratory computing exact **Black-Scholes-Merton T+0 & Expiration P&L curves**, portfolio net **Delta / Gamma / Daily Theta / 1% Vega**, exact **Breakeven prices**, **Lognormal Probability of Profit (POP)**, and warm editorial SVG payoff diagrams.  
> 零第三方依赖的**多腿期权策略损益与希腊字母实验室**（支持铁鹰式 Iron Condor、垂直价差、宽跨式等任意组合），精确计算到期与持仓中期（T+0）盈亏曲线、组合净 Delta/Gamma/Theta/Vega、盈亏平衡点、对数正态胜率（POP）并导出暖色调 SVG 损益图。

---

## Quick Start | 快速开始
```bash
PYTHONPATH=src python3 -m options_payoff --spot 590 --dte 30 --iv 0.18 --report docs/sample_condor_report.html
PYTHONPATH=src python3 -m unittest discover -s tests -v
```
