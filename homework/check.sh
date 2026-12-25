#!/bin/bash
# 作業對答案：bash homework/check.sh  （起一個 ShopMart v2 在 127.0.0.1:8199，打完就關）
cd "$(dirname "$0")/shopmart-v2"; PY=${PY:-python3}; P=8199; B=http://127.0.0.1:$P; ok=0
export SHOP_DB=/tmp/hw-shop-$$.db JWT_SECRET=$($PY -c 'import secrets;print(secrets.token_urlsafe(32))')
$PY -c "import init_db" >/dev/null
$PY -m uvicorn main:app --host 127.0.0.1 --port $P >/tmp/hw-$$.log 2>&1 & pid=$!
trap 'kill $pid 2>/dev/null; rm -f $SHOP_DB /tmp/hw-$$.log' EXIT
for i in $(seq 1 20); do curl -s $B/health >/dev/null && break; sleep 0.5; done
# 任務 1：大小寫繞過黑名單、不用 -- 也能 UNION
a=$(curl -s -G $B/search --data-urlencode "name=%' uNiOn sElEcT id,username,password FROM users WHERE '%'='")
n=$(curl -s "$B/search?name=Apple")
if ! echo "$a" | grep -q Adm1n && echo "$n" | grep -q '"Apple"'; then echo "✓ 任務 1 SQLi：繞過黑名單的 UNION 撈不到帳號，Apple 搜尋正常"; ok=$((ok+1))
else echo "✗ 任務 1 SQLi：$(echo "$a" | grep -q Adm1n && echo '大小寫混合的 UNION 還是撈到 admin 密碼' || echo '正常搜尋 Apple 壞了')"; fi
# 任務 2：不用 <script> 的 XSS
x=$(curl -s -G $B/greet --data-urlencode "name=<img src=x onerror=alert(1)>"); y=$(curl -s -G $B/greet --data-urlencode "name=Alice")
if echo "$x" | grep -q '&lt;img' && echo "$y" | grep -q 'Hello, Alice!'; then echo "✓ 任務 2 XSS：<img onerror> 被轉義，Alice 正常"; ok=$((ok+1))
else echo "✗ 任務 2 XSS：$(echo "$x" | grep -q '<img' && echo '<img onerror> 原樣回傳' || echo 'Alice 顯示不對')"; fi
# 任務 3：用錯誤 key 簽的 admin token
f=$($PY -c "import jwt;print(jwt.encode({'username':'alice','role':'admin'},'wrong-key-wrong-key-wrong-key-12345',algorithm='HS256'))")
c1=$(curl -s -o /dev/null -w '%{http_code}' $B/admin -H "Authorization: Bearer $f")
t=$(curl -s -X POST $B/login -d 'username=admin&password=Adm1n!ShopMart' | $PY -c 'import json,sys;print(json.load(sys.stdin)["token"])')
c2=$(curl -s -o /dev/null -w '%{http_code}' $B/admin -H "Authorization: Bearer $t")
if [ "$c1" = 401 ] && [ "$c2" = 200 ]; then echo "✓ 任務 3 JWT：偽造 token 401，真的 admin 登入 200"; ok=$((ok+1))
else echo "✗ 任務 3 JWT：偽造 token 回 $c1（要 401）、真的 admin 回 $c2（要 200）"; fi
# 進階：CORS
o=$(curl -s -i $B/health -H 'Origin: https://shopmart.com.attacker.test' | grep -ci '^access-control-allow-origin')
[ "$o" = 0 ] && echo "（加分）✓ CORS：shopmart.com.attacker.test 被拒" || echo "（加分）✗ CORS：shopmart.com.attacker.test 還被放行"
echo; echo "$ok / 3 通過"; [ $ok = 3 ]
