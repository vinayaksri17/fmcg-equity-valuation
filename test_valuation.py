from types import SimpleNamespace

import pytest
from valuation import implied_growth, value_per_share, wacc

C = SimpleNamespace(price=100, shares_cr=10, revenue=1000, net_reinvestment_share=0.0, debt=0, cash=0, minority=0, beta=1.0)


def test_constant_growth_matches_gordon():
    # growth equal to the terminal rate makes the DCF a growing perpetuity
    expected = 1000 * 0.2 * (1 - 0.2517) * 1.055 / (0.12 - 0.055) / 10
    assert value_per_share(C, 0.055, 0.2, 0.12) == pytest.approx(expected)


def test_implied_growth_recovers_price():
    g = implied_growth(C, 0.1, 0.12)
    assert value_per_share(C, g, 0.1, 0.12) == pytest.approx(100)


def test_unlevered_wacc_is_cost_of_equity():
    assert wacc(C) == pytest.approx(0.066 + 0.07)
