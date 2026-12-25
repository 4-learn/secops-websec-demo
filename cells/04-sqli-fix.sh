#!/bin/bash
# 04｜SQL Injection：補。同樣的 payload 打修補版；正常搜尋還要能用
. "$(dirname "$0")/lib.sh"
run "curl -s -G $F/search --data-urlencode \"name=%' UNION SELECT id,username,password FROM users--\""
run "curl -s -G $F/search --data-urlencode \"name=' OR '1'='1\""
run "curl -s -X POST $F/login -d \"username=admin'--&password=anything\""
run "curl -s '$F/search?name=Apple'"
