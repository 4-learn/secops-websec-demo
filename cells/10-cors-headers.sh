#!/bin/bash
# 10｜CORS 與 Security Headers
. "$(dirname "$0")/lib.sh"
E='Origin: https://evil.example'
ao() { grep -i '^access-control-allow-origin' || echo '（沒有 Allow-Origin：瀏覽器不讓那個網站讀回應）'; }
run "curl -s -i $V/health -H '$E' | grep -i '^access-control'"
run "curl -s -i $F/health -H '$E' | ao"
run "curl -s -i $F/health -H 'Origin: https://shopmart.example' | ao"
run "curl -s -I $V/ | grep -iE 'content-security|x-frame|x-content-type|strict-transport|referrer' || echo '（一個都沒有）'"
run "curl -s -I $F/ | grep -iE 'content-security|x-frame|x-content-type|strict-transport|referrer'"
