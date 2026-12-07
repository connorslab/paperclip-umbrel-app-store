import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from aiohttp import web
from aiohttp.test_utils import make_mocked_request

import umbrel


class BrowserOriginTest(unittest.TestCase):
    def setUp(self):
        self.enterContext(patch.dict(os.environ, {
            "DEVICE_DOMAIN_NAME": "miner.local", "APP_PUBLIC_PORT": "38182",
            "DEVICE_IP": "192.168.1.15", "DEVICE_MDNS_NAME": "miner-2.local",
            "APP_HIDDEN_SERVICE": "a" * 56 + ".onion",
        }, clear=True))
        directory = self.enterContext(tempfile.TemporaryDirectory())
        self.aliases = Path(directory) / "aliases"
        self.enterContext(patch.object(umbrel, "DNS_ALIASES", self.aliases))

    def request(self, host, method="GET", path="/", **headers):
        return umbrel.browser_protocol(make_mocked_request(method, path, headers={"Host": host, **headers}))

    def test_device_names(self):
        for host in ("miner", "miner.local", "miner-2.local", "192.168.1.15", "MINER.LOCAL."):
            with self.subTest(host=host):
                authority = host + ":38182"
                self.assertEqual(self.request(authority, "POST", "/umbrel/wallets",
                                              Origin="https://" + authority), "https")
        self.assertEqual(self.request("a" * 56 + ".onion"), "http")

    def test_explicit_dns_aliases(self):
        host = "miner.home.arpa:38182"
        with self.assertRaises(web.HTTPForbidden):
            self.request(host)
        self.aliases.write_text("miner.home.arpa\n*.lan\n")
        self.assertEqual(self.request(host, path="/ws", Origin="http://" + host), "http")
        for unknown in ("other.home.arpa:38182", "other.lan:38182", "miner.home.arpa:80"):
            with self.subTest(unknown=unknown), self.assertRaises(web.HTTPForbidden):
                self.request(unknown)

    def test_dashboard_navigation(self):
        host = "miner.local:38182"
        referrer = "http://miner.local/"
        self.assertEqual(self.request(host, Referer=referrer), "http")
        for method, path in (("POST", "/"), ("GET", "/?action=1"), ("GET", "/umbrel/wallets"),
                             ("GET", "/wallets/recovery-backup"), ("GET", "/ws")):
            with self.subTest(path=path), self.assertRaises(web.HTTPForbidden):
                self.request(host, method, path, Referer=referrer)
        for headers in ({"Referer": "http://other.local/"}, {"Origin": "http://miner.local"},
                        {"Referer": "http://miner.local:8888/"},
                        {"Origin": "http://miner.local:38182", "Referer": referrer}):
            with self.subTest(headers=headers), self.assertRaises(web.HTTPForbidden):
                self.request(host, **headers)
