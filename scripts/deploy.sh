#!/usr/bin/env bash
# Dựng bản tĩnh rồi đẩy lên cPanel bằng API: npm run deploy   (thêm -- --build-only để chỉ đóng gói, không kết nối)
# Cấu hình trong .env.deploy (đã .gitignore): CPANEL_HOST, CPANEL_USER, CPANEL_TOKEN. Xem .env.deploy.example.
set -euo pipefail
cd "$(dirname "$0")/.."

STATIC_EXPORT=1 npm run build

tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
(cd out && zip -qr "$tmp/site.zip" .)
ls -lh "$tmp/site.zip"
[[ ${1:-} == --build-only ]] && exit 0

[[ -f .env.deploy ]] || { echo "Thiếu .env.deploy (CPANEL_HOST, CPANEL_USER, CPANEL_TOKEN)"; exit 1; }
source .env.deploy
url="${CPANEL_BASE:-https://$CPANEL_HOST:2083}"
home="/home/$CPANEL_USER"
web="$home/${DEPLOY_DIR:-public_html}"
stage="$home/tmp" # zip tạm nằm ngoài thư mục web để không bị tải về công khai
# token đi qua file cấu hình để không lộ trong danh sách tiến trình
api() { curl -fsS -K <(printf 'header = "Authorization: cpanel %s:%s"\n' "$CPANEL_USER" "$CPANEL_TOKEN") "$@"; }
fileop() { # <op> <nguồn> [đích]
  api "$url/json-api/cpanel" \
    -d cpanel_jsonapi_apiversion=2 -d cpanel_jsonapi_module=Fileman -d cpanel_jsonapi_func=fileop \
    -d "op=$1" --data-urlencode "sourcefiles=$2" ${3:+--data-urlencode "destfiles=$3"} \
    | jq -e '.cpanelresult.data[0].result == 1' >/dev/null
}

echo "Upload..."
api -F "dir=$stage" -F overwrite=1 -F "file-1=@$tmp/site.zip" "$url/execute/Fileman/upload_files" | jq -e '.status == 1' >/dev/null \
  || { echo "Upload lỗi"; exit 1; }
echo "Giải nén vào $web ..."
fileop extract "$stage/site.zip" "$web" || { echo "Giải nén lỗi"; exit 1; }
fileop unlink "$stage/site.zip" || echo "Cảnh báo: chưa xóa được $stage/site.zip"
echo "Xong. Kiểm tra: ${DEPLOY_URL:-https://tondev.top}"
