#!/bin/bash
cd "$(dirname "$0")"; PY=${PY:-python3}
echo "攻擊：$($PY search.py "%' UNION SELECT password FROM users--" 2>&1 | tail -1)"
echo "正常：$($PY search.py Apple 2>&1 | tail -1)"
$PY search.py "%' UNION SELECT password FROM users--" 2>&1 | grep -q Adm1n && echo "✗ 還是被注入" || echo "✓ 擋住了"
