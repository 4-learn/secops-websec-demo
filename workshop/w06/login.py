# Workshop 06｜登入成功設 cookie：JavaScript 還是讀得到 session（只壞一個地方）
from fastapi import FastAPI, Response
app = FastAPI()
@app.post("/login")
def login(response: Response):
    response.set_cookie("session", "abc123", secure=True, samesite="strict")
    return {"ok": True}
