#!/usr/bin/env python3
"""Đưa thư mục out/ (bản dựng tĩnh) lên hosting qua FTPS. Chạy bằng: npm run deploy  (thử không tải: npm run deploy:dry).
Cấu hình đọc từ biến môi trường hoặc tệp .env.deploy (đã .gitignore, xem .env.deploy.example). Không bao giờ ghi mật khẩu vào repo.
shortcut: không xóa tệp cũ trên máy chủ và bỏ qua tệp trong _next/static nếu đã có cùng kích thước; dọn tệp thừa thì xóa tay trong File Manager.
"""
import ftplib, os, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
DRY = "--dry-run" in sys.argv

env_file = ROOT / ".env.deploy"
if env_file.exists():
    for line in env_file.read_text().splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))

if not (OUT / "index.html").exists():
    sys.exit("Thiếu out/index.html. Chạy: STATIC_EXPORT=1 npm run build (npm run deploy đã làm bước này).")

files = sorted(p for p in OUT.rglob("*") if p.is_file())
total = sum(p.stat().st_size for p in files)
print(f"{len(files)} tệp, {total / 1e6:.1f} MB trong out/")
if DRY:
    print("Chế độ thử (--dry-run): không kết nối, không tải gì.")
    sys.exit(0)

missing = [k for k in ("DEPLOY_HOST", "DEPLOY_USER", "DEPLOY_PASS") if not os.environ.get(k)]
if missing:
    sys.exit(f"Thiếu {', '.join(missing)}. Tạo tệp .env.deploy từ .env.deploy.example.")

host, user, pw = os.environ["DEPLOY_HOST"], os.environ["DEPLOY_USER"], os.environ["DEPLOY_PASS"]
port = int(os.environ.get("DEPLOY_PORT", "21"))
remote_root = os.environ.get("DEPLOY_DIR", "public_html")

ftp = ftplib.FTP_TLS()
ftp.connect(host, port, timeout=30)
ftp.login(user, pw)
ftp.prot_p()  # mã hóa cả kênh dữ liệu
ftp.cwd(remote_root)  # báo lỗi nếu thư mục đích không tồn tại, không tự tạo
print(f"Đã kết nối {host}, thư mục đích: {remote_root}")


def ensure_dir(rel: str):
    ftp.cwd("/")
    ftp.cwd(remote_root)
    for part in [x for x in rel.split("/") if x]:
        try:
            ftp.cwd(part)
        except ftplib.error_perm:
            ftp.mkd(part)
            ftp.cwd(part)


up = skipped = 0
for p in files:
    rel = p.relative_to(OUT).as_posix()
    d, name = (rel.rsplit("/", 1) + [""])[:2] if "/" in rel else ("", rel)
    ensure_dir(d)
    size = p.stat().st_size
    if rel.startswith("_next/static/"):
        try:
            if ftp.size(name) == size:
                skipped += 1
                continue
        except ftplib.all_errors:
            pass
    with p.open("rb") as fh:
        ftp.storbinary(f"STOR {name}", fh)
    up += 1
ftp.quit()
print(f"Xong: tải {up} tệp, bỏ qua {skipped} tệp không đổi.")
