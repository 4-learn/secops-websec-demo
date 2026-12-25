#!/bin/bash
cd "$(dirname "$0")"; PY=${PY:-python3}
for p in '<script>alert(1)</script>' '<img src=x onerror=alert(1)>' '<svg onload=alert(1)>' 'Alice'; do echo "$p → $($PY greet.py "$p")"; done
$PY greet.py '<img src=x onerror=alert(1)>' | grep -q '<img' && echo "✗ 還是能插入 HTML" || echo "✓ 全部被轉義"
