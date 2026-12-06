# BasicSwap on Umbrel

The Dockerfile builds the linux/amd64 adapter from the [shared BasicSwap runtime](https://github.com/connorslab/basicswap-docker). The default base is pinned by registry digest. The Compose file and `images.lock` identify the released Umbrel image. A catalog update needs the digest of the tested **derived** image.

## Platform files

The reference for this adapter is the shipped beta14 image at `sha256:7ffc74c33a23f878a823d356d46b4ab0af44d2ab0bf571e3e014418c10196d81`. The common engine is `403272b1f952dd6d12ce19750d16c2e78b31ed8f`. The unified diff contains only changes to files that exist in both trees.

| Area | Shipped Umbrel behavior |
| --- | --- |
| Wallet setup and access | `setup_wallets.py` uses the generated app password on first install, supports the HTTP app proxy, and reads per-coin connection settings. `umbrel_auth.py` and `ui/page_encryption.py` support unlock with the wallet password or the Umbrel owner credential. |
| HTTP and WebSocket gateway | `umbrel.py` validates the device hostname, optional IP and onion address. `gateway.py` preserves the browser protocol, checks the signed-in session and serves the operator page. The summary and WebSocket managers use the relative `/ws` endpoint. |
| Wallet connections and backups | `connections.py`, `electrum_settings.py` and `node_rpc.py` use Umbrel exports for full and pruned Electrum indexes and BTC/XBT RPC. `operator_web.py` and `operator.html` provide the authenticated forms and same-origin POST handling. The settings and unlock templates link to them. The engine RPC prompt points to Wallet connections. |

The inherited runtime supplies the XBT coin-ID migration, BTC offer minimum, Nostr revocation handling, order-book controls, per-selling-coin AMM minimum and beta14 Electrum spendable-output fix. The wrapper uses UID/GID 1000, port 12701 and the existing `${APP_DATA_DIR}/data:/data` mount. Wallet state lives under `/data/orderbook`.

## Isolated build checks

Run from the store root on linux/amd64. To exercise a locally loaded common image, add `--build-arg RUNTIME_IMAGE=<local-reference>` to the build.

```sh
docker build --platform linux/amd64 -t localhost/basicswap-umbrel:qa images/basicswap
docker run --rm --network none -e PYTHONPATH=/opt/runtime:/opt/basicswap \
  -v "$PWD/images/basicswap/tests:/qa:ro" --entrypoint python localhost/basicswap-umbrel:qa \
  -m unittest discover -s /qa
docker run --rm --network none --entrypoint python localhost/basicswap-umbrel:qa \
  -m unittest tests.basicswap.test_xbt_electrum_balance tests.basicswap.test_amm_config_api
python3 tests/validate.py
```
