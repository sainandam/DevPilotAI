from typing import Any


def safe_get(data: dict, *keys, default=None) -> Any:
    current = data
    for key in keys:
        if not isinstance(current, dict):
            return default
        current = current.get(key, default)
        if current is default and key != keys[-1]:
            return default
    return current
