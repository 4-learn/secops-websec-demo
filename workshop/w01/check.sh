#!/bin/bash
# Workshop 01｜把 6 個事件對到 OWASP Top 10（2021）。answer.txt 每行「編號 類別 …」，錯了 1 題
cd "$(dirname "$0")"; want=(A03 A07 A01 A03 A06 A02); ok=0
while read -r n a _; do [ "$a" = "${want[$((n-1))]}" ] && ok=$((ok+1)) || echo "✗ 第 $n 題（你寫 $a）"; done < answer.txt
echo "$ok / 6 答對"
