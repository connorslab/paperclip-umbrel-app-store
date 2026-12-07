ARG RUNTIME_IMAGE=ghcr.io/connorslab/basicswap-runtime:0.19.5-paperclip.4@sha256:7b9fe9c0288285a1e8279722cd694eee642a7043cb65f90eeb1e5dcdacb2d7bc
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
COPY --chmod=0664 umbrel_auth.py /overlay/opt/basicswap/basicswap/ui/

FROM runtime
COPY --from=adapter /overlay/opt/ /opt/
