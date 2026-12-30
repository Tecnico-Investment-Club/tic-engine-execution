import json
import pytest
from config.asset_mapper import AssetMapper


# valid translations using config/assets.json
def test_valid_to_broker_symbol():
    mapper = AssetMapper()

    assert mapper.to_broker_symbol("btc-usd", "alpaca") == "BTC/USD"
    assert mapper.to_broker_symbol("eth-usd", "alpaca") == "ETH/USD"


def test_valid_to_internal_asset():
    mapper = AssetMapper()

    assert mapper.to_internal_asset("BTC/USD", "alpaca") == "btc-usd"
    assert mapper.to_internal_asset("ETH/USD", "alpaca") == "eth-usd"


# lookup errors
def test_unsupported_broker_raises():
    mapper = AssetMapper()

    with pytest.raises(ValueError):
        mapper.to_broker_symbol("btc-usd", "binance")

    with pytest.raises(ValueError):
        mapper.to_internal_asset("BTC/USD", "binance")


def test_unsupported_asset_raises():
    mapper = AssetMapper()

    with pytest.raises(ValueError):
        mapper.to_broker_symbol("fake-usd", "alpaca")


def test_unsupported_symbol_raises():
    mapper = AssetMapper()

    with pytest.raises(ValueError):
        mapper.to_internal_asset("FAKE/USD", "alpaca")


def test_missing_file_raises(tmp_path):
    with pytest.raises(FileNotFoundError):
        AssetMapper(tmp_path / "does_not_exist.json")


def test_invalid_json_raises(tmp_path):
    invalid_file = tmp_path / "invalid.json"
    invalid_file.write_text("{not valid json")

    with pytest.raises(ValueError):
        AssetMapper(invalid_file)


def test_empty_entries_raises(tmp_path):
    invalid_configs = [
        {},
        {"alpaca": {}},
        {"alpaca": {"": "BTC/USD"}},
        {"alpaca": {"btc-usd": "   "}},
    ]

    file = tmp_path / "invalid.json"
    for config in invalid_configs:
        file.write_text(json.dumps(config))
        with pytest.raises(ValueError):
            AssetMapper(file)


def test_duplicate_symbol_raises(tmp_path):
    dup_file = tmp_path / "duplicate.json"
    dup_file.write_text(
        json.dumps({"alpaca": {"btc-usd": "BTC/USD", "eth-usd": "BTC/USD"}})
    )

    with pytest.raises(ValueError):
        AssetMapper(dup_file)
