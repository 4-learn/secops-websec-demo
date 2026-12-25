#!/bin/bash
# Workshop 11｜CI 這一步「有找到問題」卻是綠燈（只壞一個地方）
cd "$(dirname "$0")/../.."
SEMGREP=${SEMGREP:-semgrep}
$SEMGREP scan --config rules/websec.yml --metrics=off --quiet shopmart >/dev/null 2>&1
echo "exit code = $?（0＝綠燈）"
