"""DCF, reverse DCF and peer multiples for five listed Indian consumer companies."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import brentq

PEERS = {"HINDUNILVR.NS": "Hindustan Unilever", "ITC.NS": "ITC", "NESTLEIND.NS": "Nestle India",
         "BRITANNIA.NS": "Britannia", "DABUR.NS": "Dabur"}
INPUTS = Path("inputs.csv")
RISK_FREE, EQUITY_PREMIUM, DEBT_SPREAD = 0.066, 0.07, 0.01  # assumptions, in rupee terms
TERMINAL_GROWTH, YEARS, TAX = 0.055, 10, 0.2517
SCENARIOS = {"bear": (-0.03, -0.01), "base": (0.0, 0.0), "bull": (0.03, 0.01)}  # change in growth, change in EBIT margin


def fetch():
    """Save the figures used, in crore rupees, so every result can be checked against the annual reports."""
    import yfinance as yf
    weekly = yf.download([*PEERS, "^NSEI"], period="5y", interval="1wk", auto_adjust=True, progress=False)["Close"]
    returns = weekly.pct_change(fill_method=None).dropna()
    rows = []
    for ticker, name in PEERS.items():
        t = yf.Ticker(ticker)
        income, cash, balance, info = t.financials, t.cashflow, t.balance_sheet, t.info

        def series(frame, item):
            return (frame.loc[item].dropna() / 1e7) if item in frame.index else pd.Series(dtype=float)

        revenue = series(income, "Total Revenue")
        years = (revenue.index[0] - revenue.index[-1]).days / 365.25
        reinvest = (-series(cash, "Capital Expenditure") - series(cash, "Depreciation And Amortization")).dropna()
        rows.append({"ticker": ticker, "name": name, "year_end": revenue.index[0].date(), "price": info["currentPrice"],
                     "shares_cr": info["sharesOutstanding"] / 1e7, "revenue": revenue.iloc[0],
                     "revenue_cagr": (revenue.iloc[0] / revenue.iloc[-1]) ** (1 / years) - 1,
                     "ebit": series(income, "EBIT").iloc[0], "depreciation": series(cash, "Depreciation And Amortization").iloc[0],
                     "profit": series(income, "Normalized Income").iloc[0],
                     "net_reinvestment_share": (reinvest / revenue).dropna().mean(),
                     "debt": series(balance, "Total Debt").iloc[0],
                     "cash": series(balance, "Cash Cash Equivalents And Short Term Investments").iloc[0],
                     "minority": series(balance, "Minority Interest").iloc[0] if len(series(balance, "Minority Interest")) else 0.0,
                     "beta": returns[ticker].cov(returns["^NSEI"]) / returns["^NSEI"].var()})
    pd.DataFrame(rows).round(4).to_csv(INPUTS, index=False)


def wacc(c):
    equity = c.price * c.shares_cr
    cost_equity = RISK_FREE + (0.67 * c.beta + 0.33) * EQUITY_PREMIUM  # Blume-adjusted beta
    return (equity * cost_equity + c.debt * (RISK_FREE + DEBT_SPREAD) * (1 - TAX)) / (equity + c.debt)


def value_per_share(c, growth, margin, rate, terminal=TERMINAL_GROWTH):
    """FCFF DCF. Growth holds for five years, then fades in a straight line to the terminal rate."""
    path = [growth] * 5 + list(np.linspace(growth, terminal, YEARS - 5 + 1)[1:])
    revenue = c.revenue * np.cumprod(1 + np.array(path))
    fcff = revenue * (margin * (1 - TAX) - max(c.net_reinvestment_share, 0))
    discount = (1 + rate) ** np.arange(1, YEARS + 1)
    enterprise = (fcff / discount).sum() + fcff[-1] * (1 + terminal) / (rate - terminal) / discount[-1]
    return (enterprise - c.debt - c.minority + c.cash) / c.shares_cr


def implied_growth(c, margin, rate):
    """The five-year revenue growth that makes the DCF equal the market price."""
    return brentq(lambda g: value_per_share(c, g, margin, rate) - c.price, -0.2, 1.0)


def main():
    if "--refresh" in sys.argv or not INPUTS.exists():
        fetch()
    data = pd.read_csv(INPUTS)
    rng = np.random.default_rng(0)
    dcf, multiples = [], []
    for c in data.itertuples():
        rate, margin = wacc(c), c.ebit / c.revenue
        row = {"company": c.name, "price": c.price, "wacc": rate, "ebit_margin": margin, "past_growth": c.revenue_cagr}
        for name, (dg, dm) in SCENARIOS.items():
            row[name] = value_per_share(c, c.revenue_cagr + dg, margin + dm, rate)
        row["base_vs_price"] = row["base"] / c.price - 1
        row["implied_growth"] = implied_growth(c, margin, rate)
        sims = [value_per_share(c, c.revenue_cagr + a, margin + b, rate + w)
                for a, b, w in zip(rng.normal(0, 0.02, 5000), rng.normal(0, 0.01, 5000), rng.normal(0, 0.005, 5000))]
        row["p_worth_more_than_price"] = np.mean(np.array(sims) > c.price)
        dcf.append(row)
        ev = c.price * c.shares_cr + c.debt + c.minority - c.cash
        multiples.append({"company": c.name, "pe": c.price * c.shares_cr / c.profit, "ev_ebitda": ev / (c.ebit + c.depreciation), "ev_sales": ev / c.revenue})
    pd.set_option("display.width", 220)
    print("DCF (rupees per share)\n" + pd.DataFrame(dcf).round(3).to_string(index=False))
    table = pd.DataFrame(multiples)
    print("\nMultiples\n" + table.round(1).to_string(index=False))
    print("\nMedian: " + ", ".join(f"{k} {v:.1f}" for k, v in table.median(numeric_only=True).items()))
    c = data.iloc[0]
    rate, margin = wacc(c), c.ebit / c.revenue
    grid = pd.DataFrame({f"g={t:.1%}": [value_per_share(c, c.revenue_cagr, margin, rate + d, t) for d in (-0.01, 0, 0.01)]
                         for t in (0.045, 0.055, 0.065)}, index=[f"WACC {rate + d:.1%}" for d in (-0.01, 0, 0.01)])
    print(f"\n{c['name']}: value per share by WACC and terminal growth\n" + grid.round(0).to_string())


if __name__ == "__main__":
    main()
