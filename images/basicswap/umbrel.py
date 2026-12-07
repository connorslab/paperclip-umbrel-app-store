"""Browser addresses and first-install credentials supplied by umbrelOS."""

import ipaddress
import os
import re
from pathlib import Path
from urllib.parse import urlsplit

from aiohttp import web


DNS_LABEL = re.compile(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?")
DNS_ALIASES = Path("/data/basicswap-dns-aliases")


def valid_dns_name(name):
    return len(name) <= 253 and all(DNS_LABEL.fullmatch(label) for label in name.split("."))


def initial_web_password():
    password = os.environ.get("APP_PASSWORD", "")
    if len(password) < 12 or any(character.isspace() for character in password):
        raise RuntimeError("Umbrel did not supply a valid generated app password.")
    return password


def configured_origins():
    domain = os.environ.get("DEVICE_DOMAIN_NAME", "").lower().removesuffix(".")
    port = int(os.environ["APP_PUBLIC_PORT"])
    if not valid_dns_name(domain) or not 1 <= port <= 65535:
        raise ValueError("Invalid Umbrel app address")

    names = {domain}
    # Umbrel derives DEVICE_DOMAIN_NAME by appending .local to the system hostname.
    if domain.endswith(".local"):
        hostname = domain.removesuffix(".local")
        short = hostname.split(".")[0]
        names.update((hostname, short, short + ".local"))
    advertised = os.environ.get("DEVICE_MDNS_NAME", "").lower().removesuffix(".")
    if advertised.endswith(".local") and valid_dns_name(advertised):
        names.add(advertised)
    try:
        aliases = DNS_ALIASES.read_text(encoding="utf-8").splitlines()
    except FileNotFoundError:
        aliases = []
    for alias in aliases:
        name = alias.strip().lower().removesuffix(".")
        if name and valid_dns_name(name):
            names.add(name)
    origins = {(scheme, host, port) for scheme in ("http", "https")
               for name in names for host in (name, name + ".")}
    address = os.environ.get("DEVICE_IP", "")
    if address:
        ip = str(ipaddress.ip_address(address))
        origins.update((scheme, ip, port) for scheme in ("http", "https"))
    onion = os.environ.get("APP_HIDDEN_SERVICE", "").lower()
    if re.fullmatch(r"[a-z2-7]{56}\.onion", onion):
        # Umbrel exposes each app at its own Tor onion's default HTTP port.
        origins.add(("http", onion, 80))
    return origins


def origin_tuple(value, *, referrer=False):
    if not value or any(character.isspace() or character == "\\" for character in value):
        raise ValueError("Invalid origin")
    parsed = urlsplit(value)
    if (parsed.scheme not in ("http", "https") or not parsed.hostname
            or parsed.username is not None or parsed.password is not None
            or (not referrer and (parsed.path or parsed.query or parsed.fragment))):
        raise ValueError("Invalid origin")
    return parsed.scheme, parsed.hostname, parsed.port if parsed.port is not None else (443 if parsed.scheme == "https" else 80)


def browser_protocol(request):
    # Umbrel preserves the browser's Host. Never authorize a host solely through
    # a caller-supplied X-Forwarded-Host or through membership in the LAN.
    try:
        origins = configured_origins()
    except (ValueError, KeyError):
        raise web.HTTPServiceUnavailable(text="Waiting for the Umbrel app address.") from None
    try:
        host = request.headers["Host"]
        browser_origins = [
            origin_tuple(request.headers[name], referrer=(name == "Referer"))
            for name in ("Origin", "Referer") if name in request.headers
        ]
        scheme = request.headers.get("X-Forwarded-Proto")
        if scheme is None:
            # Older app proxies omit forwarded headers during WebSocket upgrades.
            scheme = browser_origins[0][0] if browser_origins else "http"
        actual = origin_tuple(f"{scheme}://{host}")
        if actual not in origins:
            raise ValueError("Unexpected browser origin")
        for origin in browser_origins:
            if origin == actual:
                continue
            # A dashboard link may send its own Referer on the initial app GET.
            dashboard_launch = (
                request.method == "GET" and request.path_qs == "/"
                and "Origin" not in request.headers
                and origin == (actual[0], actual[1], 443 if actual[0] == "https" else 80)
            )
            if not dashboard_launch:
                raise ValueError("Unexpected browser origin")
    except (ValueError, KeyError):
        raise web.HTTPForbidden(text="Unknown service address or cross-origin request.") from None
    return actual[0]


def electrum_selection():
    return {"btc": "public", "xbt": "public"}
