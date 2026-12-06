FROM ghcr.io/connorslab/paperclip-basicswap-umbrel:0.1.0-beta.11@sha256:b166c69476f07021bd0e0eb5f149acc1d67a420a31e3a75462d365fec375b983 AS previous
FROM previous AS source
USER root
WORKDIR /tmp/upgrade
ADD https://codeload.github.com/connorslab/basicswap/tar.gz/a70605ff2a70f66068ec2423d7f0cb98fcc5c7a8 engine.tar.gz
RUN echo '396902638a3425d5f97253bbf963cd971f8aac48d88ff77dced76ea52b926f4e  engine.tar.gz' | sha256sum -c - && tar xf engine.tar.gz --strip-components=1

ADD https://codeload.github.com/connorslab/basicswap-startos/tar.gz/ece71ee5bf2ee2d517942dd0d358c35e7966ddba startos.tar.gz
RUN echo 'ed51c111e44d234939ea56b2c20b92f4a3dd3f629d7bc55c7e1d0708c194fd4d  startos.tar.gz' | sha256sum -c - && \
    mkdir startos && tar -xf startos.tar.gz --strip-components=1 -C startos && \
    apt-get update -qq && apt-get install -y --no-install-recommends git && \
    git apply --include=basicswap/ui/page_offers.py startos/patches/nostr-local-sender.patch && \
    git apply --include=basicswap/ui/page_offers.py --include=basicswap/templates/offers.html startos/patches/startos-xbt-price-chart.patch

COPY amm-selling-coin-minimum.patch /tmp/upgrade/
RUN cd /opt/basicswap && git apply /tmp/upgrade/amm-selling-coin-minimum.patch

FROM previous
COPY --from=source /tmp/upgrade/basicswap/templates/offers.html /opt/basicswap/basicswap/templates/
COPY --from=source /tmp/upgrade/basicswap/ui/page_offers.py /opt/basicswap/basicswap/ui/
COPY --from=source /tmp/upgrade/basicswap/templates/offer_new_1.html /opt/basicswap/basicswap/templates/
COPY --from=source /tmp/upgrade/basicswap/interface/btc/chainparams.py /opt/basicswap/basicswap/interface/btc/chainparams.py
COPY --from=source /tmp/upgrade/basicswap/network/bsx_network.py /opt/basicswap/basicswap/network/bsx_network.py
COPY --from=source /tmp/upgrade/basicswap/network/nostr/client.py /opt/basicswap/basicswap/network/nostr/client.py
COPY --from=source /tmp/upgrade/basicswap/network/nostr/nostr.py /opt/basicswap/basicswap/network/nostr/nostr.py
COPY --from=source /tmp/upgrade/basicswap/static/js/pages/offers-page.js /opt/basicswap/basicswap/static/js/pages/offers-page.js
COPY --from=source /tmp/upgrade/tests/basicswap/test_nostr.py /opt/basicswap/tests/basicswap/test_nostr.py
COPY --from=source /opt/basicswap/basicswap/static/js/modules/amm-template-validation.js /opt/basicswap/basicswap/static/js/modules/amm-template-validation.js
COPY --from=source /opt/basicswap/basicswap/static/js/pages/amm-page.js /opt/basicswap/basicswap/static/js/pages/amm-page.js
COPY --from=source /opt/basicswap/basicswap/static/js/pages/amm-tables.js /opt/basicswap/basicswap/static/js/pages/amm-tables.js
COPY --from=source /opt/basicswap/basicswap/templates/amm.html /opt/basicswap/basicswap/templates/amm.html
COPY --from=source /opt/basicswap/basicswap/ui/page_amm.py /opt/basicswap/basicswap/ui/page_amm.py
COPY --from=source /opt/basicswap/tests/basicswap/test_amm_config_api.py /opt/basicswap/tests/basicswap/test_amm_config_api.py
