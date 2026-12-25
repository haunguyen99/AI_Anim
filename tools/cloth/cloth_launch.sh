#!/usr/bin/env bash
# Mở một cửa sổ Frolvy MỚI trên cổng riêng, kèm file. Dùng: tools/cloth/cloth_launch.sh <cổng> "<file .fv>"
# Đóng đúng cửa sổ của mình: tools/cloth/cloth_launch.sh kill <cổng>
set -e
if [ "$1" = kill ]; then
  for p in /proc/[0-9]*; do [ -r $p/environ ] || continue;
    if { tr "\0" "\n" < $p/environ 2>/dev/null || true; } | grep -qx "DCC_MCP_PORT=$2"; then kill -9 "${p#/proc/}" 2>/dev/null || true; fi
  done; exit 0
fi
if [ "$1" = right ]; then   # đưa cửa sổ Frolvy của cổng này sang MÀN PHẢI (DP-0, x >= 2560); màn trái là chỗ bố làm việc
  for _ in $(seq 1 15); do
    id=$(wmctrl -l | grep -F "[MCP $2]" | awk '{print $1}' | head -1)
    if [ -n "$id" ]; then wmctrl -i -r "$id" -b remove,maximized_vert,maximized_horz 2>/dev/null; wmctrl -i -r "$id" -e 0,2640,100,1700,1200; exit 0; fi
    sleep 1
  done; exit 0
fi
port="$1"; f="$2"
# nếu cổng đang có cửa sổ (của chính mình hoặc phiên khác) thì dừng, không đụng
if ss -ltn 2>/dev/null | grep -q "127.0.0.1:$port "; then echo "cổng $port đang bận"; exit 3; fi
for try in 1 2 3; do
  DCC_MCP_PORT="$port" nohup "$HOME/Applications/Frolvy.AppImage" --no-sandbox "$f" >"/tmp/frolvy_$port.log" 2>&1 &
  for _ in $(seq 1 30); do
    sleep 1
    if ss -ltn 2>/dev/null | grep -q "127.0.0.1:$port "; then sleep 2; "$(dirname "$0")/cloth_launch.sh" right "$port" >/dev/null 2>&1 || true; echo "cổng $port sẵn sàng"; exit 0; fi
  done
  tools_kill=1; "$0" kill "$port" 2>/dev/null || true; sleep 2
done
echo "cổng $port không lên"; exit 1
