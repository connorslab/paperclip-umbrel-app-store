# Paperclip App Store

Add `https://github.com/connorslab/paperclip-umbrel-app-store` in Umbrel’s **Community App Stores**, then open **Paperclip App Store**.

## Available apps

GitHub marks one release as Latest for the whole repository. Each app has its own version in the linked Umbrel manifest.

| App and setup guide | What it does | Store listing |
| --- | --- | --- |
| [Paperclip DATUM](images/datum/README.md) | Mine XBT using the PaulsCode Knots Companion. Track hashrate, check active Paperclip payouts and fall back to solo mining. | [DATUM manifest](paperclip-datum/umbrel-app.yml) |
| [BasicSwap](paperclip-basicswap/INSTRUCTIONS.md) | Swap XBT for BTC, XMR, LTC, ETH or USDC on Arc. The x86-64 beta uses Nostr for the order book and keeps encrypted wallets on your Umbrel. | [BasicSwap manifest](paperclip-basicswap/umbrel-app.yml) |
| [Paperclip Wallet Beta](paperclip-wallet/INSTRUCTIONS.md) | Use on-chain, Ark and Lightning payments with automatic VTXO maintenance and an optional pruned node. Check service status before funding the beta. | [Wallet manifest](paperclip-wallet/umbrel-app.yml) |

All apps appear under Bitcoin. Mining images passed amd64 and arm64 builds, upstream tests, and startup/API checks. Wallet images passed startup checks on both architectures. App and image versions are pinned in each Compose file.

## Paperclip DATUM

Install a supported XBT node first. In DATUM’s **Bitcoin** dependency picker, choose the node from the matching community store. Use [PaulsCode](https://github.com/paulscode/umbrel-store) Knots (BLAKE2b) Companion, [Horizon / Retropex](https://github.com/Horizon-btc/Bitcoin-store) Bitcoin Knots or [Kilombino](https://github.com/Kilombino/umbrel-store) Bitcoin Knots. Existing Companion installations keep their selection on upgrade. The standard Bitcoin Core and SHA256 Knots packages cannot supply XBT work.

Open **Status** to see live hashrate. **View Paperclip payouts** appears while connected to Paperclip Pool with a valid payout address and a connected miner that submitted an accepted share within the last three minutes. Sign in using your DATUM credentials and choose an address to view its history.

The former `paperclip-bitcoin-knots` app is no longer offered in this catalog. This does not uninstall an existing node or move its data. Back up and explicitly migrate an existing installation before selecting its replacement. Do not run duplicate gateways on port 23334. Existing wallet connections remain saved separately; never uninstall a node that still serves a wallet.

On a fresh install, set your own payout address in Config. Reward sharing defaults to **prefer** at `pool.paperclip-xbt.xyz:28915`, with automatic solo fallback. Existing installations retain their saved pool, mode, password and payout address. To opt in after an upgrade, select **prefer**. The Stratum port remains 23334.

See each app’s instructions and `upstream.json` for provenance. Mining source/build wrappers are included under `images/`; upstream consensus and mining protocol code remain intact, with Paperclip presentation changes applied before gateway compilation. MIT attribution is preserved in `LICENSE` and `NOTICE.md`.


The [BasicSwap packaging notes](images/basicswap/README.md) describe the shared runtime, the Umbrel adapter and its isolated build checks.

## Wallet 0.10.6

Choose **Send → Choose coins** to spend specific confirmed outputs. Leave the selection on **Automatic** to let the wallet choose. Review the amount, fee and change before confirming. With selected coins, **Send Max** spends only that selection after fees.

Press Enter after typing your Jars password to unlock. Maker setup now shows the next step and compares fees with the order book. Lightning setup separates node details from credentials and certificate settings.

The on-chain card opens on native SegWit. Select **Taproot** on the card to see your existing Taproot addresses and balance. Each account has its own coins and history. Switching never moves funds. Immature mining rewards show the remaining block wait and flag extended coinbase maturity (CBM).

If setup stopped with `Datadir has unexpected contents: /data/wallet/tor`, update in place. The app moves Tor state to `/data/wallet-tor` on the same volume. If setup is still pending, retry creation or restore. Leave existing files intact.

The dashboard puts on-chain XBT first. Review payments with cached USD estimates, scan QR codes on mobile browsers, and open submitted transactions in mempool.guide. Paperclip detects installed PaulsCode Fulcrum Pruned, PaulsCode Electrs Pruned and Kilombino Electrs Pruned during wallet setup. See the [wallet guide](paperclip-wallet/INSTRUCTIONS.md) for node selection and recovery.

Install **Paperclip Wallet Beta** from this store, or use **App Store → Updates** for an existing installation. Choose the PaulsCode Knots (BLAKE2b) Companion or Kilombino Bitcoin Knots as Paperclip Wallet’s Bitcoin provider. Both support XBT and descriptor wallet RPC for Jars. Before an upgrade, stop the wallet and complete an Umbrel backup.

Open **Jars → Pair a phone** to connect the mobile wallet. The host verifies its HTTPS certificate for the QR code, and also supports Tor pairing when an onion address is available.

## Wallet 0.9.0

Ordinary single-input Ark sends allocate 1,056 sats without change or 1,584 sats
with change for recovery on compatible servers, about 60% less than 0.8.3.
Lightning and tree recovery budgets are unchanged. The browser adds payment
review, clearer status and connection settings, and smoother navigation.

The wallet accepts the selected node's standard RPC exports when Umbrel supplies
them. If no installed node connection appears during setup, enter the RPC details
from your Retropex or PaulsCode Blake2b node. Manual and remote-node connections
remain supported. Installing a local node is not required to update an existing
wallet. Saved wallet connections are never silently replaced.

Back up the complete wallet before updating. The image is pinned by digest.
Removing the old Knots catalog entry does not uninstall a node or remove its data.

## 0.9.1 setup hotfix

Fixes new-wallet ASP defaults and setup layout. Paperclip is prefilled, configured custom servers are respected, and switching node modes preserves edits. Checkboxes and action buttons now have separate layouts. Existing wallet data, recovery formats, and fees are unchanged. Update in place after backing up the complete wallet.

## Wallet 0.9.2

Sign-in stays responsive while the node is syncing or unavailable. Use the app
password shown by Umbrel. Balances and activity can load independently, with
clear messages when data is unavailable. Dedicated transaction result screens
distinguish completion, failure, pending confirmation, and unknown outcomes.
Interrupted payments are never automatically resent. Existing wallet data,
authentication, connection settings, fees, and recovery formats are preserved.

## Wallet 0.9.3

Fixes blockchain RPC connections that could remain stuck after a canceled request or a closed server connection, leaving Ark balances unavailable. Connections can recover without restarting the wallet. Existing keys, authentication, settings, fees, recovery data, and older-client compatibility are unchanged. Interrupted payments are not automatically retried. Back up the complete wallet before updating.
