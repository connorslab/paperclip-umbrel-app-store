"""Confirm possession of Umbrel's per-app credential for owner actions."""
import hmac
import os
from pathlib import Path
from threading import Lock


_login_lock = Lock()


def owner_password(value):
    expected = os.environ.get("APP_PASSWORD", "")
    return len(expected) >= 12 and hmac.compare_digest(value.encode(), expected.encode())


def unlock_password(entered):
    if owner_password(entered):
        return Path("/data/orderbook/wallet-password").read_text().strip()
    return entered


def unlock_after_login(client, entered):
    # An installation may have a separate website password with no wallet authority.
    if not owner_password(entered):
        return
    with _login_lock:
        if not client.isSystemUnlocked():
            client.unlockWallets(unlock_password(entered))
