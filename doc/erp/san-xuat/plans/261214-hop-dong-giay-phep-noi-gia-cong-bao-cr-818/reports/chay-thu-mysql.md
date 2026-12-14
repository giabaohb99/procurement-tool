# bao-CR-818: chạy thử trên MySQL (bước 9 của plan)

| Mục | Nội dung |
|---|---|
| Ngày | 14/12/2026 |
| Người chạy | Agent 5 (theo yêu cầu của Agent 1) |
| Mã | erp-v2 `f5262f8c6` |
| DB | Container MySQL tạm riêng `mysql:8.0` (8.0.46), `docker run --rm`, không mở cổng ra máy, nối mạng `procurement-tool_default`; schema `c818_thu`; collation máy chủ `utf8mb4_0900_ai_ci` và `sql_mode` giống DB local dùng chung. Không đụng container `db` dùng chung |
| Kết quả | **Đạt**: migration lùi và nâng sạch, lược đồ khớp model, 15/15 điểm gọi đường đạt, màn hạn chạy số câu SQL cố định |
| Dọn | Đã `docker stop` (container `--rm` tự xóa cùng ổ dữ liệu ẩn danh). Script chạy và tệp tải lên nằm ở `D:/tmp/c818_mysql`, ngoài repo |

## 1. Migration

| Bước | Kết quả |
|---|---|
| Chạy chuỗi migration từ DB trống | Vỡ ở migration cũ `571ffb3c33ab` (cột `avatar` chưa có ở `tab_user`), không thuộc CR này. Dự án không dựng DB mới bằng chuỗi migration: `start.prod.sh` dùng `create_all` rồi `stamp head`. Ca này làm theo đúng cách đó |
| `create_all` + `stamp head` | `gopfv821 (head) (mergepoint)` |
| `alembic downgrade procgc818` rồi `alembic downgrade procgc818-1` | Về `stock820`; `tab_supplier_license` mất, ba cột `is_processing`, `is_renewing`, `renewal_note` ở `tab_contract` mất |
| `alembic upgrade head` | Về `gopfv821`; bảng và ba cột có lại, ba chỉ mục `ix_supplier_license_supplier`, `ix_supplier_license_valid_to`, `ux_supplier_license_replaces` |
| So lược đồ sau khi nâng với model (`compare_metadata`, có so kiểu cột) | 0 khác biệt trên toàn DB |

## 2. Dữ liệu

- `python -m app.seed` (bộ seed local đầy đủ) chạy được trên DB tạm.
- `seed_demo_processor_docs.py ... --db c818_thu --apply`: tạo 4 nơi gia công, 7 hợp đồng, 8 giấy phép. Chạy lần hai: tạo 0, không trùng.
- Người dùng giả *Người Sản xuất*: hai vai trò seed `stock_coordinator` + `processing_contract_owner`, gắn nhân sự công ty 1 (phạm vi *công ty* cần nhân sự có pháp nhân).

## 3. Gọi các đường chính

Gọi trong tiến trình bằng `TestClient` với DB thật (chỉ thay bước xác thực); việc nền nhập Excel chạy đồng bộ thay Celery.

| # | Đường | Kết quả |
|---|---|---|
| 1 | `GET /api/contracts?expiry=...` (tài khoản quản trị) | valid: DEMOHD01, 05, 07; expiring_soon: DEMOHD02, 06; expired: DEMOHD03, 04 (04 đang gia hạn); renewing: DEMOHD04; no_end: trống |
| 2 | `GET /api/contracts?is_processing=true` | Đạt: chỉ ra 7 hợp đồng gia công |
| 3 | `GET /api/contracts` (Người Sản xuất) | Đạt: 6 dòng, đều công ty 1, không thấy DEMOHD07 (công ty thứ hai) |
| 4 | `PATCH /api/contracts/{id}/processing-flags` đánh dấu đang gia hạn kèm ghi chú | Đạt |
| 5 | Như trên, gửi lại đúng ngày hết hạn cũ | Đạt: giữ cờ đang gia hạn |
| 6 | Như trên, ngày hết hạn mới | Đạt: bỏ cờ và ghi chú |
| 7 | Như trên, ngày trước ngày bắt đầu | Đạt: 422 *Ngày hết hạn phải sau ngày bắt đầu hợp đồng (28/05/2026)* |
| 8 | Như trên, hợp đồng công ty khác | Đạt: 404 |
| 9 | `POST /api/suppliers/{sid}/processing-contracts/mark` | Đạt: đánh dấu 1 hợp đồng Thu mua của nơi gia công |
| 10 | `GET /api/processor-documents/due` (Người Sản xuất) | Đạt: 9 dòng cần chú ý (sắp hết 4, thiếu ngày 1, đang gia hạn 2, hết hạn 2); lọc từng tình trạng ra đúng số |
| 11 | Nhập Excel đối tượng 7, chạy thử (một dòng mới, một mã đã có đổi ngày, một dòng trùng mã) | Đạt: tạo 1, đánh dấu 1, lỗi 1 *Mã hợp đồng DEMOHD80 trùng dòng 2 trong tệp*; không ghi gì |
| 12 | `POST /api/imports/{id}/commit` | Đạt: tạo hợp đồng gia công mới, đổi ngày hết hạn hợp đồng đã có |
| 13 | Nhật ký thao tác theo lô | Đạt: 2 dòng *Nhập Excel lô #N: ...* |
| 14 | `POST /api/imports/{id}/revert` | Đạt: xóa mềm dòng mới, trả ngày hết hạn cũ |

## 4. Số câu SQL của màn hạn

Đếm mọi câu đi qua engine trong một lượt `GET /api/processor-documents/due`.

| Số hợp đồng gia công | Quản trị, trang 50 | Người Sản xuất, trang 50 | Quản trị, trang 200 |
|---|---|---|---|
| 8 | 7 | 7 | 7 |
| 200 | 7 | 7 | 7 |

Số câu không đổi theo số hợp đồng (không có truy vấn theo từng dòng).

## 5. Ghi chú

- Lần chạy đầu của script hỏng hai điểm vì chính phiên đọc của script giữ ảnh chụp cũ (MySQL REPEATABLE READ), không phải lỗi mã: script kết thúc giao dịch sau mỗi lời gọi rồi chạy lại trên DB dựng mới, cả 15 điểm đạt.
- Chuỗi migration từ DB trống vỡ ở migration cũ `571ffb3c33ab` là nợ có sẵn của dự án, ngoài CR này; không ảnh hưởng dev, prod (DB đã có, chỉ `upgrade head`).
