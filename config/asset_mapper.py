import json
from pathlib import Path


class AssetMapper:
    def __init__(self, assets_path: str | Path = "config/assets.json") -> None:
        entries = json.loads(Path(assets_path).read_text(encoding="utf-8"))
        if not isinstance(entries, dict) or not entries:
            raise ValueError("Assets config must be a non-empty dict.")

        self._to_broker: dict[str, dict[str, str]] = {}
        self._to_internal: dict[str, dict[str, str]] = {}

        for broker, mappings in entries.items():
            if not isinstance(broker, str) or not broker.strip():
                raise ValueError(f"Invalid broker name: '{broker}'")
            if not isinstance(mappings, dict) or not mappings:
                raise ValueError(f"Mappings for '{broker}' must be a non-empty dict")

            reverse_mappings: dict[str, str] = {}
            for asset_id, symbol in mappings.items():
                if not isinstance(asset_id, str) or not asset_id.strip():
                    raise ValueError(f"Asset ID in '{broker}' must be a non-empty string")
                if not isinstance(symbol, str) or not symbol.strip():
                    raise ValueError(f"Symbol for '{asset_id}' in '{broker}' must be a non-empty string")
                if symbol in reverse_mappings:
                    raise ValueError(f"Duplicate symbol '{symbol}' for broker '{broker}'")
                reverse_mappings[symbol] = asset_id

            self._to_broker[broker] = dict(mappings)
            self._to_internal[broker] = reverse_mappings

    def to_broker_symbol(self, asset_id: str, broker: str) -> str:
        if broker not in self._to_broker:
            raise ValueError(f"Unsupported broker: '{broker}'")
        if asset_id not in self._to_broker[broker]:
            raise ValueError(f"Unsupported asset '{asset_id}' for broker '{broker}'")
        return self._to_broker[broker][asset_id]

    def to_internal_asset(self, broker_symbol: str, broker: str) -> str:
        if broker not in self._to_internal:
            raise ValueError(f"Unsupported broker: '{broker}'")
        if broker_symbol not in self._to_internal[broker]:
            raise ValueError(f"Unsupported symbol '{broker_symbol}' for broker '{broker}'")
        return self._to_internal[broker][broker_symbol]
