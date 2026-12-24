#!/bin/bash
# Gọi API sửa ảnh kiểu OpenAI (images/edits) với ảnh tham chiếu.
#   GEN_API_URL=... GEN_MODEL=... GEN_TOKEN_FILE=... [SIZE=1024x1024] gen_image.sh <out.png> <prompt.txt> <ref1> [ref2 ...]
set -eu
: "${GEN_API_URL:?Cần GEN_API_URL, dạng https://.../v1/images/edits}"
: "${GEN_MODEL:?Cần GEN_MODEL}"
: "${GEN_TOKEN_FILE:?Cần GEN_TOKEN_FILE, đường dẫn file chứa key}"
[ $# -ge 3 ] || { echo "Cách dùng: gen_image.sh <out.png> <prompt.txt> <ref1> [ref2 ...]" >&2; exit 2; }
OUT=$1; PROMPT=$2; shift 2
ARGS=()
for f in "$@"; do [ -f "$f" ] || { echo "Không thấy ref: $f" >&2; exit 2; }; ARGS+=(-F "image[]=@\"$f\""); done
RESP=$(mktemp)
trap 'unlink "$RESP"' EXIT
# header đọc từ stdin để key không hiện trong danh sách tiến trình
printf 'Authorization: Bearer %s\n' "$(tr -d '[:space:]' < "$GEN_TOKEN_FILE")" |
  curl -sS --max-time 900 "$GEN_API_URL" -H @- \
    --form-string "model=$GEN_MODEL" --form-string "size=${SIZE:-1024x1024}" --form-string n=1 \
    --form-string "prompt=$(cat "$PROMPT")" "${ARGS[@]}" -o "$RESP" -w 'http %{http_code}\n'
python3 -I - "$RESP" "$OUT" <<'PY'
import base64, json, sys
try:
    item = json.load(open(sys.argv[1], encoding="utf-8"))["data"][0]
except Exception:
    print(open(sys.argv[1], encoding="utf-8", errors="replace").read()[:800])
    sys.exit(1)
if not item.get("b64_json"):
    print("API trả về link, tự tải:", item.get("url"))
    sys.exit(1)
open(sys.argv[2], "wb").write(base64.b64decode(item["b64_json"]))
print("Đã lưu", sys.argv[2])
PY
