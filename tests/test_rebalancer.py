import pytest
from decimal import Decimal
from datetime import timezone, datetime
from core.rebalancer import Rebalancer
from core.models.order import Order
from core.models.portfolio import Portfolio
from core.models.position import Position
from core.models.weights import Weights
from config.enums import OrderSide
FIXED_TIMESTAMP = datetime(2026, 12, 20, 12, 0, tzinfo=timezone.utc)

BTC_POSITION = Position(uid="1", symbol="BTC/USD", quantity=Decimal("0.05"), market_value_usd=Decimal("5000"))
SOL_POSITION = Position(uid="2", symbol="SOL/USD", quantity=Decimal("20"), market_value_usd=Decimal("3000"))

MIXED_PORTFOLIO = Portfolio(
    cash=Decimal("2000"),
    positions={"BTC/USD": BTC_POSITION, "SOL/USD": SOL_POSITION},
    timestamp=FIXED_TIMESTAMP,
)
CASH_ONLY_PORTFOLIO = Portfolio(cash=Decimal("10000"), positions={}, timestamp=FIXED_TIMESTAMP)

ZERO_SOL_WEIGHTS = Weights(weights={"BTC/USD": Decimal("0.5"), "SOL/USD": Decimal("0")})
EMPTY_WEIGHTS = Weights(weights={})
TARGET_WEIGHTS = Weights(weights={
    "BTC/USD": Decimal("0.4"),
    "ETH/USD": Decimal("0.1"),
    "SOL/USD": Decimal("0.15"),
    "XRP/USD": Decimal("0.05"),
    "HYPE/USD": Decimal("0.3"),
})

def test_create_rebalancer():
    rebalancer = Rebalancer()
    assert hasattr(rebalancer,"calculate_orders")
    assert callable(getattr(rebalancer,"calculate_orders"))


def test_rebalancing_only_buys_from_zero():
    rebalancer = Rebalancer()
    list_of_orders = rebalancer.calculate_orders(CASH_ONLY_PORTFOLIO,TARGET_WEIGHTS,Decimal("0.000001"))
    
    expected_order_1 = Order(asset="BTC/USD",notional=Decimal("4000"),side=OrderSide.BUY,close_position=False)
    expected_order_2 = Order(asset="ETH/USD",notional=Decimal("1000"),side=OrderSide.BUY,close_position=False)
    expected_order_3 = Order(asset="SOL/USD",notional=Decimal("1500"),side=OrderSide.BUY,close_position=False)
    expected_order_4 = Order(asset="XRP/USD",notional=Decimal("500") ,side=OrderSide.BUY,close_position=False)
    expected_order_5 = Order(asset="HYPE/USD",notional=Decimal("3000"),side=OrderSide.BUY,close_position=False)

    assert expected_order_1 in list_of_orders
    assert expected_order_2 in list_of_orders
    assert expected_order_3 in list_of_orders
    assert expected_order_4 in list_of_orders
    assert expected_order_5 in list_of_orders
    assert len(list_of_orders) == 5

def test_normal_rebalancing_buying_and_selling():
    rebalancer = Rebalancer()
    list_of_orders = rebalancer.calculate_orders(MIXED_PORTFOLIO,TARGET_WEIGHTS,Decimal("0.001"))

    expected_order_1 = Order(asset="BTC/USD",notional=Decimal("1000"),side=OrderSide.SELL,close_position=False)
    expected_order_2 = Order(asset="SOL/USD",notional=Decimal("1500"),side=OrderSide.SELL,close_position=False)
    expected_order_3 = Order(asset="ETH/USD",notional=Decimal("1000"),side=OrderSide.BUY,close_position=False)
    expected_order_4 = Order(asset="XRP/USD",notional=Decimal("500"),side=OrderSide.BUY,close_position=False)
    expected_order_5 = Order(asset="HYPE/USD",notional=Decimal("3000"),side=OrderSide.BUY,close_position=False)

    assert expected_order_1 in list_of_orders
    assert expected_order_2 in list_of_orders
    assert expected_order_3 in list_of_orders
    assert expected_order_4 in list_of_orders
    assert expected_order_5 in list_of_orders
    assert len(list_of_orders) == 5
    

