#!/bin/bash
# Workshop 02｜確認你打的是「修補版」：應該要回 {"results": …} 而且沒有 query 欄位（只壞一個地方）
TARGET=http://localhost:8100
r=$(curl -s "$TARGET/search?name=Apple"); echo "$r"
echo "$r" | grep -q '"query"' && echo "✗ 這是漏洞版（回應裡有 query）" || echo "✓ 這是修補版"
