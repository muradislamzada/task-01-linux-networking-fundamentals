#!/usr/bin/env bash
set -e
echo "=== IP unvanlari (ip addr) ==="
ip -brief addr show
echo
echo "=== Marsrutlasdirma cedveli (ip route) ==="
ip route
echo
echo "=== Dinleyen portlar (ss -tulnp, yalniz TCP/UDP listen) ==="
ss -tulnp 2>&1 | head -20
echo
echo "=== DNS: localhost -> 127.0.0.1 (getent, sistem NSS vasitesile) ==="
getent hosts localhost
echo
echo "=== Ping: yalnizca localhost (127.0.0.1), xarici host yoxdur ==="
ping -c 3 127.0.0.1
echo
echo "=== Sadə localhost HTTP serveri qaldirilir (Python, port 8000) ==="
python3 -m http.server 8000 --bind 127.0.0.1 >/tmp/httpd.log 2>&1 &
HTTPD_PID=$!
sleep 1
echo "=== curl ile HTTP basliqlarini gormek (HTTP -> acig metn) ==="
curl -sI http://127.0.0.1:8000/
echo
kill $HTTPD_PID 2>/dev/null || true
echo "=== /etc/services-den tanis portlarin qeydi (HTTP/HTTPS/SSH/DNS) ==="
grep -E "^(http|https|ssh|domain)\s" /etc/services | sort -u
