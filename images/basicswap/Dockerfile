FROM ghcr.io/connorslab/paperclip-basicswap-umbrel:0.1.0-beta.13@sha256:654cf648626fbdaeaaf75c4bcd4803a4527f005a223c4545b0f21cb21c200ddf AS beta13

FROM beta13 AS patched
USER root
RUN apt-get update && apt-get install -y --no-install-recommends patch
COPY electrum-spendable.patch /tmp/electrum-spendable.patch
WORKDIR /opt/basicswap
RUN patch --batch --forward --fuzz=0 -p1 < /tmp/electrum-spendable.patch

FROM beta13
COPY --from=patched /opt/basicswap/basicswap/interface/xbt/xbt.py /opt/basicswap/basicswap/interface/xbt/xbt.py