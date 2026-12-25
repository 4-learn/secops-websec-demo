"""ShopMart（已修版？）—— 作業（取自 4-learn/pentest-lab homework/box1-broken，加上 TODO 標記）。

TODO 1（第 3、4 格）：/search 改成參數化查詢（刪掉黑名單）
TODO 2（第 5 格）：/greet 改成 html.escape 輸出編碼
TODO 3（第 7 格）：verify() 驗簽失敗就拒絕，不能 fallback
進階加分（第 10 格）：CORS 改成完整 Origin 精確比對
對答案：bash homework/check.sh（三項各自 ✓／✗，每項都會同時檢查「攻擊失敗」與「正常功能還在」）


和課堂 box1 不同：box1 是「明顯有洞」，這支是「開發者已經修過，但每個修法都有破綻」。
ch3〈Web 與 API 安全〉守方作業用。⚠️ 一樣只能在隔離本機 lab 跑。

你的任務（每個漏洞三步）：
  ① 證明這個「修法」還能被打穿（攻）
  ② 寫出真正的正解（守）
  ③ 證明正解擋得住

刻意埋的「破綻 fix」：
  /search        SQLi  —— 用關鍵字黑名單「過濾」（大小寫敏感、只掃一遍、沒擋引號）
  /greet         XSS   —— 只把 <script> 字面字串拿掉
  /login /admin  JWT   —— 密鑰換強了，但驗簽失敗會 fallback 成「不驗簽」直接解
  全站           CORS  —— 用「'shopmart.com' in origin」子字串判斷來反射 Origin
"""
import os
import sqlite3

import jwt  # PyJWT
from fastapi import FastAPI, Form, Request, Response
from fastapi.responses import HTMLResponse, JSONResponse

app = FastAPI(title="ShopMart (已修版?)")
DB = os.environ.get("SHOP_DB", "shop.db")

# 密鑰換強了（隨機長字串）—— 課堂那招「猜弱密鑰 secret」在這行不通。
# （但這不代表 JWT 就安全了，看 /admin 的 verify()。）
JWT_SECRET = os.environ.get(
    "JWT_SECRET", "homework-only-placeholder-change-me"
)


# 🐞【CORS 破綻】開發者不想再用 "*"，改成「只放行 shopmart.com」——
#    但用「子字串包含」判斷，https://evil.com/?x=shopmart.com、
#    https://shopmart.com.attacker.tld 都含這段字 → 照樣被反射放行 + 帶 credentials。
@app.middleware("http")
async def loose_cors(request: Request, call_next):
    resp = await call_next(request)
    origin = request.headers.get("origin", "")
    if "shopmart.com" in origin:  # 🐞 子字串比對，不是精確比對
        resp.headers["Access-Control-Allow-Origin"] = origin
        resp.headers["Access-Control-Allow-Credentials"] = "true"
    return resp


def run_sql(sql: str):
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    cur = con.cursor()
    cur.execute(sql)
    rows = [dict(r) for r in cur.fetchall()]
    con.close()
    return rows


# 🐞【SQLi 破綻】開發者沒改成參數化，改用「關鍵字黑名單」過濾。三個問題：
#    (1) 大小寫敏感 → oR / UnIoN / sElEcT 直接繞過
#    (2) 只掃一遍、不遞迴 → OORR 掃掉一次 OR 後又變回 OR
#    (3) 根本沒擋單引號 → 照樣能跳出字串
BLACKLIST = ["OR", "UNION", "SELECT", "DROP", "--"]


def sanitize(s: str) -> str:
    for bad in BLACKLIST:
        s = s.replace(bad, "")
    return s


@app.get("/")
def home():
    return JSONResponse(
        {
            "app": "ShopMart (已修版?)",
            "hint": "開發者說：SQLi/XSS/JWT/CORS 都修好了。真的嗎？",
            "endpoints": ["/search?name=", "/greet?name=", "/login (POST)", "/admin"],
        }
    )


# ── TODO 1：SQLi（黑名單過濾，可繞）──────────────────────────────────────
@app.get("/search")
def search(name: str = ""):
    safe = sanitize(name)
    sql = f"SELECT id, name, price FROM products WHERE name LIKE '%{safe}%'"
    try:
        return {"query": sql, "results": run_sql(sql)}
    except Exception as e:
        return JSONResponse({"query": sql, "error": str(e)}, status_code=500)


# ── TODO 2：XSS（只拿掉 <script>，可繞）─────────────────────────────────
@app.get("/greet", response_class=HTMLResponse)
def greet(name: str = "guest"):
    # 🐞 只黑名單 <script>/</script>，事件屬性、其他標籤、大小寫都沒擋
    safe = name.replace("<script>", "").replace("</script>", "")
    return f"<h1>Hello, {safe}!</h1><p>歡迎光臨 ShopMart</p>"


# ── 登入（這裡是參數化的，SQLi 只在 /search 練）────────────────
@app.post("/login")
def login(response: Response, username: str = Form(""), password: str = Form("")):
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    row = con.execute(
        "SELECT username, role FROM users WHERE username=? AND password=?",
        (username, password),
    ).fetchone()
    con.close()
    if not row:
        return JSONResponse({"error": "invalid credentials"}, status_code=401)
    token = jwt.encode(
        {"username": row["username"], "role": row["role"]}, JWT_SECRET, algorithm="HS256"
    )
    response.set_cookie("session", token, httponly=True)
    return {"token": token, "role": row["role"]}


# ── TODO 3：JWT 驗簽 fallback
def verify(token: str):
    try:
        return jwt.decode(token, JWT_SECRET, algorithms=["HS256"])
    except Exception:
        # 🐞【JWT 破綻】"為了相容還沒重簽的舊 token"，驗不過就 fallback 成不驗簽直接解。
        #    → 攻方送任何簽章對不上的 token（或 alg=none），都會掉進這條 → 不驗就放行。
        #    密鑰再強都沒用，因為這條路根本不驗簽。
        return jwt.decode(
            token, options={"verify_signature": False, "verify_exp": False}
        )


@app.get("/admin")
def admin(request: Request):
    token = request.headers.get("authorization", "").replace("Bearer ", "") or request.cookies.get(
        "session", ""
    )
    try:
        data = verify(token)
    except Exception:
        return JSONResponse({"error": "unauthorized"}, status_code=401)
    if data.get("role") != "admin":
        return JSONResponse({"error": "forbidden"}, status_code=403)
    return {"secret": "ADMIN PANEL：全站營收報表 / 所有客戶資料", "you": data}


@app.get("/health")
def health():
    return {"status": "ok"}
