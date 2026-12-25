#!/bin/bash
# 起停本課的練習站（只綁 127.0.0.1）：
#   bash lab.sh up      ShopMart 漏洞版 :8100、修補版 :8101、kev-api 漏洞版 :8200、安全版 :8201
#   bash lab.sh down
cd "$(dirname "$0")"; R=$PWD; PY=${PY:-python3}; mkdir -p .run
start() { # 名稱 資料夾 port 其他環境變數…
  local n=$1 d=$2 p=$3; shift 3
  ( cd $R/$d && env "$@" SHOP_DB="$R/.run/$n.db" $PY -c "import init_db" >/dev/null 2>&1 || true )
  cd $R/$d; env "$@" SHOP_DB="$R/.run/$n.db" nohup $PY -m uvicorn main:app --host 127.0.0.1 --port $p >$R/.run/$n.log 2>&1 &
  echo $! > $R/.run/$n.pid; cd $R
}
case $1 in
  up)
    start shop-vuln shopmart 8100 JWT_SECRET=secret
    start shop-fixed shopmart-fixed 8101 JWT_SECRET=$(python3 -c 'import secrets;print(secrets.token_urlsafe(32))')
    start kev-vuln kev-api 8200 LAB_MODE=vulnerable
    start kev-safe kev-api 8201 LAB_MODE=secure
    sleep 3; for p in 8100 8101 8200 8201; do printf "%s " $p; curl -s localhost:$p/health; echo; done ;;
  down)
    for f in $R/.run/*.pid; do kill $(cat $f) 2>/dev/null; done; rm -rf $R/.run; echo down ;;
esac
