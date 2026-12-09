ARG RUNTIME_IMAGE=ghcr.io/connorslab/basicswap-runtime:0.19.5-paperclip.23@sha256:5b029f8f762879e0c7d71b24d0ed649287c8c752f2f057aab612b0c23e6e5c91
FROM ${RUNTIME_IMAGE} AS runtime

FROM runtime AS adapter
USER root
RUN apt-get update && apt-get install -y --no-install-recommends patch
COPY umbrel.patch /tmp/umbrel.patch
WORKDIR /
# Work on a sparse copy so only the platform-specific files enter the final layer.
RUN mkdir /overlay && \
    sed -n 's|^--- a/||p' /tmp/umbrel.patch | xargs cp --parents -t /overlay && \
    patch -d /overlay -p1 --batch --forward --fuzz=0 --no-backup-if-mismatch < /tmp/umbrel.patch
COPY --chmod=0664 connections.py operator_web.py operator.html umbrel.py /overlay/opt/runtime/
COPY umbrel-tor.patch /tmp/umbrel-tor.patch
RUN sed -n 's|^--- a/||p' /tmp/umbrel-tor.patch | xargs cp --parents --no-clobber -t /overlay && \
    patch -d /overlay -p1 --batch --forward --fuzz=0 --no-backup-if-mismatch < /tmp/umbrel-tor.patch
COPY --chmod=0664 managed_tor.py umbrel_auth.py /overlay/opt/basicswap/basicswap/ui/

FROM runtime
USER root
RUN apt-get update && apt-get install -y --no-install-recommends tor && rm -rf /var/lib/apt/lists/*
USER 1000:1000
COPY --from=adapter /overlay/opt/ /opt/
