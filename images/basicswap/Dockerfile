FROM ghcr.io/connorslab/paperclip-basicswap-umbrel:0.1.0-beta.7@sha256:d7fd20ae770eb39a53d8dfcf27a084cb86a4fcf7f802cf5316efc4540851753b
USER root
COPY connections.py operator_web.py operator.html /opt/runtime/
COPY umbrel_auth.py /opt/basicswap/basicswap/ui/
COPY adapt.py /tmp/umbrel-hotfix.py
RUN python /tmp/umbrel-hotfix.py && rm /tmp/umbrel-hotfix.py
USER 1000:1000
