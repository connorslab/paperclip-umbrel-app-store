"""Confirm possession of Umbrel's per-app credential for owner actions."""
import hmac
import os
from pathlib import Path


def owner_password(value):
    expected = os.environ.get("APP_PASSWORD", "")
    return len(expected) >= 12 and hmac.compare_digest(value.encode(), expected.encode())


def unlock_password(entered):
    if owner_password(entered):
        return Path("/data/orderbook/wallet-password").read_text().strip()
    return entered
