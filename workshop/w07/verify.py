# Workshop 07｜為了相容舊 token，驗簽失敗時「再解一次」（取自 pentest-lab homework 題目 3；只壞一個地方）
import jwt, sys
SECRET = "a-very-long-random-secret-that-nobody-can-guess-1234567890"
def verify(token):
    try:
        return jwt.decode(token, SECRET, algorithms=["HS256"])
    except jwt.InvalidSignatureError:
        return jwt.decode(token, options={"verify_signature": False})
forged = jwt.encode({"sub": "alice", "role": "admin"}, "wrong-key-wrong-key-wrong-key-123", algorithm="HS256")
try:
    print("偽造 token →", verify(forged))
except jwt.PyJWTError as e:
    print("偽造 token → 拒絕：", type(e).__name__)
good = jwt.encode({"sub": "alice", "role": "customer"}, SECRET, algorithm="HS256")
print("合法 token →", verify(good))
