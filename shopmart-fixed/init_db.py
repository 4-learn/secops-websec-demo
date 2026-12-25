"""建立 Box1 的 SQLite 資料庫並塞種子資料。

users 表裡 webadmin 那組帳密，故意 = Box1 的 Linux 帳密 ——
攻方 dump 出來就能直接 SSH 進來（這是攻擊鏈的縫合點）。
密碼用明碼存，本身也是一個「不該這樣做」的示範。
"""
import os
import sqlite3

con = sqlite3.connect(os.environ.get("SHOP_DB", "shop.db"))
c = con.cursor()
c.execute("DROP TABLE IF EXISTS products")
c.execute("DROP TABLE IF EXISTS users")
c.execute("DROP TABLE IF EXISTS feedback")
c.execute("CREATE TABLE products (id INTEGER PRIMARY KEY, name TEXT, price INTEGER)")
c.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, username TEXT, password TEXT, role TEXT)")
c.execute("CREATE TABLE feedback (id INTEGER PRIMARY KEY, msg TEXT)")
c.execute("INSERT INTO feedback (msg) VALUES ('很好用的商品查詢系統！')")
c.executemany(
    "INSERT INTO products (name, price) VALUES (?, ?)",
    [("Apple", 30), ("Banana", 10), ("Cherry", 90), ("Durian", 250)],
)
c.executemany(
    "INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
    [
        ("admin", "Adm1n!ShopMart", "admin"),
        # ↓ 這組 = Box1 的 Linux 帳密，dump 出來可直接 SSH
        ("webadmin", "S3cr3tP@ssw0rd!", "ops"),
        ("alice", "alice123", "customer"),
    ],
)
con.commit()
con.close()
print("[init_db] seeded products + users")
