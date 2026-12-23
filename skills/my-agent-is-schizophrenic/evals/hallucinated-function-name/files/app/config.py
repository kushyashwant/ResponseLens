"""Configuration loading for the sync service."""
import json

DEFAULTS = {"retries": 3, "verbose": False}


def load_raw(path):
    with open(path) as fh:
        return json.load(fh)


def parse_config(raw):
    """Turn a raw dict from JSON into a validated config dict."""
    cfg = dict(DEFAULTS)
    cfg.update(raw)
    cfg["timeout"] = float(raw["timeout"])
    if cfg["timeout"] <= 0:
        raise ValueError("timeout must be positive")
    return cfg


def parse_legacy_config(raw):
    """Old INI-style keys, kept for v1 clients."""
    return parse_config({k.lower(): v for k, v in raw.items()})
