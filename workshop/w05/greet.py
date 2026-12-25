# Workshop 05｜開發者只把 <script> 拿掉。換一個不用 <script> 的 payload 就過了（只壞一個地方：修補方法）
import sys
def greet(name):
    name = name.replace("<script>", "").replace("</script>", "")
    return f"<h1>Hello, {name}!</h1>"
print(greet(sys.argv[1]))
