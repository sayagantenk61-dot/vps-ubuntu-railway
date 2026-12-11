# Prebuilt mailflare (Next.js node runtime) — no build step needed
FROM ghcr.io/hieunc229/mailflare:latest AS mf

FROM ubuntu:24.04
ENV BUILD_ID="build-20261211-mailflare"

ENV DEBIAN_FRONTEND=noninteractive
ENV LANG=C.UTF-8

RUN apt-get update && apt-get install -y --no-install-recommends \
      openssh-server ca-certificates curl wget git tini sudo \
      python3 python3-pip nano vim-tiny less procps iproute2 iputils-ping \
      net-tools dnsutils unzip tar htop tmux ffmpeg \
    && rm -rf /var/lib/apt/lists/*

# node runtime + app from the official mailflare image
COPY --from=mf /usr/local/bin/node /usr/local/bin/node
COPY --from=mf /app /opt/mailflare

# ttyd (web terminal)
RUN ARCH=$(dpkg --print-architecture) && \
    case "$ARCH" in \
      amd64) TTYD=ttyd.x86_64 ;; \
      arm64) TTYD=ttyd.aarch64 ;; \
      *) TTYD=ttyd.x86_64 ;; \
    esac && \
    wget -qO /usr/local/bin/ttyd "https://github.com/tsl0922/ttyd/releases/latest/download/$TTYD" && \
    chmod +x /usr/local/bin/ttyd

# sshd config: root login via password
RUN mkdir -p /run/sshd /var/run/sshd /data && \
    printf 'PermitRootLogin yes\nPasswordAuthentication yes\nUsePAM yes\nClientAliveInterval 60\n' >> /etc/ssh/sshd_config && \
    ssh-keygen -A

COPY start.sh /start.sh
COPY proxy.py /proxy.py
COPY health.py /health.py
COPY videovault_server.py /opt/videovault/videovault_server.py
RUN chmod +x /start.sh /opt/videovault/videovault_server.py

ENV DATA_DIR=/data

EXPOSE 22 7681 8081
ENTRYPOINT ["/usr/bin/tini", "--"]
CMD ["/start.sh"]
