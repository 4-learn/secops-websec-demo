# Workshop 10｜只想放行 shopmart.example，用「包含」判斷（取自 pentest-lab homework 題目 4；只壞一個地方）
ALLOWED = "shopmart.example"
def allow(origin):
    return ALLOWED in origin
for o in ["https://shopmart.example", "https://shopmart.example.attacker.test", "https://evil.example"]:
    print(f"{o:<42} → {'放行' if allow(o) else '拒絕'}")
