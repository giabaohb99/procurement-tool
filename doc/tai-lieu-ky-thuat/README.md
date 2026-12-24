# 📚 Tài liệu Kỹ thuật — Mini Tool Quản lý Thu Mua

Thư mục gom toàn bộ tài liệu mô tả kỹ thuật của hệ thống.

## Nội dung

| File | Loại | Mô tả |
|---|---|---|
| [quy-trinh-nhanh-va-deploy.md](van-hanh/quy-trinh-nhanh-va-deploy.md) | **Quy trình (BẮT BUỘC)** | **Luật nhánh `main` / `erp-v2` + cách build & deploy prod/dev. Đọc trước mỗi lần đụng `main` hoặc vào VPS.** |
| [gioi-han-tai-nguyen-docker.md](van-hanh/gioi-han-tai-nguyen-docker.md) | **Môi trường (máy local)** | **Chặn Docker ăn hết CPU/RAM làm đơ máy: `.wslconfig` + trần từng container + luật chạy test cho trợ lý AI. Đọc khi máy đơ lúc chạy test, hoặc trước khi định gỡ `mem_limit`.** |
| [local-co-du-lieu-dev.md](van-hanh/local-co-du-lieu-dev.md) | Môi trường (máy local) | bao-CR-810: một lệnh `python scripts/local_dev_data.py` chép DB dev về MySQL local, alembic lên head, tạo hai tài khoản kiểm thử chỉ ở local, bật api với lớp phủ tắt email / Web Push / đồng bộ / bot. Dữ liệu thật: không chép đi đâu |
| [kiem-chuoi-migration-tu-db-trong.md](van-hanh/kiem-chuoi-migration-tu-db-trong.md) | Vận hành | bao-CR-820: kiểm chuỗi migration dựng từ DB MySQL trống bằng một lệnh (MySQL tạm riêng, so lược đồ với model theo tệp nền 189 lệch có sẵn). Chạy khi thêm migration lớn hoặc trước khi dựng máy local mới |
| [chong-treo-prod.md](van-hanh/chong-treo-prod.md) | Vận hành | bao-CR-735: healthcheck từng container, bộ tự chữa (systemd timer khởi động lại container `unhealthy`), canh prod từ VPS 2 báo Telegram. Các bước cài tay trên prod / VPS 2 |
| [bao-cao-bao-mat-tong-hop-2611.md](van-hanh/bao-cao-bao-mat-tong-hop-2611.md) | Báo cáo (người chủ) | Bảo mật tổng hợp 11/2026: đã vá gì theo nhóm, còn mở gì, rủi ro tương lai (dữ liệu lớn, một máy chủ, phụ thuộc ngoài, con người), lộ trình ba tháng. Chi tiết từng lỗ ở [so-ghi-nhan-loi-bao-mat.md](van-hanh/so-ghi-nhan-loi-bao-mat.md) |
| [technical-design.md](kien-truc/technical-design.md) | TDD (tổng quan) | Mục tiêu, phạm vi, kiến trúc, luồng nghiệp vụ, module, phân quyền — mức cao |
| [thiet-ke-ky-thuat-chi-tiet.md](kien-truc/thiet-ke-ky-thuat-chi-tiet.md) | LLD (chi tiết) | Từ điển dữ liệu 39 bảng (cột + kiểu + liên kết) + RBAC chi tiết |
| [so-do-ky-thuat.md](kien-truc/so-do-ky-thuat.md) | Sơ đồ | 9 sơ đồ chuẩn Mermaid: kiến trúc, use-case, luồng, state machine, ERD, sequence |
| [quy-trinh-tai-lieu.md](quy-trinh-tai-lieu.md) | Quy trình | Logic các loại tài liệu (BRD/PRD/TDD/bàn giao) + kiểm soát thay đổi cho team nhỏ |
| [change-log.md](change-log.md) | Change Log / CR | Nhật ký thay đổi + việc còn nợ (N-xxx) + Decision log (D-xxx) + deploy |
| [change-log-bao.md](change-log-bao.md) | Change Log / CR — dải `bao` | Cùng sổ đó, phần `bao-CR-310` trở đi (tách 07/09/2026 để hết xung đột merge). **Tra CR hay cấp số mới đều phải xem CẢ HAI tệp** |
| [tdd-redesign-kho.md](../erp/kho/tai-lieu-ky-thuat/tdd-redesign-kho.md) | TDD (1 phân hệ) | Thiết kế redesign phân hệ Kho — CR-001 (DRAFT, chờ duyệt) |
| [tdd-bao-cao-thuc-hien-ycbg.md](../erp/thu-mua/tai-lieu-ky-thuat/tdd-bao-cao-thuc-hien-ycbg.md) | TDD (1 tính năng) | Khối **Báo cáo thực hiện** trên chi tiết YCBG — 3 bảng con, API, phân quyền tái dùng `survey_request`, phần mở rộng hạn/nhân sự (§3a). Song đôi với tài liệu chức năng [19](../erp/thu-mua/chuc-nang/19-bao-cao-thuc-hien-ycbg.md) |

## Xuất PDF / PNG

Thư mục [`export/`](export/) chứa script + kết quả xuất (PDF, PNG, HTML) và `mermaid.min.js` (render offline).

```bash
# từ thư mục procurement-tool/

# 1) Xuất 1 file .md (kèm sơ đồ nhúng) -> PDF
python doc/tai-lieu-ky-thuat/export/build_doc_pdf.py technical-design.md

# 2) Gộp nhiều file -> 1 PDF đầy đủ (TDD + LLD + sơ đồ)
python doc/tai-lieu-ky-thuat/export/build_doc_pdf.py --out=tai-lieu-ky-thuat-full \
    technical-design.md thiet-ke-ky-thuat-chi-tiet.md so-do-ky-thuat.md

# 3) Xuất từng sơ đồ ra PNG riêng
python doc/tai-lieu-ky-thuat/export/build_diagrams.py
```

**File PDF chính:** `export/tai-lieu-ky-thuat-full.pdf` (TDD + LLD + 11 sơ đồ).

## Nguyên tắc

- Sửa nội dung ở file **`.md`** → chạy lại lệnh trên để ra PDF mới (không sửa tay PDF).
- Sơ đồ dùng **Mermaid** — xem trực tiếp trên GitHub/VS Code, hoặc paste vào mermaid.live.
- Mọi thay đổi cấu trúc/luồng → ghi **Change Request** (khi tạo) + cập nhật tài liệu tương ứng. Dải `bao` ghi ở `change-log-bao.md`, còn lại ghi ở `change-log.md`; **cấp số mới thì grep cả hai** vì dải số dùng chung.
