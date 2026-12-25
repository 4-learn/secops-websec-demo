"""kev-api 合作夥伴版：每個夥伴有自己的 API key，可以把查詢存成「報告」。

    GET  /vulns?vendor=x          需要 X-API-Key
    POST /reports?vendor=x        存一份報告（屬於這把 key 的夥伴）
    GET  /reports/{id}            讀報告

LAB_MODE=vulnerable 時，第 8、9 格要攻的兩個洞會打開：
  - /reports/{id} 只檢查「有沒有 key」，不檢查「是不是你的」（BOLA／IDOR，OWASP API #1）
  - 沒有限速：同一把 key 一秒可以打幾百次
"""
import json
import os
import pathlib
import time
from collections import defaultdict, deque

from fastapi import Depends, FastAPI, Header, HTTPException

VULN = os.environ.get("LAB_MODE") == "vulnerable"
DATA = json.loads((pathlib.Path(__file__).parent / "kev.json").read_text(encoding="utf-8"))["vulnerabilities"]
# key 正式環境要放 Secret Manager；這裡用環境變數，格式 名字:key,名字:key
KEYS = dict(reversed(p.split(":", 1)) for p in os.environ.get("PARTNER_KEYS", "acme:key-acme-123,globex:key-globex-456").split(","))
LIMIT, WINDOW = int(os.environ.get("RATE_LIMIT", "10")), 1.0
hits = defaultdict(deque)
REPORTS = {}
app = FastAPI(title="kev-api partner")


def partner(x_api_key: str = Header(default="")):
    who = KEYS.get(x_api_key)
    if not who:
        raise HTTPException(401, "API key 無效")
    if not VULN:
        q, now = hits[who], time.monotonic()
        while q and now - q[0] > WINDOW:
            q.popleft()
        if len(q) >= LIMIT:
            raise HTTPException(429, "太快了", headers={"Retry-After": "1"})
        q.append(now)
    return who


@app.get("/health")
def health():
    return {"status": "ok", "mode": "vulnerable" if VULN else "secure"}


@app.get("/vulns")
def vulns(vendor: str, who: str = Depends(partner)):
    rows = [v for v in DATA if v["vendorProject"].lower() == vendor.lower()]
    return {"partner": who, "count": len(rows)}


@app.post("/reports")
def make_report(vendor: str, who: str = Depends(partner)):
    rid = len(REPORTS) + 1
    REPORTS[rid] = {"id": rid, "owner": who, "vendor": vendor,
                    "cves": [v["cveID"] for v in DATA if v["vendorProject"].lower() == vendor.lower()][:5]}
    return REPORTS[rid]


@app.get("/reports/{rid}")
def get_report(rid: int, who: str = Depends(partner)):
    r = REPORTS.get(rid)
    if not r:
        raise HTTPException(404, "沒有這份報告")
    if not VULN and r["owner"] != who:
        # 不要回 403：回 404，連「這份報告存在」都不告訴別人
        raise HTTPException(404, "沒有這份報告")
    return r
