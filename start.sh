#!/bin/bash
# build-20261210-014825
set -u

PW="${ROOT_PASSWORD:-${PASSWORD:-railway}}"
USR="${USERNAME:-root}"

echo "[init] user=$USR ssh=22 web=${PORT:-7681}"
echo "root:${PW}" | chpasswd
if [ "$USR" != "root" ]; then
  id "$USR" >/dev/null 2>&1 || useradd -m -s /bin/bash "$USR"
  echo "${USR}:${PW}" | chpasswd
fi

mkdir -p /run/sshd
/usr/sbin/sshd -D -e &
SSHD_PID=$!
echo "[init] sshd pid=$SSHD_PID"

python3 /health.py &
echo "[init] health server pid=$!"

exec /usr/local/bin/ttyd --writable -i 0.0.0.0 -p "${PORT:-7681}" \
     -c "${USR}:${PW}" /bin/bash
