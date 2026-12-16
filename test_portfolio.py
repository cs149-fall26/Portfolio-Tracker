
"""Tests for portfolio.py."""

import pytest
import portfolio

from portfolio import (
    load_holdings,
    save_holdings,
    add_holding,
    add_shares,
    position_value,
    position_gain,
    position_return_pct,
    total_value,
    total_gain,
    allocation_by_key,
    find_concentrated,
    best_and_worst,
    show_allocation_chart,
)


def test_load_holdings(tmp_path) -> None:
    """Loads a small temp 6CSV and converts numbers to floats."""
    file_path = tmp_path / "test_holdings.csv"

    file_path.write_text(
        "ticker,shares,cost_basis,current_price,sector\n"
        "AAPL,10,150,175,Technology\n"
        "KO,5,60,65,Consumer\n"
    )

    holdings = load_holdings(file_path)

    assert len(holdings) == 2
    assert holdings[0]["ticker"] == "AAPL"
    assert holdings[0]["shares"] == 10.0
    assert holdings[0]["cost_basis"] == 150.0
    assert holdings[0]["current_price"] == 175.0


def test_save_holdings(tmp_path) -> None:
    """Saves holdings to a CSV file."""
    holdings = [
        {
            "ticker": "AAPL",
            "shares": 10.0,
            "cost_basis": 150.0,
            "current_price": 175.0,
            "sector": "Technology",
        }
    ]

    file_path = tmp_path / "holdings.csv"

    save_holdings(file_path, holdings)
    loaded = load_holdings(file_path)

    assert loaded == holdings


def test_add_holding() -> None:
    """Adds a stock and prevents duplicate tickers."""
    holdings = []

    new_holding = add_holding(
        holdings, "aapl", 10, 150, 175, "Technology"
    )

    assert new_holding["ticker"] == "AAPL"
    assert new_holding["shares"] == 10
    assert new_holding["sector"] == "Technology"
    assert len(holdings) == 1

    with pytest.raises(ValueError):
        add_holding(holdings, "AAPL", 5, 150, 175, "Technology")


def test_add_shares() -> None:
    """Tests buying shares, selling shares, and removing a holding."""
    holdings = [
        {
            "ticker": "AAPL",
            "shares": 10.0,
            "cost_basis": 100.0,
            "current_price": 120.0,
            "sector": "Technology",
        }
    ]

    add_shares(holdings, "AAPL", 5, 130)

    assert holdings[0]["shares"] == 15
    assert holdings[0]["cost_basis"] == pytest.approx(110)

    add_shares(holdings, "AAPL", -5, 130)

    assert holdings[0]["shares"] == 10

    with pytest.raises(ValueError):
        add_shares(holdings, "AAPL", -15, 130)

    add_shares(holdings, "AAPL", -10, 130)

    assert len(holdings) == 0


def test_position_value() -> None:
    """Ordinary case and zero shares."""
    holding = {
        "ticker": "AAPL",
        "shares": 10,
        "cost_basis": 150,
        "current_price": 175,
        "sector": "Technology",
    }

    assert position_value(holding) == 1750

    holding["shares"] = 0
    assert position_value(holding) == 0


def test_position_gain() -> None:
    """Gain, loss, and break-even."""
    holding = {
        "ticker": "AAPL",
        "shares": 10,
        "cost_basis": 150,
        "current_price": 175,
        "sector": "Technology",
    }

    assert position_gain(holding) == 250

    holding["current_price"] = 125
    assert position_gain(holding) == -250

    holding["current_price"] = 150
    assert position_gain(holding) == 0


def test_position_return_pct() -> None:
    """Ordinary case and cost basis of zero."""
    holding = {
        "ticker": "AAPL",
        "shares": 10,
        "cost_basis": 100,
        "current_price": 125,
        "sector": "Technology",
    }

    assert position_return_pct(holding) == 25

    holding["cost_basis"] = 0
    assert position_return_pct(holding) == 0


