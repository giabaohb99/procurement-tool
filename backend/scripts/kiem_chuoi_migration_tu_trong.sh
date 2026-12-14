#!/bin/sh
# Kiểm chuỗi migration từ DB MySQL TRỐNG (bao-CR-820). Chạy ở máy có Docker, từ bất kỳ thư mục nào:
#
#   sh backend/scripts/kiem_chuoi_migration_tu_trong.sh
#
# Làm gì: dựng một container MySQL 8 tạm riêng (docker run --rm, mạng riêng, không mở cổng ra máy, cùng cờ khởi động
# như service db của docker-compose.yml), chạy `alembic upgrade head` từ DB trống bằng ảnh api, rồi so lược đồ với
# model (scripts/so_luoc_do_voi_model.py) theo tệp nền scripts/chuoi_migration_lech_nen.txt. Xong tự dừng container
# và gỡ mạng tạm. KHÔNG đụng container db dùng chung, KHÔNG nối dev / prod.
#
# Đạt (exit 0) khi chuỗi chạy trọn tới head VÀ không có khác biệt mới ngoài tệp nền. Mất khoảng 5 phút.
# Biến tùy chọn: API_IMAGE (mặc định procurement-tool-api:latest), MYSQL_IMAGE (mặc định mysql:8.0).
# Đọc thêm: doc/tai-lieu-ky-thuat/van-hanh/kiem-chuoi-migration-tu-db-trong.md
set -u

API_IMAGE="${API_IMAGE:-procurement-tool-api:latest}"
MYSQL_IMAGE="${MYSQL_IMAGE:-mysql:8.0}"
DB_CONTAINER="mig-chain-check-$$"
NETWORK="mig-chain-net-$$"
BACKEND_DIR=$(cd "$(dirname "$0")/.." && (pwd -W 2>/dev/null || pwd))
export MSYS_NO_PATHCONV=1

cleanup() {
  docker stop "$DB_CONTAINER" >/dev/null 2>&1
  docker network rm "$NETWORK" >/dev/null 2>&1
}
trap cleanup EXIT INT TERM

docker network create "$NETWORK" >/dev/null || exit 2
docker run -d --rm --name "$DB_CONTAINER" --network "$NETWORK" --memory=1g \
  -e MYSQL_ROOT_PASSWORD=mig_check_root -e MYSQL_DATABASE=mig_check \
  -e MYSQL_USER=app -e MYSQL_PASSWORD=app_password \
  "$MYSQL_IMAGE" --default-authentication-plugin=mysql_native_password \
  --innodb-buffer-pool-size=256M --performance-schema=OFF >/dev/null || exit 2

INNER=$(cat <<'EOF'
ready=0
for i in $(seq 1 90); do
  if python -c "import os, pymysql; pymysql.connect(host=os.environ['DB_HOST'], user='app', password='app_password', database='mig_check').close()" 2>/dev/null; then
    ready=1; break
  fi
  sleep 2
done
[ "$ready" = 1 ] || { echo "KHÔNG ĐẠT: MySQL tạm không lên sau 3 phút"; exit 2; }
echo "== alembic upgrade head từ DB trống"
alembic upgrade head > /tmp/upgrade.log 2>&1 || {
  tail -40 /tmp/upgrade.log
  echo "KHÔNG ĐẠT: alembic upgrade head từ DB trống bị vỡ (xem lỗi phía trên)"
  exit 1
}
grep "Running upgrade" /tmp/upgrade.log | tail -1
echo "== revision hiện tại: $(alembic current 2>/dev/null | tail -1) · head: $(alembic heads 2>/dev/null | tr '\n' ' ')"
echo "== so lược đồ với model"
python scripts/so_luoc_do_voi_model.py --nen scripts/chuoi_migration_lech_nen.txt
EOF
)

docker run --rm --memory=2g --network "$NETWORK" \
  -e DB_HOST="$DB_CONTAINER" -e DB_NAME=mig_check -e DB_USER=app -e DB_PASSWORD=app_password \
  -e PYTHONPATH=/app -e PYTHONDONTWRITEBYTECODE=1 -e APP_ENV=dev -e TZ=UTC \
  -v "$BACKEND_DIR:/app" -w /app "$API_IMAGE" sh -c "$INNER"
