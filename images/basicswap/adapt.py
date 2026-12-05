"""Apply the Umbrel-only changes to the pinned beta.7 image during build."""
from pathlib import Path

runtime = Path("/opt/runtime")
engine = Path("/opt/basicswap/basicswap")


def replace(path, old, new):
    text = path.read_text()
    if text.count(old) != 1:
        raise ValueError(f"Unexpected beta.7 source in {path}: {old[:60]}")
    path.write_text(text.replace(old, new))


replace(engine / "ui/page_encryption.py", "            swap_client.unlockWallets(password)",
        "            from .umbrel_auth import unlock_password\n"
        "            swap_client.unlockWallets(unlock_password(password))")
link = '<a class="text-blue-600 dark:text-blue-400 underline" href="/umbrel/wallets">Wallet connections and backup password</a>'
replace(engine / "templates/unlock.html", "Enter your password to access your wallets",
        "Enter the app password from Umbrel’s Show default credentials, or your wallet encryption password.")
replace(engine / "templates/unlock.html", "{% block footer %}", "{% block footer %}\n" + link)
replace(engine / "templates/settings.html", "Manage your BasicSwap client and coins settings.</p>",
        "Manage your BasicSwap client and coins settings.</p>\n      " + link)
replace(engine / "basicswap.py", "Select Local node (RPC) in StartOS",
        "Select Local node (RPC) under Settings → Wallet connections")
replace(runtime / "gateway.py", "import asyncio", "import asyncio\nimport operator_web")
replace(runtime / "gateway.py", '        if request.path == "/wallets/recovery-backup":',
        '        if request.path == "/umbrel/wallets":\n'
        '            return await operator_web.controls(request, client, HTTP)\n'
        '        if request.path == "/wallets/recovery-backup":')
replace(runtime / "gateway.py", "    app.cleanup_ctx.append(lifespan)",
        "    app[operator_web.LOCK] = asyncio.Lock()\n    app.cleanup_ctx.append(lifespan)")
replace(runtime / "setup_wallets.py", "from umbrel import electrum_selection as selection",
        "from connections import selection")
replace(runtime / "electrum_settings.py", '    return f"{package}.startos:50001:t"',
        "    from connections import local_server as server\n    return server(package)")
replace(runtime / "electrum_settings.py", 'with socket.create_connection((package + ".startos", 50001), timeout=5)',
        'from connections import INDEXES, endpoint\n    with socket.create_connection(endpoint(INDEXES[package]), timeout=5)')
replace(runtime / "node_rpc.py", "        self.host, self.port, self.checkpoint = NODES[coin]",
        "        from connections import NODES as presets, endpoint\n"
        "        self.host, self.port = endpoint(presets[coin])\n        self.checkpoint = NODES[coin][2]")
replace(runtime / "node_rpc.py", '    login = json.loads((root / f"{coin}-node-login").read_text())',
        "    from connections import rpc_login\n    login = rpc_login(coin)")
