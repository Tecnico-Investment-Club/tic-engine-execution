from dataclasses import FrozenInstanceError
from decimal import Decimal
import pytest
from config.enums import OrderSide
from core.models.order import Order


#create correct order
def test_valid_order():
    order = Order(asset="AAPL", notional=Decimal("131313"), side=OrderSide.BUY)

    assert order.asset == "AAPL"
    assert order.notional == Decimal("131313")
    assert order.side == OrderSide.BUY

#test types
def test_asset_not_string():
    with pytest.raises(TypeError):
        Order(asset=123, notional=Decimal("97384"), side=OrderSide.BUY)


def test_notional_is_float():
    with pytest.raises(TypeError):
        Order(asset="AAPL", notional=132131.57, side=OrderSide.BUY)


def test_side_is_not_enum():
    with pytest.raises(TypeError):
        Order(asset="AAPL", notional=Decimal("13121"), side="buy")


#test values
def test_notional_zero():
    with pytest.raises(ValueError):
        Order(asset="AAPL", notional=Decimal("0"), side=OrderSide.BUY)


def test_notional_negative():
    with pytest.raises(ValueError):
        Order(asset="AAPL", notional=Decimal("-132"), side=OrderSide.BUY)


def test_notional_nan():
    with pytest.raises(ValueError):
        Order(asset="AAPL", notional=Decimal("NaN"), side=OrderSide.BUY)


def test_asset_empty():
    with pytest.raises(ValueError):
        Order(asset="", notional=Decimal("9831"), side=OrderSide.BUY)



def test_enum_works():
    assert OrderSide("buy") == OrderSide.BUY

    with pytest.raises(ValueError):
        OrderSide("bUy")