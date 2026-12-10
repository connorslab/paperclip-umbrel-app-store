"""Umbrel's private outbound Tor client. Changes take effect on app restart."""
import http.client
import ipaddress
import json
import os
import secrets
import socket
import subprocess
import tempfile
import time
from pathlib import Path
from urllib.parse import urlsplit

from basicswap.util.rfc2440 import rfc2440_hash_password

ROOT = Path("/data/orderbook")
PREFERENCE = ROOT / "umbrel-tor"
HTTP_PROXY = "http://127.0.0.1:19080"


def preference(default=False):
    try:
        return {"enabled": True, "disabled": False}[PREFERENCE.read_text().strip()]
    except FileNotFoundError:
        return default


def save(enabled):
    settings = ROOT / "umbrel-wallet-servers.json"
    if enabled and settings.exists():
        if any(v["mode"] not in ("public", "rpc") for v in json.loads(settings.read_text()).values()):
            raise ValueError("Choose public Electrum or node RPC in Wallet connections before enabling Tor.")
    with tempfile.NamedTemporaryFile(mode="w", dir=ROOT, delete=False) as fp:
        fp.write("enabled\n" if enabled else "disabled\n")
        fp.flush()
        os.fsync(fp.fileno())
    os.replace(fp.name, PREFERENCE)


def start(services, stopping):
    if not preference():
        return
    state = ROOT / "tor"
    state.mkdir(mode=0o700, exist_ok=True)
    password = secrets.token_hex(32)
    child = subprocess.Popen(["tor", "--DataDirectory", str(state),
                              "--SocksPort", "127.0.0.1:19050", "--ControlPort", "127.0.0.1:19051",
                              "--HTTPTunnelPort", "127.0.0.1:19080",
                              "--HashedControlPassword", rfc2440_hash_password(password)])
    services.append(child)
    deadline = time.monotonic() + 180
    while child.poll() is None and not stopping() and time.monotonic() < deadline:
        try:
            with socket.create_connection(("127.0.0.1", 19051), timeout=2) as conn:
                conn.sendall(f'AUTHENTICATE "{password}"\r\nGETINFO status/circuit-established\r\nQUIT\r\n'.encode())
                with conn.makefile("rb") as reply:
                    if b"250-status/circuit-established=1" in reply.read():
                        os.environ["BSX_ACTIVE_TOR_PASSWORD"] = password
                        return
        except OSError:
            pass
        time.sleep(1)
    raise RuntimeError("Tor could not establish a circuit. Check the app logs and restart BasicSwap.")


def configure(config):
    if "BSX_ACTIVE_TOR_PASSWORD" in os.environ:
        config.update(use_tor=True, tor_proxy_host="127.0.0.1", tor_proxy_port=19050,
                      tor_control_port=19051, tor_control_password=os.environ["BSX_ACTIVE_TOR_PASSWORD"])
    elif PREFERENCE.exists():
        config.update(use_tor=False)
        config.pop("tor_control_password", None)


def monero_rpc(host, port, body):
    conn = http.client.HTTPSConnection("127.0.0.1", 19080, timeout=30)
    conn.set_tunnel(urlsplit(host).hostname, port)
    try:
        conn.request("POST", "/json_rpc", body=body, headers={"Content-Type": "application/json"})
        response = conn.getresponse()
        if response.status != 200:
            raise OSError("Monero HTTPS RPC unavailable through Tor")
        return json.load(response)["result"]
    finally:
        conn.close()


def check_electrum_hosts(entries):
    from basicswap.interface.electrumx import _parse_server_string
    for entry in entries.splitlines():
        if not entry.strip():
            continue
        name = _parse_server_string(entry)["host"].lower().rstrip(".")
        try:
            loopback = ipaddress.ip_address(name).is_loopback
        except ValueError:
            loopback = name == "localhost" or name.endswith(".localhost")
        if loopback:
            raise ValueError("This address points back to BasicSwap. Select the installed indexer in Wallet connections or enter the Electrum server's reachable LAN address and port.")
