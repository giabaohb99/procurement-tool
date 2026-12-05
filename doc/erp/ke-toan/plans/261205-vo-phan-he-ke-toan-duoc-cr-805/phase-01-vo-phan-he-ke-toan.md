# P1: Vỏ phân hệ Kế toán + cụm menu Phân quyền kết nối

| | |
|---|---|
| Bản | 1.0 |
| Ngày | 05/12/2026 |
| Trạng thái | **Xong** 05/12/2026 |
| Ưu tiên | Cao |
| Kế hoạch | [plan.md](plan.md) |

## Mục tiêu

Màn chọn phân hệ có thẻ **Kế toán**. Mở vào thấy thanh bên có Tổng quan và cụm **Phân quyền kết nối** (4 mục), mỗi
mục mở được một trang trống nói rõ "đang dựng". Chưa có bảng, chưa có API, chưa gọi NetBird.

## Bốn khóa quyền mới (dùng luôn cho P2 đến P4)

| Khóa | Nhãn | Hành động sẽ dùng | Ghi chú |
|---|---|---|---|
| `vpn_access` | Quyền kết nối máy chủ kế toán | read, write, approve | `approve` = cấp ngoài phạm vi (thay `access:grant_out_of_scope`) |
| `vpn_server` | Máy chủ kế toán | read, create, write, delete | thay `server:read` / `server:manage` |
| `vpn_device` | Thiết bị VPN | read, write, delete | |
| `vpn_session` | Phiên kết nối VPN | read, delete | `delete` = ngắt phiên (thay `session:kill`) |

Ở P1, phạm vi của cả bốn khóa khai **`PUBLIC` tạm thời**, kèm chú thích "đổi sang cột thật ở P2" (tiền lệ: `doc_folder`
trong `scoping.py`). Lý do: chưa có bảng để lọc, và `PUBLIC` thì không phải khai `ENTITY_MODEL_PATHS`.

## Cụm menu

```text
Kế toán  (/accounting, icon Calculator)
├── Tổng quan                 /accounting                  entities: 4 khóa VPN
└── [Phân quyền kết nối]      (group)
    ├── Quyền kết nối         /accounting/vpn-access       vpn_access
    ├── Máy chủ kế toán       /accounting/vpn-servers      vpn_server
    ├── Thiết bị              /accounting/vpn-devices      vpn_device
    └── Phiên kết nối         /accounting/vpn-sessions     vpn_session
```

Không có mục Vai trò / Nhân sự / Phòng ban / Công ty: các việc đó làm ở Quản trị và Nhân sự.

## Tệp phải sửa

**Backend**
- `backend/app/core/permissions.py`: thêm 4 khóa vào `ENTITIES` + `ENTITY_LABELS`.
- `backend/app/core/scoping.py`: 4 dòng `PUBLIC` tạm thời, có chú thích.
- `backend/app/seed.py`: thêm 4 khóa vào `_SYS_ENTITIES`. Chưa thêm vai trò mới (để P3).
- `test/backend/test_pham_vi_khai_du_b07.py`: tăng số khóa 88 → 92, thêm dòng lịch sử vào docstring.

**Giao diện v2**
- `frontend-v2/src/core/authorization/permission-types.ts`: thêm 4 khóa vào `ENTITIES`.
- `frontend-v2/src/modules/system/config/permission-groups.ts`: nhóm mới `{ id: 'accounting', title: 'Kế toán', entities: [...] }`.
- `frontend-v2/src/shared/constants/app-routes.ts`: khối `accounting` (root + 4 đường).
- `frontend-v2/src/shared/notifications/notification-link.ts`: thêm `/accounting` vào `V2_PREFIXES`.
- `frontend-v2/src/app/router/module-registry.ts`: thêm `accountingModule` ngay sau `financeModule`.

**Tạo mới**
- `frontend-v2/src/modules/accounting/routes.tsx` (+ `routes.test.ts`).
- `frontend-v2/src/modules/accounting/pages/accounting-dashboard-page.tsx`: giới thiệu phân hệ + 4 thẻ dẫn vào các mục.
- `frontend-v2/src/modules/accounting/pages/vpn-placeholder-page.tsx`: một trang dùng chung cho 4 mục, nhận tiêu đề và mô
  tả qua route. Nói rõ: dữ liệu thật vẫn ở dego-ketoan.
- Bốn tệp bắt buộc của phân hệ (luật `chung-tai-lieu.md`), chép từ khuôn ở `doc/tai-lieu-ky-thuat/quy-dinh/mau/`,
  trạng thái *Nháp*: `doc/erp/ke-toan/README.md`, `chuc-nang/01-yeu-cau-chuc-nang.md` (CN-KT-01..04 ở trạng thái *chưa*),
  `chuc-nang/02-yeu-cau-phi-chuc-nang.md`, `tai-lieu-ky-thuat/api.md` (chưa có đường API nào).

## Các bước

1. Giữ chỗ CR ở `doc/tai-lieu-ky-thuat/change-log.md` rồi đẩy ngay (dải số dùng chung cả đội).
2. Sửa backend: khóa quyền, phạm vi, `_SYS_ENTITIES`, số đếm của bài kiểm B-07.
3. Sửa sổ quyền phía giao diện, `app-routes`, `notification-link`.
4. Tạo thư mục `modules/accounting/` với routes và hai trang, rồi đăng ký vào `module-registry.ts`.
5. Viết bốn tệp tài liệu bắt buộc của `doc/erp/ke-toan/`.
6. Chạy các cổng kiểm (mục dưới).
7. Ghi mục nhật ký task, commit đúng tệp (`git add` từng tệp), merge `origin/erp-v2` trước khi đẩy.

## Cổng kiểm

```bash
docker compose exec -T api python -m pytest test/backend/test_pham_vi_khai_du_b07.py test/backend/test_dong_bo_giao_dien_v2.py -q --timeout=120
docker compose exec -T erp npm run typecheck   # máy này hay OOM trong container → chạy tsc trên host
docker compose exec -T erp npm run lint
docker compose exec -T erp npx vitest run src/modules/accounting src/app/router src/shared/constants src/shared/notifications
KIEM_TAI_LIEU_ROOT=$PWD python backend/scripts/kiem_tai_lieu.py
```

## Xong khi

- [x] Admin thấy thẻ Kế toán, vào được cả 5 trang.
- [x] Người không có khóa VPN nào thì không thấy thẻ (hoặc thấy nhưng thanh bên trống, theo luật ẩn sẵn có).
- [x] Màn Phân quyền tài khoản có nhóm "Kế toán" với 4 khóa, tick được.
- [x] Quản lý thu mua KHÔNG tự có 4 khóa mới.
- [x] Mọi cổng kiểm xanh (trừ 4 bài bot biên bản họp đỏ sẵn, một lỗi tsc ở tệp chưa vào git của người khác).

## Rủi ro

- Prod: `seed_prod` không tự tick quyền → khi lên prod phải tick tay cho admin / kế toán trưởng, ghi vào change-log.
- Bài kiểm `module-registry.test.ts` cấm mục menu nghiệp vụ không có khóa quyền: cả 4 mục đều phải có `entity`.
