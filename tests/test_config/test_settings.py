from decimal import Decimal
import pytest
from config.settings import ExecutionSettings, StrategyConfig


def _set_strategy_env(
    monkeypatch,
    strategy_id="example",
    broker="alpaca",
    api_key="key123",
    api_secret="secret456",
    is_paper="true",
    min_order_usd="10.00",
):
    prefix = f"STRATEGY_{strategy_id.upper()}_"
    monkeypatch.setenv(f"{prefix}BROKER", broker)
    monkeypatch.setenv(f"{prefix}API_KEY", api_key)
    monkeypatch.setenv(f"{prefix}API_SECRET", api_secret)
    monkeypatch.setenv(f"{prefix}IS_PAPER", is_paper)
    monkeypatch.setenv(f"{prefix}MIN_ORDER_USD", min_order_usd)


def test_empty_fields():
    with pytest.raises(ValueError):
        StrategyConfig("", "alpaca", "key123", "secret456", True, Decimal("10.00"))

    with pytest.raises(ValueError):
        StrategyConfig("example", "   ", "key123", "secret456", True, Decimal("10.00"))

    with pytest.raises(ValueError):
        StrategyConfig("example", "alpaca", "", "secret456", True, Decimal("10.00"))

    with pytest.raises(ValueError):
        StrategyConfig("example", "alpaca", "key123", " ", True, Decimal("10.00"))


def test_is_paper_not_true():
    for invalid_value in (False, 1, "true"):
        with pytest.raises(ValueError):
            StrategyConfig("example", "alpaca", "key123", "secret456", invalid_value, Decimal("10.00"))


def test_invalid_min_order():
    with pytest.raises(TypeError):
        StrategyConfig("example", "alpaca", "key123", "secret456", True, 10.0)

    for invalid_amount in (Decimal("0"), Decimal("-5"), Decimal("NaN"), Decimal("Infinity")):
        with pytest.raises(ValueError):
            StrategyConfig("example", "alpaca", "key123", "secret456", True, invalid_amount)


def test_valid_strategy_from_env(monkeypatch):
    monkeypatch.setenv("STRATEGIES", "example")
    _set_strategy_env(monkeypatch)

    settings = ExecutionSettings.from_env()
    strategy = settings.get_strategy("example")

    assert strategy.strategy_id == "example"
    assert strategy.broker == "alpaca"
    assert strategy.api_key == "key123"
    assert strategy.api_secret == "secret456"
    assert strategy.is_paper is True
    assert strategy.min_order_usd == Decimal("10.00")


def test_unknown_strategy(monkeypatch):
    monkeypatch.setenv("STRATEGIES", "example")
    _set_strategy_env(monkeypatch)

    settings = ExecutionSettings.from_env()
    with pytest.raises(ValueError):
        settings.get_strategy("unknown")


def test_load_multiple_strategies(monkeypatch):
    monkeypatch.setenv("STRATEGIES", "ema, momentum")
    _set_strategy_env(monkeypatch, strategy_id="ema", api_key="key_ema", min_order_usd="10.00")
    _set_strategy_env(monkeypatch, strategy_id="momentum", api_key="key_mom", min_order_usd="25.50")

    settings = ExecutionSettings.from_env()

    assert settings.get_strategy("ema").api_key == "key_ema"
    assert settings.get_strategy("ema").min_order_usd == Decimal("10.00")
    assert settings.get_strategy("momentum").api_key == "key_mom"
    assert settings.get_strategy("momentum").min_order_usd == Decimal("25.50")


def test_missing_env_vars(monkeypatch):
    monkeypatch.delenv("STRATEGIES", raising=False)
    with pytest.raises(ValueError):
        ExecutionSettings.from_env()

    for invalid_value in ("", "   ", " , , "):
        monkeypatch.setenv("STRATEGIES", invalid_value)
        with pytest.raises(ValueError):
            ExecutionSettings.from_env()

    monkeypatch.setenv("STRATEGIES", "example")
    _set_strategy_env(monkeypatch)
    monkeypatch.delenv("STRATEGY_EXAMPLE_API_KEY")
    with pytest.raises(ValueError):
        ExecutionSettings.from_env()


def test_duplicate_strategy(monkeypatch):
    monkeypatch.setenv("STRATEGIES", "example, example")
    _set_strategy_env(monkeypatch)

    with pytest.raises(ValueError):
        ExecutionSettings.from_env()


def test_invalid_is_paper_env(monkeypatch):
    monkeypatch.setenv("STRATEGIES", "example")

    for invalid_value in ("false", "FALSE", "yes", "invalid"):
        _set_strategy_env(monkeypatch, is_paper=invalid_value)
        with pytest.raises(ValueError):
            ExecutionSettings.from_env()


def test_invalid_min_order_env(monkeypatch):
    monkeypatch.setenv("STRATEGIES", "example")

    for invalid_value in ("invalid", "0", "-10"):
        _set_strategy_env(monkeypatch, min_order_usd=invalid_value)
        with pytest.raises(ValueError):
            ExecutionSettings.from_env()


def test_invalid_strategies_dict():
    with pytest.raises(ValueError):
        ExecutionSettings(strategies={})

    config = StrategyConfig("example", "alpaca", "key123", "secret456", True, Decimal("10.00"))

    with pytest.raises(ValueError):
        ExecutionSettings(strategies={"wrong_key": config})

    with pytest.raises(TypeError):
        ExecutionSettings(strategies={"example": "not_a_config"})
