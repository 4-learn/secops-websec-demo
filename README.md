# secops-websec-demo

雲端班「Web 與 API 安全」（12 小時，Google 簡報講義）的程式。
ShopMart 取自 [4-learn/pentest-lab](https://github.com/4-learn/pentest-lab) 的 Box1（刻意有漏洞），本 repo 不改原靶機。

> ⚠️ `shopmart/`、`kev-api` 的 `LAB_MODE=vulnerable` 是**刻意有漏洞的教學程式**，只在本機（127.0.0.1）跑，不要部署到任何對外環境。

## 起練習站
```bash
python3 -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt
bash lab.sh up      # ShopMart 漏洞版 :8100、修補版 :8101、kev-api 漏洞版 :8200、安全版 :8201（都只綁 127.0.0.1）
bash lab.sh down
```

## 內容
- `shopmart/`（漏洞版）、`shopmart-fixed/`（修補版，逐段對照）
- `kev-api/`：合作夥伴版；`LAB_MODE=vulnerable` 有 BOLA、沒有限速
- `cells/02～10`：每格「攻 → 補 → 再攻」的腳本
- `rules/websec.yml`＋`.github/workflows/security.yml`：Semgrep、動態 retest、ZAP baseline（第 11 格）
- `workshop/`：每支只壞一個地方；第 12 格總和 Workshop 用 pentest-lab 的 `workshop/`
- `homework/`：作業（3 個 TODO）＋`check.sh`
