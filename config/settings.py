from dataclasses import dataclass, field
from decimal import Decimal, InvalidOperation
import os


@dataclass(frozen=True, slots=True)
class StrategyConfig:
    strategy_id: str
    broker: str
    api_key: str
    api_secret: str = field(repr=False)
    is_paper: bool
    min_order_usd: Decimal

    def __post_init__(self) -> None:
        if not isinstance(self.strategy_id, str) or not self.strategy_id.strip():
            raise ValueError("strategy_id must be a non-empty string")
        if not isinstance(self.broker, str) or not self.broker.strip():
            raise ValueError("broker must be a non-empty string")
        if not isinstance(self.api_key, str) or not self.api_key.strip():
            raise ValueError("api_key must be a non-empty string")
        if not isinstance(self.api_secret, str) or not self.api_secret.strip():
            raise ValueError("api_secret must be a non-empty string")
        if self.is_paper is not True:
            raise ValueError("is_paper must be True (paper trading only)")
        if not isinstance(self.min_order_usd, Decimal):
            raise TypeError("min_order_usd must be a Decimal")
        if not self.min_order_usd.is_finite() or self.min_order_usd <= 0:
            raise ValueError("min_order_usd must be greater than 0")


@dataclass(frozen=True, slots=True)
class ExecutionSettings:
    strategies: dict[str, StrategyConfig]

    def __post_init__(self) -> None:
        if not isinstance(self.strategies, dict) or not self.strategies:
            raise ValueError("strategies must be a non-empty dict")
        for strategy_id, config in self.strategies.items():
            if not isinstance(config, StrategyConfig):
                raise TypeError(f"Config for '{strategy_id}' must be a StrategyConfig")
            if strategy_id != config.strategy_id:
                raise ValueError(f"Key '{strategy_id}' does not match config strategy_id '{config.strategy_id}'")

    @classmethod
    def from_env(cls) -> "ExecutionSettings":
        def _require(var_name: str) -> str:
            value = os.environ.get(var_name, "").strip()
            if not value:
                raise ValueError(f"Missing required environment variable: {var_name}")
            return value

        raw_strategies = _require("STRATEGIES")
        strategy_ids: list[str] = []
        for item in raw_strategies.split(","):
            if item.strip():
                strategy_ids.append(item.strip())

        if not strategy_ids:
            raise ValueError("STRATEGIES must contain at least one strategy ID")

        strategies: dict[str, StrategyConfig] = {}
        for strategy_id in strategy_ids:
            if strategy_id in strategies:
                raise ValueError(f"Duplicate strategy ID in STRATEGIES: '{strategy_id}'")

            prefix = f"STRATEGY_{strategy_id.upper()}_"

            raw_is_paper = _require(f"{prefix}IS_PAPER").lower()
            if raw_is_paper == "true":
                is_paper = True
            elif raw_is_paper == "false":
                is_paper = False
            else:
                raise ValueError(f"{prefix}IS_PAPER must be 'true' or 'false'")

            raw_min_order = _require(f"{prefix}MIN_ORDER_USD")
            try:
                min_order_usd = Decimal(raw_min_order)
            except InvalidOperation:
                raise ValueError(f"{prefix}MIN_ORDER_USD must be a valid decimal")

            strategies[strategy_id] = StrategyConfig(
                strategy_id=strategy_id,
                broker=_require(f"{prefix}BROKER"),
                api_key=_require(f"{prefix}API_KEY"),
                api_secret=_require(f"{prefix}API_SECRET"),
                is_paper=is_paper,
                min_order_usd=min_order_usd,
            )

        return cls(strategies=strategies)

    def get_strategy(self, strategy_id: str) -> StrategyConfig:
        if strategy_id not in self.strategies:
            raise ValueError(f"Unknown strategy: '{strategy_id}'")
        return self.strategies[strategy_id]
