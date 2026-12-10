from core.models.position import Position
from dataclasses import dataclass,field
from decimal import Decimal
from datetime import datetime,timezone


@dataclass(frozen=True,slots=True,kw_only=True)
class Portfolio():
    """the portofolio at a given moment in time"""
    cash: Decimal 
    positions: dict[str,Position]
    timestamp: datetime = field(default_factory = lambda: datetime.now(timezone.utc))
    
    def __getitem__(self,asset:str)->Position | None:
        return self.positions.get(asset)


    def __post_init__(self):
        if not (isinstance(self.cash,Decimal) and isinstance(self.positions,dict) and isinstance(self.timestamp,datetime)):
            raise TypeError(f"wrong types, cash expected Decimal got {type(self.cash)}, positions expected a dict[str,Positions] got {type(self.positions)}, timestamp expected datetime got {type(self.timestamp)}")

        for key, position in self.positions.items():
            if not (isinstance(key,str) and isinstance(position,Position)):
                raise TypeError(f"wrong types in positions, key expected str got {type(key)}, value expected Position got {type(position)}")
            if key != position.symbol:
                raise ValueError(f"key {key} does not match position symbol {position.symbol}")

        if not self.cash.is_finite() or self.cash < 0:
            raise ValueError(f"Incorret cash amount, no negative values allwoed : {self.cash}")

        if self.timestamp.tzinfo is None:
            raise ValueError("timestamp must be timezone-aware")