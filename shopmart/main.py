"""ShopMart —— 刻意有多種漏洞的 FastAPI app（取自 4-learn/pentest-lab box1，資料庫路徑改成環境變數）。

⚠️ 這支程式「故意」寫得有一堆漏洞，給資安班兩門課用：
- ch3〈Web 與 API 安全〉守方：每章在這上面「攻一次 → 補洞 → 再攻驗證」。
- ch4〈白帽駭客〉攻方：用沒修版當攻擊鏈入口（/search 的 SQLi → dump users → SSH）。
絕對不要把這支 app 部署到任何對外環境。

刻意埋的洞（對應 ch3 章節）：
  /search    SQL Injection                （2a）
  /greet     Reflected XSS                 （2b）
  /feedback  Stored XSS + 無 CSRF token    （2b）
  /login     弱密鑰 JWT + 不安全 cookie + 無 rate limit （3 / 4a / 4b）
  /admin     信任可偽造的 JWT（壞掉的存取控制）          （3）
  全站       寬鬆 CORS + 缺 security headers            （5）
"""
import os
import sqlite3

import jwt  # PyJWT
from fastapi import FastAPI, Form, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, JSONResponse

app = FastAPI(title="ShopMart")
DB = os.environ.get("SHOP_DB", "shop.db")

# 🐞【ch5】寬鬆 CORS：任何來源都能帶 cookie 打這個 API（守方要收緊）
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# JWT key 由執行環境注入；課程可刻意注入弱值示範可猜測 key 的風險。
JWT_SECRET = os.environ["JWT_SECRET"]


def run_sql(sql: str):
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    cur = con.cursor()
    cur.executescript(sql) if ";" in sql else cur.execute(sql)
    rows = [dict(r) for r in cur.fetchall()]
    con.close()
    return rows


@app.get("/", response_class=HTMLResponse)
def home():
    return """
    <h1>ShopMart 商品查詢</h1>
    <form action="/search"><input name="name" placeholder="商品名稱"><button>查詢</button></form>
    """


# ── 2a：SQL Injection ───────────────────────────────────────────
@app.get("/search")
def search(name: str = ""):
    # 🐞 SQL Injection：直接字串拼接、無參數化（ch3 教怎麼改參數化；ch4 用 sqlmap 打）
    sql = f"SELECT id, name, price FROM products WHERE name LIKE '%{name}%'"
    try:
        return {"query": sql, "results": run_sql(sql)}
    except Exception as e:
        return JSONResponse({"query": sql, "error": str(e)}, status_code=500)


# ── 2b：Reflected XSS ───────────────────────────────────────────
@app.get("/greet", response_class=HTMLResponse)
def greet(name: str = "guest"):
    # 🐞 Reflected XSS：把使用者輸入直接塞進 HTML，沒有轉義
    return f"<h1>Hello, {name}!</h1><p>歡迎光臨 ShopMart</p>"


# ── 2b：Stored XSS + 無 CSRF token ──────────────────────────────
@app.get("/feedback", response_class=HTMLResponse)
def feedback_list():
    rows = run_sql("SELECT msg FROM feedback ORDER BY id DESC")
    # 🐞 Stored XSS：把存起來的留言原樣render，沒有轉義
    items = "".join(f"<li>{r['msg']}</li>" for r in rows)
    # 🐞 無 CSRF token：這個會改狀態的表單沒有任何防偽造保護
    return f"""
    <h2>顧客留言</h2>
    <ul>{items}</ul>
    <form method="post" action="/feedback">
      <input name="msg" placeholder="留言"><button>送出</button>
    </form>
    """


@app.post("/feedback")
def feedback_add(msg: str = Form("")):
    con = sqlite3.connect(DB)
    con.execute("INSERT INTO feedback (msg) VALUES (?)", (msg,))
    con.commit()
    con.close()
    return HTMLResponse('<p>已送出。<a href="/feedback">回留言板</a></p>')


# ── 3 / 4a / 4b：登入、JWT、cookie ──────────────────────────────
@app.post("/login")
def login(response: Response, username: str = Form(""), password: str = Form("")):
    # 🐞【ch4a】無 rate limit：可以無限次嘗試 → 暴力破解
    rows = run_sql(
        f"SELECT username, role FROM users WHERE username='{username}' AND password='{password}'"
    )
    if not rows:
        return JSONResponse({"error": "invalid credentials"}, status_code=401)
    role = rows[0]["role"]
    # 🐞【ch3-3】用弱密鑰簽 JWT；攻方猜到 secret 就能偽造
    token = jwt.encode({"username": username, "role": role}, JWT_SECRET, algorithm="HS256")
    # 🐞【ch4b/ch5】cookie 沒有 HttpOnly / Secure flag
    response.set_cookie("session", token)
    return {"token": token, "role": role}


@app.get("/admin")
def admin(request: Request):
    # 🐞【ch3-3】信任 JWT 裡的 role，而密鑰是弱的 → 偽造的 token 也會被放行
    token = request.cookies.get("session") or request.headers.get("authorization", "").replace("Bearer ", "")
    try:
        data = jwt.decode(token, JWT_SECRET, algorithms=["HS256"])
    except Exception:
        return JSONResponse({"error": "unauthorized"}, status_code=401)
    if data.get("role") != "admin":
        return JSONResponse({"error": "forbidden"}, status_code=403)
    return {"secret": "ADMIN PANEL：全站營收報表 / 所有客戶資料", "you": data}


@app.get("/health")
def health():
    return {"status": "ok"}
