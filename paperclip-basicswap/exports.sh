#!/usr/bin/env bash

# Pick the source IPv4 address on the host's outbound interface. This kernel
# routing-table lookup sends no packets and avoids selecting a Docker bridge.
APP_PAPERCLIP_BASICSWAP_DEVICE_IP="$(
    ip -4 route get 1.1.1.1 2>/dev/null |
        awk '{ for (i = 1; i < NF; i++) if ($i == "src") { print $(i + 1); exit } }'
)" || APP_PAPERCLIP_BASICSWAP_DEVICE_IP=''
export APP_PAPERCLIP_BASICSWAP_DEVICE_IP
