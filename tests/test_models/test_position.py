from dataclasses import FrozenInstanceError
from decimal import Decimal
import pytest
from core.models.position import Position


#creates postion
def test_valid_position():
    position = Position(uid="1", symbol="AAPL", quantity=Decimal("1764"), market_value_usd=Decimal("67412"))

    assert position.symbol == "AAPL"
    assert position.quantity == Decimal("1764")
    assert position.market_value_usd == Decimal("67412")


def test_zero_quantity_allowed():
    position = Position(uid="1", symbol="AAPL", quantity=Decimal("0"), market_value_usd=Decimal("0"))

    assert position.quantity == Decimal("0")

#test types
def test_quantity_is_float():
    with pytest.raises(TypeError):
        Position(uid="1", symbol="AAPL", quantity=2.2342, market_value_usd=Decimal("23242"))


def test_market_value_is_float():
    with pytest.raises(TypeError):
        Position(uid="1", symbol="AAPL", quantity=Decimal("163"), market_value_usd=7437.131)


def test_symbol_not_string():
    with pytest.raises(TypeError):
        Position(uid="1", symbol=None, quantity=Decimal("132"), market_value_usd=Decimal("132"))


#values
def test_quantity_negative():
    with pytest.raises(ValueError):
        Position(uid="1", symbol="AAPL", quantity=Decimal("-1"), market_value_usd=Decimal("198379"))


def test_quantity_nan():
    with pytest.raises(ValueError):
        Position(uid="1", symbol="AAPL", quantity=Decimal("NaN"), market_value_usd=Decimal("13210"))


def test_market_value_negative():
    with pytest.raises(ValueError):
        Position(uid="1", symbol="AAPL", quantity=Decimal("132123"), market_value_usd=Decimal("-1"))


def test_symbol_empty():
    with pytest.raises(ValueError):
        Position(uid="1", symbol="", quantity=Decimal("1731"), market_value_usd=Decimal("14145"))

