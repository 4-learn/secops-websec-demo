#!/bin/bash
# 09｜沒有限速 vs 每秒 10 次；沒有 key、key 錯
. "$(dirname "$0")/lib.sh"
A='X-API-Key: key-acme-123'
c() { for i in $(seq 1 30); do curl -s -o /dev/null -w '%{http_code}\n' "$1/vulns?vendor=ivanti" -H "$A"; done | sort | uniq -c | tr '\n' ' '; echo; }
echo "\$ 同一把 key 連打 30 次（漏洞版）"; c $KV; echo
echo "\$ 同一把 key 連打 30 次（安全版，每秒 10 次）"; c $KS; echo
run "curl -s -i $KS/vulns?vendor=ivanti -H '$A' | grep -iE '^HTTP|retry-after' | head -2"
run "curl -s -w ' [%{http_code}]' '$KS/vulns?vendor=ivanti'"
run "curl -s -w ' [%{http_code}]' '$KS/vulns?vendor=ivanti' -H 'X-API-Key: guess'"
