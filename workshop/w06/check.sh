#!/bin/bash
cd "$(dirname "$0")"; PY=${PY:-python3}
h=$($PY -W ignore -c "from fastapi.testclient import TestClient; import login; print(TestClient(login.app).post('/login').headers['set-cookie'])")
echo "Set-Cookie: $h"
echo "$h" | grep -qi httponly && echo "✓ 有 HttpOnly" || echo "✗ 沒有 HttpOnly：XSS 一中，document.cookie 就拿得到 session"
