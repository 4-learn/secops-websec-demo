#!/bin/bash
# 06｜CSRF 與 cookie 旗標
. "$(dirname "$0")/lib.sh"
echo "# 別的網站偷偷幫你送一個表單（沒有 CSRF token）"
run "curl -s -X POST $V/feedback -H 'Origin: https://evil.example' -d 'msg=我是別的網站送的'"
run "curl -s -X POST $F/feedback -H 'Origin: https://evil.example' -d 'msg=我是別的網站送的'"
echo "# 修補版：先拿表單裡的 token 再送"
run "T=\$(curl -s $F/feedback | grep -o 'name=\"csrf\" value=\"[^\"]*' | cut -d'\"' -f4); curl -s -X POST $F/feedback --data-urlencode \"csrf=\$T\" -d 'msg=正常留言'"
echo "# 登入後的 Set-Cookie"
run "curl -s -i -X POST $V/login -d 'username=alice&password=alice123' | grep -i set-cookie"
run "curl -s -i -X POST $F/login -d 'username=alice&password=alice123' | grep -i set-cookie | sed 's/session=[^;]*/session=…/'"
