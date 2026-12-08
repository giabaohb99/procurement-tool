"""Máy chủ cập nhật của app nhân viên trên ERP — thay `app_update_service` + `app_install_service` của webvpn.

CI (`dego-ketoan/.github/workflows/release.yml`) đẩy bản build lên `{RELEASE_UPLOAD_URL}/app-updates` (exe tự cập nhật)
và `/app-install` (bộ cài đầy đủ) kèm header `X-Release-Token`. Ngày `apivpn` trỏ về ERP thì CI đẩy thẳng vào đây,
không phải sửa gì. Tệp nằm trên R2 (api ERP không có ổ đĩa giữ qua các lần dựng lại), thư mục `{môi trường}/vpn-app/`.
"""
import hashlib
import hmac
import io
import json
import logging

from app.core import app_settings, storage

from .errors import VpnAppError

logger = logging.getLogger("app.vpn_app")

UPDATE = "update"     # exe app tự thay mình
INSTALLER = "installer"   # bộ cài lần đầu (kèm NetBird)
_PREFIX = {UPDATE: "DegoKetoan-", INSTALLER: "DegoKetoanSetup-"}
_MANIFEST = {UPDATE: "latest.json", INSTALLER: "installer-latest.json"}


def _folder() -> str:
    return f"{storage.env_prefix()}/vpn-app"


def binary_key(kind: str, version: str) -> str:
    return f"{_folder()}/{_PREFIX[kind]}{version}.exe"


def file_name(kind: str, version: str) -> str:
    return f"{_PREFIX[kind]}{version}.exe"


def version_tuple(version: str) -> tuple[int, int, int]:
    """`v1.4.2-beta` → (1, 4, 2); phần không đọc được tính là 0 — y webvpn."""
    cleaned = (version or "").strip().lstrip("v")
    for sep in ("-", "+"):
        cleaned = cleaned.split(sep, 1)[0]
    numbers = [0, 0, 0]
    for i, part in enumerate(cleaned.split(".")[:3]):
        try:
            numbers[i] = int(part.strip())
        except ValueError:
            numbers[i] = 0
    return numbers[0], numbers[1], numbers[2]


def read_manifest(kind: str) -> dict | None:
    try:
        return json.loads(storage.download_bytes(f"{_folder()}/{_MANIFEST[kind]}").decode("utf-8"))
    except Exception:  # noqa: BLE001 — chưa phát hành bản nào / đọc hỏng đều coi như chưa có
        return None


def latest_update(current: str) -> dict | None:
    """Manifest bản mới nếu bản đã phát hành MỚI HƠN `current`, không thì None (app đang mới nhất → 204)."""
    manifest = read_manifest(UPDATE)
    if not manifest:
        return None
    latest = str(manifest.get("version") or "")
    if not latest or version_tuple(latest) <= version_tuple(current):
        return None
    return {"version": latest, "notes": str(manifest.get("notes") or ""), "sha256": str(manifest.get("sha256") or "")}


def download_url(kind: str, version: str) -> str:
    """Link R2 có hạn 1 giờ (app tải exe vài chục MB, có khi lâu)."""
    return storage.presigned_url(binary_key(kind, version), expires=3600, download_name=file_name(kind, version))


def ensure_release_token(token: str) -> None:
    """Gọi TRƯỚC khi đọc tệp tải lên: lời gọi không khóa không được kéo cả trăm MB vào bộ nhớ api rồi mới bị từ chối."""
    expected = str(app_settings.get("vpn_app_release_token") or "")
    if not expected or not hmac.compare_digest(token or "", expected):
        raise VpnAppError(403, "forbidden", "Invalid release upload token")


def publish(kind: str, token: str, version: str, sha256: str, notes: str, data: bytes) -> dict:
    """Lưu bản build CI gửi lên. Khóa phát hành trống = TẮT phát hành (không bao giờ chấp nhận rỗng-khớp-rỗng)."""
    ensure_release_token(token)
    actual = hashlib.sha256(data).hexdigest()
    if actual.lower() != (sha256 or "").lower():
        raise VpnAppError(400, "bad_request", "Checksum mismatch for uploaded binary")
    storage.upload_fileobj(io.BytesIO(data), binary_key(kind, version), "application/octet-stream")
    manifest = {"version": version, "notes": notes, "sha256": actual}
    storage.upload_fileobj(io.BytesIO(json.dumps(manifest, ensure_ascii=False).encode("utf-8")),
                           f"{_folder()}/{_MANIFEST[kind]}", "application/json")
    logger.info("vpn_app: phát hành %s bản %s (%s byte)", kind, version, len(data))
    return {"version": version, "sha256": actual, "size": len(data)}