def test_total_value() -> None:
    """Several holdings, one holding, and an empty list."""
    holdings = [
        {
            "ticker": "AAPL",
            "shares": 10,
            "cost_basis": 100,
            "current_price": 150,
            "sector": "Technology",
        },
        {
            "ticker": "KO",
            "shares": 5,
            "cost_basis": 50,
            "current_price": 60,
            "sector": "Consumer",
        },
    ]

    assert total_value(holdings) == 1800
    assert total_value(holdings[:1]) == 1500
    assert total_value([]) == 0


def test_total_gain() -> None:
    """Mix of gains and losses, and an empty list."""
    holdings = [
        {
            "ticker": "AAPL",
            "shares": 10,
            "cost_basis": 100,
            "current_price": 150,
            "sector": "Technology",
        },
        {
            "ticker": "KO",
            "shares": 5,
            "cost_basis": 60,
            "current_price": 50,
            "sector": "Consumer",
        },
    ]

    assert total_gain(holdings) == 450
    assert total_gain([]) == 0


def test_allocation_by_key() -> None:
    """Group by ticker and sector; check percentages and empty list."""
    holdings = [
        {
            "ticker": "AAPL",
            "shares": 10,
            "cost_basis": 100,
            "current_price": 100,
            "sector": "Technology",
        },
        {
            "ticker": "MSFT",
            "shares": 10,
            "cost_basis": 100,
            "current_price": 100,
            "sector": "Technology",
        },
        {
            "ticker": "KO",
            "shares": 10,
            "cost_basis": 100,
            "current_price": 200,
            "sector": "Consumer",
        },
    ]

    ticker_allocation = allocation_by_key(holdings, "ticker")
    sector_allocation = allocation_by_key(holdings, "sector")

    assert ticker_allocation["AAPL"] == pytest.approx(25)
    assert ticker_allocation["KO"] == pytest.approx(50)

    assert sector_allocation["Technology"] == pytest.approx(50)
    assert sector_allocation["Consumer"] == pytest.approx(50)

    assert sum(ticker_allocation.values()) == pytest.approx(100)
    assert allocation_by_key([], "ticker") == {}


def test_find_concentrated() -> None:
    """One over the limit, none over, and exactly at the limit."""
    holdings = [
        {
            "ticker": "AAPL",
            "shares": 10,
            "cost_basis": 100,
            "current_price": 150,
            "sector": "Technology",
        },
        {
            "ticker": "KO",
            "shares": 10,
            "cost_basis": 100,
            "current_price": 50,
            "sector": "Consumer",
        },
    ]

    assert find_concentrated(holdings, 75) == []
    assert find_concentrated(holdings, 74) == ["AAPL"]
    assert find_concentrated(holdings, 25) == ["AAPL"]


def test_best_and_worst() -> None:
    """Ordinary case, tie, one holding, and empty list."""
    holdings = [
        {
            "ticker": "AAPL",
            "shares": 10,
            "cost_basis": 100,
            "current_price": 150,
            "sector": "Technology",
        },
        {
            "ticker": "KO",
            "shares": 10,
            "cost_basis": 100,
            "current_price": 80,
            "sector": "Consumer",
        },
    ]

    assert best_and_worst(holdings) == ("AAPL", "KO")
    assert best_and_worst(holdings[:1]) == ("AAPL", "AAPL")

    tied_holdings = [
        {
            "ticker": "AAPL",
            "shares": 10,
            "cost_basis": 100,
            "current_price": 150,
            "sector": "Technology",
        },
        {
            "ticker": "MSFT",
            "shares": 10,
            "cost_basis": 100,
            "current_price": 150,
            "sector": "Technology",
        },
    ]

    assert best_and_worst(tied_holdings) == ("AAPL", "AAPL")

    with pytest.raises(ValueError):
        best_and_worst([])


def test_show_allocation_chart(monkeypatch) -> None:
    """Tests that the allocation chart is displayed."""
    holdings = [
        {
            "ticker": "AAPL",
            "shares": 10,
            "cost_basis": 150,
            "current_price": 175,
            "sector": "Technology",
        }
    ]

    shown = []

    def fake_show():
        shown.append(True)

    monkeypatch.setattr(portfolio.plt, "show", fake_show)

    show_allocation_chart(holdings)

    assert shown == [True]

    portfolio.plt.close("all")

