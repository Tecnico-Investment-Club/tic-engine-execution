from datetime import datetime, timezone
from decimal import Decimal
import pytest
from core.models.portfolio import Portfolio
from core.models.position import Position



AAPL = Position(uid="1", symbol="AAPL", quantity=Decimal("1378"), market_value_usd=Decimal("643123"))

#test valid 
def test_valid_portfolio():
    portfolio = Portfolio(cash=Decimal("111323"), positions={"AAPL": AAPL})

    assert portfolio.cash == Decimal("111323")
    assert portfolio.timestamp.tzinfo is not None


# portfolio["X"] returns the position, or none
def test_getitem():
    portfolio = Portfolio(cash=Decimal("1000"), positions={"AAPL": AAPL})

    assert portfolio["AAPL"] == AAPL
    assert portfolio["NVDIA"] is None

#types
def test_cash_is_float():
    with pytest.raises(TypeError):
        Portfolio(cash=123123.1323, positions={"AAPL": AAPL})


def test_positions_is_list():
    with pytest.raises(TypeError):
        Portfolio(cash=Decimal("1131231"), positions=[AAPL])


def test_position_value_wrong_type():
    with pytest.raises(TypeError):
        Portfolio(cash=Decimal("132145"), positions={"AAPL": "iaduwadiafiuagwf"})


#values
def test_cash_negative():
    with pytest.raises(ValueError):
        Portfolio(cash=Decimal("-1"), positions={"AAPL": AAPL})


#key and position name no equal
def test_key_does_not_match_symbol():
    with pytest.raises(ValueError):
        Portfolio(cash=Decimal("1321321"), positions={"NVDIA": AAPL})
