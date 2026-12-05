from decimal import Decimal
import pytest
from core.models.weights import Weights



def test_weights():
    weights = Weights(weights={"AAPL": Decimal("0.5"), "NVDIA": Decimal("0.5")})
    assert weights.weights["AAPL"] == Decimal("0.5")

    
def test_weight_zero_ok():
    Weights(weights={"AAPL": Decimal("0")})


def test_empty_weights_allowed():
    Weights(weights={})

#test types
def test_weights_not_a_dict():
    with pytest.raises(TypeError):
        Weights(weights=[("AAPL", Decimal("0.5"))])


def test_weight_is_float():
    with pytest.raises(TypeError):
        Weights(weights={"AAPL": 0.5})


def test_key_not_string():
    with pytest.raises(TypeError):
        Weights(weights={1: Decimal("0.5")})

#values
def test_sum_above_one():
    with pytest.raises(ValueError):
        Weights(weights={"AAPL": Decimal("0.6"), "NVDIA": Decimal("0.5")})


#one negativce value in sum over one
def test_negative_weight_hidden_in_sum():
    with pytest.raises(ValueError):
        Weights(weights={"AAPL": Decimal("1.5"), "NVDIA": Decimal("-0.6")})

def test_weight_nan():
    with pytest.raises(ValueError):
        Weights(weights={"AAPL": Decimal("NaN")})


def test_empty_asset_name():
    with pytest.raises(ValueError):
        Weights(weights={"": Decimal("0.1")})