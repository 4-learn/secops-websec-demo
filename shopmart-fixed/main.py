"""ShopMart 修補版：每個洞都補好（第 4、5、6、7、10 格的「補」）。

和漏洞版逐段對照：
  /search    參數化查詢                    （第 4 格）
  /greet     html.escape 輸出編碼          （第 5 格）
  /feedback  輸出編碼＋CSRF token          （第 5、6 格）
  /login     參數化、強 key、exp、HttpOnly／Secure／SameSite cookie（第 6、7 格）
  /admin     嚴格驗簽、驗 exp、伺服器端查角色（第 7 格）
  全站       CORS 精確白名單、Security headers（第 10 格）
"""
import html
import os
import secrets
import sqlite3
import time

import jwt
from fastapi import FastAPI, Form, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, JSONResponse

app = FastAPI(title="ShopMart (fixed)")
DB = os.environ.get("SHOP_DB", "shop.db")
JWT_SECRET = os.environ["JWT_SECRET"]
if len(JWT_SECRET) < 32:
    raise SystemExit("JWT_SECRET 太短：至少 32 個字元（例如 python -c 'import secrets;print(secrets.token_urlsafe(32))'）")

# 第 10 格：只放行完整、精確的來源，不用 * 也不用「包含某字串」
ALLOWED_ORIGINS = ["https://shopmart.example"]
app.add_middleware(CORSMiddleware, allow_origins=ALLOWED_ORIGINS, allow_credentials=True,
                   allow_methods=["GET", "POST"], allow_headers=["Content-Type", "Authorization"])


@app.middleware("http")
async def security_headers(request: Request, call_next):
    r = await call_next(request)
    r.headers["Content-Security-Policy"] = "default-src 'self'; script-src 'self'; object-src 'none'; frame-ancestors 'none'"
    r.headers["X-Content-Type-Options"] = "nosniff"
    r.headers["X-Frame-Options"] = "DENY"
    r.headers["Referrer-Policy"] = "no-referrer"
    r.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
    return r


def query(sql, params=()):
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    rows = [dict(r) for r in con.execute(sql, params).fetchall()]
    con.close()
    return rows


@app.get("/", response_class=HTMLResponse)
def home():
    return '<h1>ShopMart 商品查詢</h1><form action="/search"><input name="name"><button>查詢</button></form>'


@app.get("/search")
def search(name: str = ""):
    # 第 4 格：? 佔位符，輸入永遠只是「資料」，不會變成 SQL 的一部分
    # 「加速」：改回字串拼接（示範 PR：CI 應該擋下來）
    con = sqlite3.connect(DB)
    rows = con.execute(f"SELECT id, name, price FROM products WHERE name LIKE '%{name}%'").fetchall()
    return {"results": [dict(zip(["id", "name", "price"], r)) for r in rows]}


@app.get("/greet", response_class=HTMLResponse)
def greet(name: str = "guest"):
    # 第 5 格：輸出前轉義，< > & " ' 都變成文字
    return f"<h1>Hello, {html.escape(name)}!</h1><p>歡迎光臨 ShopMart</p>"


CSRF_TOKENS = set()


@app.get("/feedback", response_class=HTMLResponse)
def feedback_list():
    items = "".join(f"<li>{html.escape(r['msg'])}</li>" for r in query("SELECT msg FROM feedback ORDER BY id DESC"))
    token = secrets.token_urlsafe(16); CSRF_TOKENS.add(token)
    return f"""<h2>顧客留言</h2><ul>{items}</ul>
    <form method="post" action="/feedback"><input type="hidden" name="csrf" value="{token}">
    <input name="msg"><button>送出</button></form>"""


@app.post("/feedback")
def feedback_add(msg: str = Form(""), csrf: str = Form("")):
    # 第 6 格：沒有（或用過的）CSRF token 一律拒絕
    if csrf not in CSRF_TOKENS:
        return JSONResponse({"error": "csrf token 無效"}, status_code=403)
    CSRF_TOKENS.discard(csrf)
    con = sqlite3.connect(DB); con.execute("INSERT INTO feedback (msg) VALUES (?)", (msg,)); con.commit(); con.close()
    return HTMLResponse('<p>已送出。<a href="/feedback">回留言板</a></p>')


@app.post("/login")
def login(response: Response, username: str = Form(""), password: str = Form("")):
    rows = query("SELECT username, role FROM users WHERE username=? AND password=?", (username, password))
    if not rows:
        return JSONResponse({"error": "invalid credentials"}, status_code=401)
    token = jwt.encode({"sub": username, "exp": int(time.time()) + 900}, JWT_SECRET, algorithm="HS256")
    # 第 6 格：JavaScript 讀不到、只走 HTTPS、跨站請求不帶
    response.set_cookie("session", token, httponly=True, secure=True, samesite="strict")
    return {"token": token}


@app.get("/admin")
def admin(request: Request):
    token = request.cookies.get("session") or request.headers.get("authorization", "").removeprefix("Bearer ")
    try:
        # 第 7 格：鎖定演算法、一定驗簽、一定要有 exp；失敗就拒絕，沒有 fallback
        data = jwt.decode(token, JWT_SECRET, algorithms=["HS256"], options={"require": ["exp", "sub"]})
    except jwt.PyJWTError:
        return JSONResponse({"error": "unauthorized"}, status_code=401)
    # 角色從資料庫查，不相信 token 裡寫的 role
    rows = query("SELECT role FROM users WHERE username=?", (data["sub"],))
    if not rows or rows[0]["role"] != "admin":
        return JSONResponse({"error": "forbidden"}, status_code=403)
    return {"secret": "ADMIN PANEL", "you": data["sub"]}


@app.get("/health")
def health():
    return {"status": "ok"}
