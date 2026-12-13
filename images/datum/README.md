# Paperclip DATUM

Both packages use the same gateway and bundled web assets. The upstream sources are [PaulsCode StartOS](https://github.com/paulscode/datum-blake2b-startos), [PaulsCode Umbrel](https://github.com/paulscode/umbrel-store/tree/master/paulscode-datum-blake2b) and [the gateway](https://github.com/paulscode/datum_gateway). Exact revisions and the pool key are in [pins.json](pins.json). The build adds the theme and a read-only status and payout lookup in `datum_api.c`. Mining and share handling are unchanged.

Both packages use the ID `paperclip-datum`. Fresh installs prefer `pool.paperclip-xbt.xyz:28915` with solo fallback. Verify the pool key against `pool.pubkey` from [Paperclip status](https://pool.paperclip-xbt.xyz/api/status). Supply your own payout address before mining.

- StartOS prefers the installed PaulsCode `knots-blake2b` Companion. Without it, the gateway recognizes [Horizon Knots](https://github.com/Horizon-btc/knots-startos) and [Kilombino](https://github.com/Kilombino/bitcoin-knots-startos) `bitcoind` builds in the `#knots:29.5.1` series from revision 4. It checks the package repository and volume before mounting the RPC cookie. The dashboard’s Config page is read-only. See [StartOS instructions](startos.md).
- Umbrel uses the built-in Bitcoin dependency picker so the listing also opens without a particular community store. Choose a running XBT node from PaulsCode (`paulscode-knots-blake2b`), Horizon / Retropex (`btc-bitcoinknots`) or Kilombino (`kilombino-bitcoin-knots`). Select the provider under DATUM’s app settings if the wrong one was selected during install. Only the selected node’s specific RPC exports are accepted. The gateway checks the BLAKE2b rule on every block template. It keeps ports 21002 and 23334 and the Config page. Upgrades migrate the former fixed Companion selection and retain your mining settings.
- Status shows DATUM’s total estimate in TH/s. Each visible refresh adds a sample. Up to 24 hours are stored locally by browser and origin. Dashed segments connect observations across missing readings. Red marks identify recorded zeroes. The Clients, Threads and Coinbaser pages also refresh every 15 seconds. Pause refreshing for inspection.
- When the active pool key matches Paperclip and a connected miner has an accepted share in the last three minutes, choose **View Paperclip payouts** and sign in with the DATUM dashboard credentials. Choose an address to open the pool website. Only that action sends an address to the pool site. With address overrides enabled, the list uses active miners’ login addresses without worker suffixes. Otherwise it uses the configured payout address.

## Upstream updates

Run from the store root on Linux with Git, Python 3, PyYAML, jq, Mike Farah yq v4 and Docker. Work on a branch. The helper uses the gateway revision pinned by the StartOS wrapper, never the moving gateway branch.

```sh
python3 images/datum/update.py
# Review both revisions, the node exports, gateway version and package revisions.
python3 images/datum/update.py --write --release 1.1.3:8
work=$(mktemp -d)
python3 images/datum/prepare.py startos "$work/package"
docker build -t datum:test "$work/package"
```

Use the appropriate next revision in place of the example. The output directory contains the upstream Makefile, SDK lock, dependency and actions. Build both signed architectures with the StartOS SDK. Keep the signing identity stable. Sideload the exact x86-64 archive on a test StartOS host and verify Knots RPC, pool authentication, fallback, web controls and the unchanged payout address before indexing.

Build the same Dockerfile on amd64 and arm64. Run the gateway tests and widget checks before publishing the multi-architecture index. Supply its verified digest to regenerate the Umbrel listing and image lock.

```sh
python3 images/datum/prepare.py umbrel "$work/umbrel" "$DIGEST"
python3 tests/validate.py
python3 -m unittest discover -s tests
git diff -- paperclip-datum images.lock images/datum/pins.json
```

Keep the generated executable hook in Git. An upstream change to the expected package, image, web templates or companion wiring should be reviewed before adapting the overlay. Never change the defaults in a saved operator configuration during an update.
