#!/usr/bin/env bash
# Mở Asset Split (server riêng 127.0.0.1:8782), Ctrl+C để tắt. Thêm --lan cho máy khác cùng mạng.
cd "$(dirname "$0")/../.."
PY=.venv/bin/python; [ -x "$PY" ] || PY="$HOME/.venvs/ai_anim/bin/python"
[ -x "$PY" ] || { echo "Chưa có python (.venv): chạy  bash tools/setup.sh  trước"; exit 1; }
(command -v xdg-open >/dev/null && (sleep 1.5; xdg-open http://127.0.0.1:8782/asset >/dev/null 2>&1) &)
exec "$PY" -I tools/asset_split/server.py "$@"
