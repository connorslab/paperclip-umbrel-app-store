FROM ghcr.io/connorslab/paperclip-basicswap-umbrel:0.1.0-beta.9@sha256:ce53eecf4d28b6fd179a46619271623b4c40dc8efa619c1c5bf71bb8d2325769 AS previous
FROM previous AS build
USER root
RUN apt-get update -qq && apt-get install -y --no-install-recommends git && rm -rf /var/lib/apt/lists/*
WORKDIR /tmp/upgrade
ADD https://codeload.github.com/connorslab/basicswap/tar.gz/708fc567b977f9bef5fdc85f5d9b7d41e2107d9f engine.tar.gz
ADD https://codeload.github.com/connorslab/basicswap-startos/tar.gz/ece71ee5bf2ee2d517942dd0d358c35e7966ddba package.tar.gz
RUN echo 'ed699735ad14359af71d91d3dcefb823ef5ff56206c05a5d16c54cd7e175e9c0  engine.tar.gz' | sha256sum -c - && \
    echo 'ed51c111e44d234939ea56b2c20b92f4a3dd3f629d7bc55c7e1d0708c194fd4d  package.tar.gz' | sha256sum -c - && \
    mkdir engine package && tar xf engine.tar.gz --strip-components=1 -C engine && tar xf package.tar.gz --strip-components=1 -C package && \
    git -C engine apply --include=basicswap/chainparams.py ../package/patches/startos-internal-particl.patch && \
    git -C engine apply --include=doc/coins/xbt.md ../package/patches/draft-xbt-pairs.patch && \
    git -C /opt/basicswap apply /tmp/upgrade/package/patches/xbt-wallet-derivation.patch

FROM previous
COPY --from=build /opt/basicswap/basicswap/basicswap.py /opt/basicswap/basicswap/
COPY --from=build /tmp/upgrade/engine/basicswap/chainparams.py /opt/basicswap/basicswap/
COPY --from=build /tmp/upgrade/engine/basicswap/static/js/modules/notification-manager.js /opt/basicswap/basicswap/static/js/modules/
COPY --from=build /tmp/upgrade/engine/doc/coins/xbt.md /opt/basicswap/doc/coins/
COPY --from=build /tmp/upgrade/package/runtime/service.py /tmp/upgrade/package/runtime/recovery.py /tmp/upgrade/package/runtime/xbt_upgrade.py /opt/runtime/
