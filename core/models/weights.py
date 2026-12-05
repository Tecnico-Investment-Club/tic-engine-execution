from dataclasses import dataclass
from decimal import Decimal


#right now it is not immutable, even with the frozen it is still possible to reasign the dict itself, like weight[key]=value. should not be a problem, could add a checker :wq
@dataclass(frozen = True,slots=True,kw_only=True)
class Weights():
    """The percentages of a certain asset"""
    weights: dict[str,Decimal]

    def __post_init__(self):
        if not isinstance(self.weights,dict):
            raise TypeError(f"Incorrect type, weights expected dict got {type(self.weights)}")
         #test types of the keyhs and values:
        for key , value in self.weights.items():
            temp_key = key
            temp_value = value
            if not (isinstance(key,str) and isinstance(value,Decimal)):
                raise TypeError(f"Incorrect types, key expected string , got {type(temp_key)} . Value expected Decimal got {type(temp_value)}")

        for key,value in self.weights.items():
            if key == "":
                raise ValueError("asset cant be an empty string")
            if not (value.is_finite() and value >= 0):
                raise ValueError(f"incorrect values for weigt, weigt for asset {key} got a value of {value}, value must be a postive finite value")

        if not 0<= sum(self.weights.values()) <=1:
            raise ValueError("incorrect weights, value must be between 1 and 0")

        

    def __str__(self) -> str:
        weights_str = ""
        for symbol, weight in self.weights.items():
            weights_str += f"{symbol}: {weight}\n"
        return weights_str