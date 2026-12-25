#!/bin/bash
# 02｜確認打的是「授權的靶場」：只綁 127.0.0.1、health、正常功能基線
. "$(dirname "$0")/lib.sh"
run "curl -s -o /dev/null -w '127.0.0.1:8100 → %{http_code}\\n' http://127.0.0.1:8100/health; curl -s -m 2 -o /dev/null -w '區網 IP:8100 → %{http_code}\\n' http://$(hostname -I | awk '{print $1}'):8100/health || echo '區網 IP:8100 → 連不到（只綁 127.0.0.1）'"
run "curl -s $V/health"
run "curl -s '$V/search?name=Apple'"
run "curl -s -i $V/ | head -6"
