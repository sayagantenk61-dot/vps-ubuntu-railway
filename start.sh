#!/bin/bash
# build-20261211-mailflare
set -u

PW="${ROOT_PASSWORD:-${PASSWORD:-railway}}"
USR="${USERNAME:-root}"
PORT="${PORT:-7681}"

echo "[init] user=$USR ssh=22 web=$PORT"
echo "root:${PW}" | chpasswd
if [ "$USR" != "root" ]; then
  id "$USR" >/dev/null 2>&1 || useradd -m -s /bin/bash "$USR"
  echo "${USR}:${PW}" | chpasswd
fi

mkdir -p /run/sshd /data
/usr/sbin/sshd -D -e &
echo "[init] sshd pid=$!"
python3 /health.py &
echo "[init] health pid=$!"

# --- web terminal (internal only, behind /ttyd on the proxy) ---
(
  while true; do
    /usr/local/bin/ttyd -W -i 127.0.0.1 -p 8081 -b /ttyd -c "${USR}:${PW}" /bin/bash
    sleep 1
  done
) &
echo "[init] ttyd internal :8081 (base /ttyd) pid=$!"

# --- videovault player (grid + serve /VideoVault) ---
if [ -f /opt/videovault/videovault_server.py ]; then
  ( mkdir -p /VideoVault/covers && cd /VideoVault &&     while true; do python3 /opt/videovault/videovault_server.py; echo "[vv] exited rc=$? -> 2s"; sleep 2; done ) &
  echo "[init] videovault :8090 pid=$!"
fi

# --- mailflare ---
if [ -f /opt/mailflare/dist/server.mjs ]; then
  (
    cd /opt/mailflare || exit 1
    while true; do
      PORT=3000 DATA_DIR=/data MAILFLARE_RUNTIME=node NODE_ENV=production \
        /usr/local/bin/node dist/server.mjs
      echo "[mailflare] exited rc=$? -> restart in 2s"
      sleep 2
    done
  ) &
  echo "[init] mailflare :3000 pid=$!"
else
  echo "[init] mailflare NOT FOUND at /opt/mailflare"
fi

# --- main process: proxy on $PORT (never exits; restarted if it does) ---
while true; do
  python3 /proxy.py "$PORT"
  echo "[proxy] exited rc=$? -> restart in 1s"
  sleep 1
done
