# Phase 08 — Kiểm thử và tài liệu

**Ưu tiên:** trung bình · **Trạng thái:** ☐ · **Phụ thuộc:** 01–07

## Kiểm thử
**Backend** (chỉ các tệp mới/đụng tới):
```bash
docker compose exec -T api python -m pytest \
  test/backend/test_van_ban_xem_truoc_nguoi_duyet.py \
  test/backend/test_van_ban_thu_muc.py test/backend/test_van_ban_thu_muc_gan.py \
  test/backend/test_van_ban_thu_muc_quyen.py test/backend/test_van_ban_tim_toan_van.py \
  test/backend/test_pham_vi_khai_du_b07.py -q
```
Trọng tâm (tìm chỗ lủng, không tìm cách cho xanh):
- Xem trước người duyệt == người được giao thật sau khi gửi.
- Cây: vòng dài, sâu 7, chuyển nhánh + path nhất quán sau chuỗi thao tác, không mồ côi, đúng một thư mục chính, migration nạp dữ liệu cũ.
- **Thấy một phần** — dựng sẵn: thư mục F có 5 văn bản, người dùng U đọc được 2 (1 mật, 1 ACL cấm U, 1 phòng khác). Khẳng định: cây/`total` ra 2; bảng + tìm + CSV chỉ 2 dòng, không lọt tiêu đề 3 cái kia; gửi id cả 5 để gỡ/chuyển → chỉ 2 chạy, 3 cái vào `denied` với **cùng một** lý do chung; xóa F bị chặn, câu báo không có số; chuyển F đem theo đủ 5; văn bản nằm ở F và thư mục riêng tư G → U chỉ thấy F trong `folders`; văn bản có 5 tệp mà 3 tệp trả 403 → tab Tệp không vỡ.
- Quyền: tên thư mục nhánh pháp nhân khác không lọt qua bất kỳ đường nào (`/tree`, `/search`, `/{id}`, `folder_id` của `/api/documents`, `folders` trong serializer); cấm ở cha chặn con; quyền thư mục không mở văn bản mật.
- Tìm: văn bản mật không lọt; tệp hết hạn không lọt đoạn trích; toán tử FULLTEXT lạ không nổ 500.
- Độ dài chuỗi ở tầng schema; số truy vấn cố định của `/tree` và `/search`.

**Frontend**:
```bash
docker compose exec -T erp npm run typecheck
docker compose exec -T erp npm run lint
docker compose exec -T erp npx vitest run src/modules/document src/shared/tree
```

**Bấm tay** (localhost:8083, ít nhất 2 tài khoản khác pháp nhân): 4 luồng người dùng + phân quyền thư mục + tìm «quyet dinh» trong nội dung/tệp + **8 kịch bản «Tạo, không soạn thảo» / xem tệp ở phase 09**; bẫy CR-317 (bấm đúp, Enter trong ô con, nút trong form); màn hẹp bằng `emulate`.

**E2E Playwright** (`test/e2e/`, chạy trên máy host): thêm một bài cho luồng chính của phase 09 — tạo văn bản 3 tệp bằng «Tạo, không soạn thảo» → danh sách → xem tệp → đổi tệp qua cây → Back.

**Trước deploy**: đếm văn bản `company_id=0` trên bản sao prod (ảnh hưởng migration phase 03); chạy `reindex_documents --all`; `SEED_FORCE_SYNC` hay tick tay quyền `doc_folder` (D-018).

## Tài liệu
- `doc/tai-lieu-ky-thuat/change-log.md`: CR cho từng phần; **ghi rõ đè quyết định 25/08 (CR-175)** về bảng văn bản trong sổ.
- `doc/tai-lieu-ky-thuat/nhat-ky-task.md`: theo luật viết mô tả (câu tiếng Việt, `Mã nguồn:` ở dòng cuối).
- Tài liệu chức năng + HDSD phân hệ Văn bản (bộ seed ở commit `f0e1483d`): thêm *Thư mục văn bản*, *Phân quyền thư mục*, *Tìm toàn văn*, *Người duyệt dự kiến*.
- `CLAUDE.md`: khối ⚠️ ngắn: `path`/bảng nối chỉ service ghi · quyền thư mục không mở quyền văn bản · chỉ mục toàn văn là dữ liệu dẫn xuất + script dựng lại · entity `doc_folder` (ENTITIES +1).

## Todo
- [ ] Test backend xanh
- [ ] Ba cổng frontend xanh
- [ ] Bấm tay đủ luồng
- [ ] Chuẩn bị deploy (đếm dữ liệu, reindex, quyền)
- [ ] change-log + nhật ký task + HDSD + CLAUDE.md
- [ ] code-reviewer rà
