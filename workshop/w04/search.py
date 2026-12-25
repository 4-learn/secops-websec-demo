# Workshop 04｜「我改成參數化了」——真的嗎？（只壞一個地方）
import sqlite3, sys
con = sqlite3.connect(":memory:")
con.execute("CREATE TABLE products (name TEXT)"); con.executemany("INSERT INTO products VALUES (?)", [("Apple",), ("Banana",)])
con.execute("CREATE TABLE users (username TEXT, password TEXT)"); con.execute("INSERT INTO users VALUES ('admin', 'Adm1n!')")
name = sys.argv[1]
rows = con.execute(f"SELECT name FROM products WHERE name LIKE '%{name}%'", ()).fetchall()
print(rows)
