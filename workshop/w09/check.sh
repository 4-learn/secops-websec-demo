#!/bin/bash
# 前端檔案（任何人都能下載）裡不能有 key
cd "$(dirname "$0")"
if grep -nE 'key-[a-z]+-[0-9]+' app.js; then echo "✗ 前端程式裡有 API key：任何人打開 DevTools 就看得到"; else echo "✓ 前端沒有 key（改由後端代呼叫）"; fi
