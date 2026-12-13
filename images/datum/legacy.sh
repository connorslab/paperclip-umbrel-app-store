# Paperclip 0.2.0 used the parent directory. Copy once and retain the original for recovery.
umask 077
legacy="${APP_DATA_DIR}/data/datum_gateway_config.json"
if [[ ! -e "$DATUM_CONFIG_FILE" && -f "$legacy" ]]; then
  jq -e 'type=="object" and (.mining|type=="object") and (.api|type=="object")' "$legacy" >/dev/null
  mkdir -p "$(dirname "$DATUM_CONFIG_FILE")"
  cp "$legacy" "$DATUM_CONFIG_FILE.tmp"
  chmod 600 "$DATUM_CONFIG_FILE.tmp"
  mv "$DATUM_CONFIG_FILE.tmp" "$DATUM_CONFIG_FILE"
fi
# The hook is the sole source of defaults on fresh installs.
