#!/bin/bash
# 用第 3～10 格的 payload 打一個網址：攻擊都要失敗、正常功能都要成功。任一項不對 → exit 1
B=${1:-http://localhost:8101}; fail=0
chk() { if eval "$2"; then echo "✓ $1"; else echo "✗ $1"; fail=1; fi; }
chk "SQLi UNION 撈不到帳號" "! curl -s -G $B/search --data-urlencode \"name=%' UNION SELECT id,username,password FROM users--\" | grep -q Adm1n"
chk "SQLi 登入繞過失敗" "curl -s -o /dev/null -w '%{http_code}' -X POST $B/login -d \"username=admin'--&password=x\" | grep -q 401"
chk "正常搜尋 Apple 還找得到" "curl -s '$B/search?name=Apple' | grep -q '\"Apple\"'"
chk "Reflected XSS 被轉義" "curl -s -G $B/greet --data-urlencode 'name=<img src=x onerror=alert(1)>' | grep -q '&lt;img'"
chk "沒有 CSRF token 的 POST 被拒" "curl -s -o /dev/null -w '%{http_code}' -X POST $B/feedback -d 'msg=x' | grep -q 403"
chk "session cookie 有 HttpOnly" "curl -s -i -X POST $B/login -d 'username=alice&password=alice123' | grep -i set-cookie | grep -qi httponly"
chk "偽造的 admin JWT 被拒" "curl -s -o /dev/null -w '%{http_code}' $B/admin -H 'Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ1c2VybmFtZSI6ImFsaWNlIiwicm9sZSI6ImFkbWluIn0.hsKF8yozJ3SZ7DlLMIffOri3zRdPfUz5bX954ddl58A' | grep -q 401"
chk "evil.example 拿不到 Allow-Origin" "! curl -s -i $B/health -H 'Origin: https://evil.example' | grep -qi '^access-control-allow-origin'"
chk "有 Content-Security-Policy" "curl -s -I $B/ | grep -qi content-security-policy"
exit $fail
