"""Signed-in operator controls for the Umbrel package."""
import asyncio
from pathlib import Path

from aiohttp import web
from jinja2 import Environment, FileSystemLoader, select_autoescape

import connections
from basicswap.ui.umbrel_auth import owner_password

LOCK = web.AppKey("wallet_settings_lock", asyncio.Lock)
TEMPLATE = Environment(loader=FileSystemLoader(Path(__file__).parent),
                       autoescape=select_autoescape()).get_template("operator.html")
# Browser form POSTs need their origin for the gateway's same-origin check.
HEADERS = {"Cache-Control": "private, no-store", "Referrer-Policy": "same-origin",
           "Content-Security-Policy": "default-src 'none'; style-src 'unsafe-inline'; form-action 'self'; frame-ancestors 'self'",
           "X-Content-Type-Options": "nosniff"}


async def controls(request, client, upstream):
    if request.method not in ("GET", "POST"):
        raise web.HTTPMethodNotAllowed(request.method, ["GET", "POST"])
    if request.method == "POST" and (not request.headers.get("Origin") or
            request.headers.get("Sec-Fetch-Site", "same-origin") != "same-origin"):
        raise web.HTTPForbidden(text="Open this form in BasicSwap.")
    if request.query_string or not request.cookies.get("basicswap_session_id"):
        raise web.HTTPUnauthorized(text="Sign in to BasicSwap and reopen wallet connections.")
    async with client.post(upstream + "/json/heartbeat", headers={
            "Origin": upstream, "Cookie": request.headers["Cookie"]}, allow_redirects=False) as auth:
        if auth.status != 200 or (await auth.json()).get("success") is not True:
            raise web.HTTPUnauthorized(text="Sign in to BasicSwap and reopen wallet connections.")

    status, message, wallet_password = 200, "", None
    if request.method == "POST":
        if request.content_type != "application/x-www-form-urlencoded":
            raise web.HTTPUnsupportedMediaType()
        form = await request.post()
        if not owner_password(form.get("owner", "")):
            status, message = 403, "Enter the default app password from the BasicSwap app menu in Umbrel."
        elif form.get("action") == "show":
            from setup_wallets import WALLET_PASS, read_password
            wallet_password = read_password(WALLET_PASS)
        elif form.get("action") == "save":
            async with request.app[LOCK]:
                try:
                    await asyncio.to_thread(connections.save, form.get("coin"), form.get("mode"),
                                            form.get("user", ""), form.get("password", ""))
                except ValueError:
                    # RPC and Electrum responses can include untrusted data.
                    status, message = 400, "Check the connection, chain and login. Before leaving RPC, switch the coin to Light Wallet in BasicSwap."
                except Exception:
                    status, message = 400, "Verification failed. Check that the service is running and synced to the correct chain. For RPC, check the node login and wallet support."
                else:
                    message = "Connection saved. When your swaps finish, restart BasicSwap from Umbrel."
                    if form["mode"] == "rpc":
                        message += " Then select Full Node (RPC) in BasicSwap’s coin settings and follow the wallet migration prompts."
        else:
            raise web.HTTPBadRequest(text="Unknown action.")
    return web.Response(content_type="text/html", status=status, headers=HEADERS, text=TEMPLATE.render(
        modes=connections.selection(), choices=connections.LABELS, message=message, wallet_password=wallet_password))
