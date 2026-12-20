from dataclasses import dataclass
from decimal import Decimal
from math import isfinite

@dataclass(frozen=True,slots=True,kw_only=True)
class Position():
    """Internal representation of an asset's position in an account"""
    uid: str
    symbol: str
    quantity: Decimal
    market_value_usd: Decimal

    def __str__(self):
        return f"{self.symbol}: {self.quantity} with an id: {self.uid}"
    
    def __post_init__(self):
        if not (isinstance(self.uid,str) and isinstance(self.symbol,str) and isinstance(self.quantity,Decimal) and isinstance(self.market_value_usd,Decimal)):
            raise TypeError(f"wrong types in parameters, uid expected str got{type(self.uid)}, symbol expected str got {type(self.symbol)}, quantity expected Decimal gtot {type(self.quantity)}, market_value_usd expected Decimal got {type(self.market_value_usd)}")

        if not self.quantity.is_finite() or self.quantity < 0:
            raise ValueError(f"quantityt  incorrect value, ({self.quantity}) must be postitive and finite, type: : {type(self.quantity)}")
        if not self.market_value_usd.is_finite() or self.market_value_usd < 0:
            raise ValueError(f"market_value_usd incorrect value, ({self.market_value_usd}) , must be positive and finite")
        if self.symbol == "":
            raise ValueError("symbol cant be an empty string")
