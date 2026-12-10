"""Run inside the candidate image with PYTHONPATH=/opt/runtime:/opt/basicswap."""
import base64
import json
import os
import tempfile
import threading
import unittest
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from socketserver import StreamRequestHandler, TCPServer
from unittest.mock import patch

import connections
from electrum_settings import configure_servers
from node_rpc import NODES, apply_node
from setup_wallets import atomic_file

# Mainnet headers at the first height where the two networks differ.
HEADERS = {
    "btc": "00c0cd2f5020e5d6a59cf5acc8ab25e86ded4c3528c5216205ca01000000000000000000317c696ea6df187e55b05be2146a5afffa3d3f7d9c23c8cec147d52d9f8b3e0ea6a6776a3d35021742202ecb",
    "xbt": "000000a0657e02138733654183a2c7320d85ca9d743fe139c4bb010000000000"
           "00000000c137a8515a0f6b3aaf6049cc7611787c022ad523d51094be0a0363d0"
           "dc0bc7684dca936a4f8d001a5671798c84daeb494dca936a00000000b1ccf00d"
           "0300000000000000000000001e03000000000000000000000000000000000000"
           "68ac0e0000000000000000000000000000000000000000000000000000000000"
           "00000000",
}


class Electrum(StreamRequestHandler):
    def handle(self):
        for raw in self.rfile:
            cmd = json.loads(raw)
            value = HEADERS[self.server.coin] if cmd["method"] == "blockchain.block.header" else ["Fulcrum", "1.4"]
            self.wfile.write(json.dumps({"id": cmd["id"], "result": value}).encode() + b"\n")


class RPC(BaseHTTPRequestHandler):
    def log_message(self, *_):
        pass

    def do_POST(self):
        if self.headers.get("Authorization") != "Basic " + base64.b64encode(b"operator:test").decode():
            self.send_error(401)
            return
        method = json.loads(self.rfile.read(int(self.headers["Content-Length"])))["method"]
        value = {"getblockhash": NODES[self.server.coin][2], "listwalletdir": {"wallets": []}}[method]
        self.send_response(200)
        self.end_headers()
        self.wfile.write(json.dumps({"result": value}).encode())


@contextmanager
def endpoint(server_type, handler, name, coin):
    with server_type(("127.0.0.1", 0), handler) as server:
        server.coin = coin
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            with patch.dict(os.environ, {"BSX_" + name + "_HOST": "127.0.0.1",
                                         "BSX_" + name + "_PORT": str(server.server_port if server_type is HTTPServer else server.server_address[1])}):
                yield server
        finally:
            server.shutdown()
            thread.join()


class ConnectionsTest(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.settings = self.root / "wallet-servers.json"
        self.enterContext(patch.object(connections, "SETTINGS", self.settings))
        self.cfgfile = self.root / "basicswap.json"
        self.enterContext(patch("setup_wallets.CONFIG", self.cfgfile))
        self.config = {"chainclients": {name: {"connection_type": "electrum",
                        "electrum_clearnet_servers": ["original:50002:s"]} for name in connections.COINS.values()}}
        atomic_file(self.cfgfile, json.dumps(self.config))
        (self.root / "recovery-phrase").write_text("disposable fixture")

    def test_index_verification_and_public_restore(self):
        for coin, name in connections.COINS.items():
            with self.subTest(coin=coin), endpoint(TCPServer, Electrum, "FULCRUM", coin) as server:
                connections.save(coin, "fulcrum")
                configure_servers(self.config, connections.selection())
                self.assertEqual(self.config["chainclients"][name]["electrum_clearnet_servers"],
                                 [f"127.0.0.1:{server.server_address[1]}:t"])
                previous = self.settings.read_bytes()
                server.coin = "xbt" if coin == "btc" else "btc"
                with self.assertRaises(Exception):
                    connections.save(coin, "fulcrum")
                self.assertEqual(self.settings.read_bytes(), previous)
                connections.save(coin, "public")
                configure_servers(self.config, connections.selection())
                self.assertEqual(self.config["chainclients"][name]["electrum_clearnet_servers"], ["original:50002:s"])

    def test_rpc_requires_right_chain_login_and_native_mode_switch(self):
        for coin, name in connections.COINS.items():
            other = "xbt" if coin == "btc" else "btc"
            with self.subTest(coin=coin), endpoint(HTTPServer, RPC, coin.upper() + "_RPC", other) as server:
                with self.assertRaisesRegex(RuntimeError, "wrong chain"):
                    connections.save(coin, "rpc", "operator", "test")
                server.coin = coin
                with self.assertRaisesRegex(RuntimeError, "401"):
                    connections.save(coin, "rpc", "operator", "wrong")
                connections.save(coin, "rpc", "operator", "test")
                connections.save(coin, "rpc")
                self.assertEqual(self.settings.stat().st_mode & 0o777, 0o600)
                wallet = self.config["chainclients"][name]
                apply_node(coin, wallet, "rpc", self.root)
                self.assertTrue(wallet["startos_rpc_ready"])
                self.assertEqual((wallet["rpchost"], wallet["rpcport"]), server.server_address)
                self.assertEqual(wallet["connection_type"], "electrum")
                wallet["connection_type"] = "rpc"
                atomic_file(self.cfgfile, json.dumps(self.config))
                with self.assertRaisesRegex(ValueError, "Light Wallet"):
                    connections.save(coin, "public")
                wallet["connection_type"] = "electrum"
                atomic_file(self.cfgfile, json.dumps(self.config))
                connections.save(coin, "public")
                apply_node(coin, wallet, "public", self.root)
                self.assertNotIn("rpcpassword", wallet)

class ElectrumEditorTest(unittest.TestCase):
    def test_custom_lan_endpoint_and_loopback(self):
        from basicswap.ui.managed_tor import check_electrum_hosts

        check_electrum_hosts("umbrel.lan:50004:t")
        for host in ("localhost", "127.0.0.1", "[::1]"):
            with self.subTest(host=host), self.assertRaisesRegex(ValueError, "points back"):
                check_electrum_hosts(f"{host}:50004:t")
