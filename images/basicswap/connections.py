"""Umbrel wallet connection presets. Persist both choices and verified logins together."""
import json
import os
from pathlib import Path

from electrum_settings import COINS

SETTINGS = Path("/data/orderbook/umbrel-wallet-servers.json")
INDEXES = {
    "fulcrum": ("FULCRUM", "10.21.21.200", 50002),
    "fulcrum-pruned": ("FULCRUM_PRUNED", "10.21.21.74", 50001),
    "electrs": ("ELECTRS", "10.21.21.10", 50001),
    "electrs-pruned": ("ELECTRS_PRUNED", "10.21.21.70", 50001),
}
NODES = {"btc": ("BTC_RPC", "10.21.21.8", 8332), "xbt": ("XBT_RPC", "10.21.21.62", 18443)}
LABELS = {"public": "Public Electrum servers", "fulcrum": "Local Fulcrum",
          "fulcrum-pruned": "Local Fulcrum (pruned)", "electrs": "Local Electrs",
          "electrs-pruned": "Local Electrs (pruned)", "rpc": "Local node (RPC)"}


def endpoint(preset):
    name, host, port = preset
    return os.environ.get("BSX_" + name + "_HOST") or host, int(os.environ.get("BSX_" + name + "_PORT") or port)


def load():
    try:
        return json.loads(SETTINGS.read_text())
    except FileNotFoundError:
        return {ticker: {"mode": "public"} for ticker in COINS}


def selection():
    settings = load()
    return {ticker: settings[ticker]["mode"] for ticker in COINS}


def local_server(preset):
    host, port = endpoint(INDEXES[preset])
    return f"{host}:{port}:t"


def rpc_login(coin):
    saved = load()[coin]["login"]
    if (saved["host"], saved["port"]) != endpoint(NODES[coin]):
        raise ValueError("The node address changed. Verify the RPC login again.")
    return saved


def save(coin, mode, user="", password=""):
    from electrum_settings import verify_index
    from node_rpc import NodeRPC
    from setup_wallets import CONFIG, atomic_file
    if coin not in COINS or mode not in LABELS:
        raise ValueError("Choose a wallet and a supported connection.")
    settings = load()
    config = json.loads(CONFIG.read_text())
    wallet = config["chainclients"][COINS[coin]]
    entry = {"mode": mode}
    if mode in INDEXES:
        from basicswap.ui.managed_tor import preference
        if preference(config.get("use_tor", False)):
            raise ValueError("Disable the Tor preference before choosing a local Electrum preset.")
    if mode == "rpc":
        host, port = endpoint(NODES[coin])
        if user or password:
            if not user or not password or ":" in user or any(c in user + password for c in "/?#[]\t\r\n\x00"):
                raise ValueError("Enter a valid RPC username and password.")
            login = {"host": host, "port": port, "user": user, "password": password}
        elif settings[coin].get("login"):
            login = rpc_login(coin)
        else:
            raise ValueError("Enter the username and password from the node's RPC connection settings.")
        NodeRPC(coin, login).verify()
        entry["login"] = login
    else:
        if wallet.get("connection_type") == "rpc":
            raise ValueError("Switch this coin to Light Wallet in BasicSwap and restart before changing its server.")
        if mode != "public":
            verify_index(coin, mode)
    settings[coin] = entry
    atomic_file(SETTINGS, json.dumps(settings))
