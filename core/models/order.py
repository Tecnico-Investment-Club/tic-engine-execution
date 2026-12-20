from decimal import Decimal
from dataclasses import dataclass   
from config.enums import OrderSide
from math import isfinite
@dataclass(frozen=True,slots=True,kw_only=True)
class Order():
    asset:str
    notional : Decimal
    side: OrderSide
    close_position: bool = False


    def __str__(self):
        return f"Symbol: {self.asset}, Notional: {self.notional}, Side: {self.side.value}"  

    def __post_init__(self):
        if not ( isinstance(self.asset,str) and isinstance(self.notional,Decimal) and isinstance(self.side,OrderSide)):
            raise TypeError(f"incorrect types, symbol expected str got {type(self.asset)}, notation expected Decimal , got {type(self.notional)}, side expected OrderSide got, type{type(self.side)}")
        #the order value shoudl be positive, if sell its represented by the side
        if not (self.notional.is_finite() and self.notional > 0):
            if self.close_position == False:
                raise ValueError(f"incorrect value for notational, must be finife and greater than zero , got {self.notional} and of type {type(self.notional)}")
        if self.asset == "":
            raise ValueError(f"assset cant be an empty string")
