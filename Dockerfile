FROM ubuntu:24.04
ENV BUILD_ID="build-20261210-014825"

ENV DEBIAN_FRONTEND=noninteractive
ENV LANG=C.UTF-8

RUN apt-get update && apt-get install -y --no-install-recommends \
      openssh-server ca-certificates curl wget git tini sudo \
      python3 python3-pip nano vim-tiny less procps iproute2 iputils-ping \
      net-tools dnsutils unzip tar htop tmux \
    && rm -rf /var/lib/apt/lists/*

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
RUN mkdir -p /run/sshd /var/run/sshd && \
    printf 'PermitRootLogin yes\nPasswordAuthentication yes\nUsePAM yes\nClientAliveInterval 60\n' >> /etc/ssh/sshd_config && \
    ssh-keygen -A

COPY start.sh /start.sh
COPY health.py /health.py
RUN chmod +x /start.sh /health.py

EXPOSE 22 7681 8081

ENTRYPOINT ["/usr/bin/tini", "--"]
CMD ["/start.sh"]
