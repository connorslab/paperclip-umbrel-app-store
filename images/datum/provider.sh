# Umbrel supplies the selected provider's exports. Generic APP_BITCOIN_*
# values also exist on ordinary BTC nodes and must never be used for XBT.
settings="$APP_DATA_DIR/settings.yml"
provider=""
if [[ -f "$settings" ]]; then
  provider="$(yq e '.dependencies.bitcoin // ""' "$settings")"
fi
case "$provider" in
  paulscode-knots-blake2b) prefix=APP_KNOTS_BLAKE2B ;;
  btc-bitcoinknots) prefix=APP_BITCOIN_KNOTS ;;
  kilombino-bitcoin-knots) prefix=APP_KILOMBINO_KNOTS ;;
  "") # Older Umbrel releases directly supplied the Companion exports.
    prefix=APP_KNOTS_BLAKE2B ;;
  *) echo "Select an XBT Knots provider (PaulsCode, Horizon or Kilombino) in DATUM dependencies." >&2; exit 1 ;;
esac

for field in NODE_IP RPC_PORT RPC_USER RPC_PASS; do
  var="${prefix}_${field}"
  if [[ -z "${!var:-}" ]]; then
    echo "Missing $var. Select a running XBT Knots node in DATUM dependencies." >&2
    exit 1
  fi
  export "APP_KNOTS_BLAKE2B_${field}=${!var}"
done

echo "Pointing DATUM at the selected BLAKE2b node."
jq '.bitcoind.rpcuser = env.APP_KNOTS_BLAKE2B_RPC_USER |
    .bitcoind.rpcpassword = env.APP_KNOTS_BLAKE2B_RPC_PASS |
    .bitcoind.rpcurl = (env.APP_KNOTS_BLAKE2B_NODE_IP + ":" + env.APP_KNOTS_BLAKE2B_RPC_PORT)' \
    "$DATUM_CONFIG_FILE" > "$DATUM_CONFIG_FILE.tmp"
mv "$DATUM_CONFIG_FILE.tmp" "$DATUM_CONFIG_FILE"