def test_rebalancing_with_weird_numbers():
    rebalancer = Rebalancer()
    weird_amount_cash = Decimal("29375622937615")

    weird_btc_position = Position(uid="1", symbol="BTC/USD", quantity=Decimal("0.05"), market_value_usd=Decimal("54239478"))

    weird_sol_position = Position(uid="2", symbol="SOL/USD", quantity=Decimal("20"), market_value_usd=Decimal("31231317"))
    weird_porfolio = Portfolio(cash=weird_amount_cash,positions={"BTC/USD":weird_btc_position,"SOL/USD":weird_sol_position})

    list_orders = rebalancer.calculate_orders(weird_porfolio,TARGET_WEIGHTS,min_order_usd=Decimal("1"))

    expected_order_1 = Order(asset="BTC/USD",notional=Decimal("11750229123886"),side=OrderSide.BUY,close_position=False)
    expected_order_2 = Order(asset="ETH/USD",notional=Decimal("2937570840841"),side=OrderSide.BUY,close_position=False)
    expected_order_3 = Order(asset="SOL/USD",notional=Decimal("4406325029944.5"),side=OrderSide.BUY,close_position=False)
    expected_order_4 = Order(asset="XRP/USD",notional=Decimal("1468785420420.5"),side=OrderSide.BUY,close_position=False)
    expected_order_5 = Order(asset="HYPE/USD",notional=Decimal("8812712522523"),side=OrderSide.BUY,close_position=False)

    assert expected_order_1 in list_orders
    assert expected_order_2 in list_orders
    assert expected_order_3 in list_orders
    assert expected_order_4 in list_orders
    assert expected_order_5 in list_orders
    assert len(list_orders) == 5


def test_no_orders_bellow_minimun():
    rebalancer = Rebalancer()
    list_orders = rebalancer.calculate_orders(MIXED_PORTFOLIO,TARGET_WEIGHTS,min_order_usd=Decimal("10000000000000000000000000000"))
    
    assert len(list_orders) == 0


def test_order_can_be_exactly_minimun():
    
    rebalancer = Rebalancer()
    list_of_orders = rebalancer.calculate_orders(MIXED_PORTFOLIO,TARGET_WEIGHTS,Decimal("500"))

    expected_order_1 = Order(asset="BTC/USD",notional=Decimal("1000"),side=OrderSide.SELL,close_position=False)
    expected_order_2 = Order(asset="SOL/USD",notional=Decimal("1500"),side=OrderSide.SELL,close_position=False)
    expected_order_3 = Order(asset="ETH/USD",notional=Decimal("1000"),side=OrderSide.BUY,close_position=False)
    expected_order_4 = Order(asset="XRP/USD",notional=Decimal("500"),side=OrderSide.BUY,close_position=False)
    expected_order_5 = Order(asset="HYPE/USD",notional=Decimal("3000"),side=OrderSide.BUY,close_position=False)

    assert expected_order_4 in list_of_orders


def test_target_weight_empty_gives_order_with_close_position():
    rebalancer = Rebalancer()
    list_orders = rebalancer.calculate_orders(MIXED_PORTFOLIO,EMPTY_WEIGHTS,Decimal("0.1111"))

    expected_order_1 = Order(asset="BTC/USD",notional=Decimal("5000"),side=OrderSide.SELL,close_position=True)
    expected_order_2 = Order(asset="SOL/USD",notional=Decimal("3000"),side=OrderSide.SELL,close_position=True)

    assert expected_order_1 in list_orders
    assert expected_order_2 in list_orders


def test_weights_with_target_notational_zero_give_order_with_close_position():
    rebalancer = Rebalancer()
    list_orders = rebalancer.calculate_orders(MIXED_PORTFOLIO,ZERO_SOL_WEIGHTS,min_order_usd=Decimal("0.00001"))

    expected_order_1 = Order(asset="SOL/USD",notional=Decimal("3000"),side=OrderSide.SELL,close_position=True)

    assert expected_order_1 in list_orders
    assert len(list_orders) == 1



def test_zero_weight_for_asset_not_held_gives_no_order():
    rebalancer = Rebalancer()
    zero_eth_weights = Weights(weights={"BTC/USD": Decimal("0.5"), "SOL/USD": Decimal("0.3"), "ETH/USD": Decimal("0")})
    list_orders = rebalancer.calculate_orders(MIXED_PORTFOLIO,zero_eth_weights,Decimal("1"))

    assert len(list_orders) == 0




def test_sells_come_before_buys():
    rebalancer = Rebalancer()
    list_of_orders = rebalancer.calculate_orders(MIXED_PORTFOLIO,TARGET_WEIGHTS,Decimal("0.001"))

    expected_order_1 = Order(asset="BTC/USD",notional=Decimal("1000"),side=OrderSide.SELL,close_position=False)
    expected_order_2 = Order(asset="SOL/USD",notional=Decimal("1500"),side=OrderSide.SELL,close_position=False)
    expected_order_3 = Order(asset="ETH/USD",notional=Decimal("1000"),side=OrderSide.BUY,close_position=False)
    expected_order_4 = Order(asset="XRP/USD",notional=Decimal("500"),side=OrderSide.BUY,close_position=False)
    expected_order_5 = Order(asset="HYPE/USD",notional=Decimal("3000"),side=OrderSide.BUY,close_position=False)

    list_sells = list_of_orders[:2]
    list_buys = list_of_orders[2:]
    assert expected_order_1 in list_sells
    assert expected_order_2 in list_sells
    assert expected_order_3 in list_buys 
    assert expected_order_4 in list_buys
    assert expected_order_5 in list_buys
    assert len(list_sells) == 2
    assert len(list_buys) == 3

 

























