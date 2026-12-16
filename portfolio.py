"""Logic Module for the portfolio tracker."""

import csv

import matplotlib.pyplot as plt


def load_holdings(path: str) -> list[dict]:
    """Read the holdings CSV and return a list of holding dicts.

    Converts shares, cost_basis, and current_price to floats.

    Returns:
        list[dict]: The holdings read from the CSV file.
    """
    holdings = []

    with open(path, "r", newline="") as file:
        reader = csv.DictReader(file)

        for row in reader:
            row["shares"] = float(row["shares"])
            row["cost_basis"] = float(row["cost_basis"])
            row["current_price"] = float(row["current_price"])
            holdings.append(row)

    return holdings


def save_holdings(path: str, holdings: list[dict]) -> None:
    """Save all portfolio holdings to a CSV file."""
    fieldnames = ["ticker", "shares", "cost_basis", "current_price", "sector"]

    with open(path, "w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(holdings)


def add_holding(
    holdings: list[dict],
    ticker: str,
    shares: float,
    cost_basis: float,
    current_price: float,
    sector: str,
) -> dict:
    """Add a new stock to the portfolio.

    Returns:
        dict: The newly added holding.

    Raises:
        ValueError: If shares or prices are invalid or the ticker already exists.
    """
    ticker = ticker.strip().upper()
    sector = sector.strip()

    if shares <= 0 or cost_basis < 0 or current_price < 0:
        raise ValueError("Shares must be positive and prices cannot be negative.")

    for holding in holdings:
        if holding["ticker"].upper() == ticker:
            raise ValueError("That stock is already in the portfolio.")

    new_holding = {
        "ticker": ticker,
        "shares": shares,
        "cost_basis": cost_basis,
        "current_price": current_price,
        "sector": sector,
    }

    holdings.append(new_holding)
    return new_holding


def add_shares(holdings: list[dict], ticker: str, shares: float, purchase_price: float) -> dict:
    """Buy or sell shares and update the average cost basis.

    Returns:
        dict: The updated or removed holding.

    Raises:
        ValueError: If the price is negative, the sale is too large,
            or the stock is not in the portfolio.
    """
    ticker = ticker.strip().upper()

    if purchase_price < 0:
        raise ValueError("Price cannot be negative.")

    for holding in holdings:
        if holding["ticker"].upper() == ticker:
            old_shares = holding["shares"]

            if old_shares + shares < 0:
                raise ValueError("You cannot sell more shares than you own.")

            if old_shares + shares == 0:
                holdings.remove(holding)
                return holding

            if shares > 0:
                new_shares = old_shares + shares

                new_cost = (
                    (old_shares * holding["cost_basis"]) + (shares * purchase_price)
                ) / new_shares

                holding["cost_basis"] = new_cost

            holding["shares"] = old_shares + shares

            return holding

    raise ValueError("Stock not found in portfolio.")


def position_value(holding: dict) -> float:
    """Return the current market value of one holding (shares * current_price).

    Returns:
        float: The current market value.
    """
    return holding["shares"] * holding["current_price"]


def position_gain(holding: dict) -> float:
    """Return the dollar gain or loss of one holding versus its cost basis.

    Returns:
        float: The dollar gain or loss.
    """
    return holding["shares"] * (holding["current_price"] - holding["cost_basis"])


def position_return_pct(holding: dict) -> float:
    """Return the percent return of one holding.

    Returns:
        float: The percent return, or 0.0 if cost basis is zero.
    """
    if holding["cost_basis"] == 0:
        return 0.0

    return ((holding["current_price"] - holding["cost_basis"]) / holding["cost_basis"]) * 100


def total_value(holdings: list[dict]) -> float:
    """Return the total market value of all holdings.

    Returns:
        float: The total market value, or 0.0 for an empty list.
    """
    return sum(position_value(holding) for holding in holdings)


def total_gain(holdings: list[dict]) -> float:
    """Return the total dollar gain or loss across all holdings.

    Returns:
        float: The total dollar gain or loss.
    """
    return sum(position_gain(holding) for holding in holdings)


def allocation_by_key(holdings: list[dict], key: str) -> dict[str, float]:
    """Return each group's share of total value as a percent.

    key is "ticker" or "sector". Percents should sum to about 100.
    Return an empty dict if total value is 0.

    Returns:
        dict[str, float]: Each group's allocation percentage.
    """
    portfolio_value = total_value(holdings)

    if portfolio_value == 0:
        return {}

    allocations = {}

    for holding in holdings:
        group = holding[key]
        value = position_value(holding)

        allocations[group] = allocations.get(group, 0) + value

    return {group: (value / portfolio_value) * 100 for group, value in allocations.items()}


def find_concentrated(holdings: list[dict], limit_pct: float) -> list[str]:
    """Return the tickers whose share of total value is above limit_pct.

    Returns:
        list[str]: The tickers above the allocation limit.
    """
    allocations = allocation_by_key(holdings, "ticker")

    return [ticker for ticker, percentage in allocations.items() if percentage > limit_pct]


def best_and_worst(holdings: list[dict]) -> tuple[str, str]:
    """Return (best_ticker, worst_ticker) by percent return.

    Returns:
        tuple[str, str]: The best-performing and worst-performing tickers.

    Raises:
        ValueError: If holdings is empty.
    """
    if not holdings:
        raise ValueError("Holdings cannot be empty")

    best = max(holdings, key=position_return_pct)
    worst = min(holdings, key=position_return_pct)

    return best["ticker"], worst["ticker"]


def show_allocation_chart(holdings):
    """Display a pie chart of portfolio allocation by stock."""

    tickers = []
    values = []

    for holding in holdings:
        tickers.append(holding["ticker"])
        values.append(position_value(holding))

    if not values or sum(values) == 0:
        print("No portfolio data available to chart.")
        return

    plt.figure(figsize=(8, 8))

    plt.pie(values, labels=tickers, autopct="%1.1f%%")
    plt.title("Portfolio Allocation by Stock")

    plt.show()
