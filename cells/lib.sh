# 印出指令再執行（輸出就是簡報上的實測）。V＝漏洞版、F＝修補版
ao() { grep -i "^access-control-allow-origin" || echo "（沒有 Allow-Origin：瀏覽器不讓那個網站讀回應）"; }; export -f ao
run() { echo "\$ $*"; eval "$@" 2>&1; echo; echo; }
V=${V:-http://localhost:8100}; F=${F:-http://localhost:8101}; KV=${KV:-http://localhost:8200}; KS=${KS:-http://localhost:8201}
