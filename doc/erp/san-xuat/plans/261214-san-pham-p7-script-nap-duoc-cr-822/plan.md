---
title: "P7 phần Sản phẩm: script nạp dữ liệu thật"
description: "Nạp mã, tính chất, pháp lý (P7a), định mức nháp (P7b), cặp mã chờ duyệt (P7c) từ hai tệp Sheets qua service, chạy lại được, báo cáo lệch ra ngoài repo"
status: pending
priority: P2
effort: 13d
branch: feature-product
tags: [san-xuat, san-pham, nap-du-lieu, script]
created: 2026-12-14
---

# P7 phần Sản phẩm: script nạp dữ liệu thật

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.2 | 14/12/2026 | anh Được (NSU231) | Nháp, đã sửa theo [rà cổng 2](reports/ra-ke-hoach-cong-2.md) (A1 đến A5 chặn, B1 đến B11 nên sửa, C1 đến C7 gợi ý); chờ duyệt | duoc-CR-822-san-pham-p7-script-nap-du-lieu |

Trạng thái kế hoạch: **P7a đã nạp local, chờ rà mã** (đợt 1: bộ đọc, lập kế hoạch; đợt 2: bộ ghi, kiểm đích trên kết nối thật, lô mã 25, `--xoa-lo`, ca MySQL M-1 đến M-4, M-9, M-10, K-10; P7b, P7c chưa làm). **Đã rà mã và sửa** 8 điểm nên sửa, xem [phase 02 mục 13](phase-02-script-nap.md). Nhánh `feature-product`. Số CR đã giữ chỗ ở `change-log.md`.
Chi tiết: [đọc và đối chiếu](phase-01-doc-va-doi-chieu.md), [script nạp](phase-02-script-nap.md),
[kiểm thử và báo cáo lệch](phase-03-kiem-thu-va-bao-cao-lech.md). Thiết kế gốc: [01 cơ sở dữ liệu](../../san-pham/01-co-so-du-lieu.md)
bản 1.5 mục 7, 8, 13, 15, 16; [02 báo cáo](../../san-pham/02-bao-cao-va-bo-loc.md) B09, B16; [03 nghiệm thu](../../san-pham/03-nghiem-thu-co-so-du-lieu.md)
B1 đến B14. Bản nháp script: [02-nap.py](../../san-pham/du-lieu/chay-thu/02-nap.py) (chỉ để tra cột, **không** dùng làm khung). Nền:
[P1](../261210-san-pham-p1-ma-don-vi-thuong-hieu-duoc-cr-809/plan.md), [P2](../261211-san-pham-p2-tinh-chat-duoc-cr-811/plan.md),
[P3](../261211-san-pham-p3-phap-ly-duoc-cr-812/plan.md), [P4](../261212-san-pham-p4-dinh-muc-duoc-cr-814/plan.md),
[P5](../261212-san-pham-p5-ma-nha-cung-cap-duoc-cr-815/plan.md), [P6](../261212-san-pham-p6-quyen-nhat-ky-duoc-cr-816/plan.md).

## 1. Mục đích

Đưa dữ liệu thật của hai tệp *Quản lý nhãn mác* và *Pháp lý sản phẩm* vào 16 bảng phần Sản phẩm **qua đúng service đã có** (khóa
tên định mức, `flush_or_conflict`, đồng bộ `before_flush`, nhật ký như thao tác tay nhưng mang `actor_kind = 3`), **chạy lại được nhiều
lần** không nhân đôi, **không đè** chỗ người dùng đã sửa, và mọi dòng bẩn đi vào **báo cáo lệch** chứ không nạp bừa. Định mức vào
**nháp**, cặp mã vào **chờ duyệt**. Chỉ ghi lên database tạm (`rv_*`, `sp_p7_*`) và dev có xác nhận; **prod không thuộc P7**.

## 2. Ba đợt

| Đợt | Gồm | Dòng 03 | Chờ gì | Ước lượng |
|---|---|---|---|---|
| **P7a** | Bộ đọc, chạy thử, đích ghi, lô nhập, nơi gia công, thương hiệu, pháp lý, mã, trạng thái, gắn tên pháp lý, tính chất, báo cáo lệch | B1 đến B4, B7 đến B9, B11 đến B14 | **Không chờ phòng Sản xuất**; làm ngay | 8 ngày |
| **P7b** | Định mức nháp, dòng ruột, bản thay, lên hiệu lực theo danh sách, xóa lô | B5, B6, B10 | SX-1 (chặn), SX-3, SX-5 | 4 ngày |
| **P7c** | Cặp mã nhà cung cấp chờ duyệt | (C22 phần nạp) | Tệp *đồng bộ mã với nơi gia công* (chưa có) | 1 ngày, CR con khi có tệp |

Cộng **12 đến 14 ngày** công (cả phần đo MySQL, ca kẻ phá, sửa thiết kế), chưa tính thời gian chờ phòng. P7c không viết từ điển cho
sheet chưa thấy (YAGNI); P7a chỉ để chỗ gắn bước.

## 3. Chức năng

| Mã | Chức năng | Đợt | Dòng tệp 03 |
|---|---|---|---|
| P7-01 | Dò sheet theo gợi ý tên + chữ ký cột, dò dòng tiêu đề nhiều tầng, khóa cột theo từ điển; thiếu trường bắt buộc thì dừng | a | B11 (cột lạ) |
| P7-02 | Chạy thử trên **phiên READ ONLY** của MySQL: lập kế hoạch thêm, sửa, bỏ, lệch dự đoán cho từng bảng | a | B1 |
| P7-03 | Mã: vật tư từ ba sheet danh mục, mã hàng và nhãn từ *DANH SÁCH TỔNG*; chỉ điền ô còn trống lúc ghi | a | B2, B3, B9 |
| P7-04 | Pháp lý: tên (mã `LN-` băm từ tên nguồn), hồ sơ (khóa nguồn ổn định), bên, giấy, phạm vi | a | B4 |
| P7-05 | Nơi gia công bật cờ, nhà máy riêng cờ nội bộ | a | B7 |
| P7-06 | Chạy lần hai không thêm, không sửa | a, b | B8 |
| P7-07 | Báo cáo lệch `.xlsx` ngoài repo; đối chiếu theo dấu lô; B16 chạy được | a | B11, B14 |
| P7-08 | Nạp tệp mẫu `mau-san-pham.json` vào database trống (bài SQLite) | a, b | B12, B13 |
| P7-09 | Định mức nháp, dòng ruột, bản thay nháp khi nguồn đổi sau hiệu lực (chỉ bản của lô) | b | B5, B6, B10 |
| P7-10 | Cặp mã chờ duyệt | c | |

## 4. Kiến trúc (chi tiết ở phase 02)

Nguồn (`.xlsx` hoặc tệp mẫu `.json`) -> **bộ đọc** -> **dòng trung gian** (theo mã, chưa có id) -> **bộ lập kế hoạch** (phiên chỉ đọc,
so theo khóa tự nhiên, dự đoán lỗi luật trên đồ thị nguồn) -> **bộ chạy** (mỗi đối tượng: phiên mới, khóa dòng, **tính lại phần chênh
lúc ghi**, gọi service) -> **đối chiếu theo dấu lô** -> **báo cáo lệch** + **một dòng lô nhập** + **một dòng nhật ký tổng hợp thêm**.

## 5. Quyết định (chủ dự án đổi được; cột cuối là phải sửa gì)

| # | Quyết | Lý do | Nếu đổi thì sửa |
|---|---|---|---|
| 1 | **Không đi đường `import_tool`** (adapter danh mục); script `backend/scripts/import_production_products.py` + lõi ở module mới `production_data_loader/`. **Tái dùng** bảng `tab_import_batch` (mã phân hệ 25, không hoàn tác từ màn) | `catalog_import` cố định tiêu đề dòng 1, một sheet tên cố định, đọc `ws.max_row` (rỗng ở chế độ `read_only`), ghi thẳng model, không qua khóa định mức; `tab_bom.import_batch_id` đã có chờ lô | Viết adapter cho từng bảng |
| 2 | Định mức nạp vào **nháp**; lên hiệu lực chỉ bằng `--len-hieu-luc <tệp mã>` do phòng ký, người chạy phải có `bom.approve` | Tệp 01 mục 15.1 điểm 7, B5; `activate_bom` ở service không tự kiểm quyền | Cờ nạp thẳng hiệu lực |
| 3 | Cặp mã nạp vào **chờ duyệt** qua `create_pair` | Đúng P5 | Bước `approve_pairs` theo lô 500 |
| 4 | **Giữ nhật ký thao tác từng đối tượng** như thao tác tay (mang `actor_kind = 3`), **thêm** một dòng tổng hợp mỗi lượt; **không** sửa `core/audit.py`, `core/request_context.py` | Hồ sơ cách làm việc đã lọc `actor_kind == USER` (`usage_profile/daily_sources.py`), nên nhật ký script không làm lệch; tắt đi là mất dấu vết lên hiệu lực, xóa lô. Khối lượng: khoảng 35.000 dòng nhật ký thao tác một lượt đầu, lượt sau gần 0; trần 60.000 (vượt thì phải thêm `--chap-nhan-nhat-ky-lon`) | Tắt có chọn lọc (giữ `bom_status`), kích hoạt theo nguồn script, không theo một cờ |
| 5 | Nhật ký thay đổi: bộ chạy gọi `flush_changes` mỗi 200 đối tượng và **gộp** các dòng gộp cùng (bảng, thao tác) trước khi ghi; trần khoảng 5.000 dòng `tab_change_log` một lượt | Một ngữ cảnh cả lượt làm `change_tracker` chậm bậc hai và mất hết khi tiến trình bị giết | Mở ngữ cảnh mới mỗi nhóm 200 |
| 6 | Từ điển tiêu đề trong mã (không chữ thật) + tệp ánh xạ giá trị ngoài repo | `tab_value_alias` không có trong thiết kế 1.5 lẫn mã | Bảng alias + màn hỏi cột lạ (P9) |
| 7 | Danh mục lạ (đơn vị, thương hiệu, nơi gia công, phân loại) **không tự tạo**; ô trống, vào báo cáo | Bản nháp tạo dòng thử vào danh mục dùng chung của Thu mua | Cờ `--tao-danh-muc <loại>` |
| 8 | **Không đè sửa tay**: chỉ điền ô còn trống **tại lúc ghi**; bản nháp của lô mà người đã sửa, bản hiệu lực người lập, hồ sơ pháp lý đã có: không đụng, vào L11 | Tệp 01 mục 13 điểm 3, B9; rà A5 | Cờ `--ghi-de <cột>`, `--ghi-de ho-so` |
| 9 | Khóa hồ sơ pháp lý: `source_ref` băm từ *tên chuẩn hóa + số giấy đăng ký + thứ tự trong cặp đó* | Số dòng sheet không ổn định. Đánh đổi: sửa lỗi gõ số giấy sinh hồ sơ mới, nên khi số hồ sơ của tên đã bằng số dòng nguồn của tên thì báo L11 *có thể là sửa số giấy* thay vì tạo | Đổi công thức khóa (một hàm) |
| 10 | Đích ghi kiểm trên **kết nối thật** (`SELECT DATABASE()`, `@@hostname`), không tin `DB_NAME`; `rv_`/`sp_p7_` chỉ trên máy chủ local, tài khoản MySQL riêng chỉ có quyền trên hai tiền tố đó; dev cần `APP_ENV == "dev"` đúng chữ + nhắc lại tên database; prod luôn từ chối | Mặc định `DB_NAME=procurement`; root ghi được mọi database | Thêm đường prod ở CR riêng |
| 11 | Giá trị tính chất nạp **trước** định mức | Luật 17 cần giá trị để cảnh báo | Đổi thứ tự hai bước |
| 12 | Đọc `.xlsx` không tin cậy: thêm `defusedxml` vào `requirements.txt` (openpyxl tự dùng khi có), chỉ nhận `.xlsx`, trần cỡ tệp | Chưa có trong `requirements.txt` (soát 14/12) | Bỏ, chấp nhận tệp nội bộ là tin cậy |

## 6. Điều chặn và phụ thuộc

- **Chặn P7b:** phòng Sản xuất trả lời SX-1 (nguồn định mức), SX-3, SX-5 ([phase 01 mục 5](phase-01-doc-va-doi-chieu.md)). **Chặn P7c:**
  tệp *đồng bộ mã với nơi gia công*; hệ quả: Kho K3 (cần cặp đã duyệt) cũng chờ.
- **Trước:** P1 đến P6 (đã lập trình trên `feature-product`). **Trước lượt ghi dev (không chặn lập trình, không chặn `rv_`):** hai việc *Trước
  P7* ở [P1 phase 02](../261210-san-pham-p1-ma-don-vi-thuong-hieu-duoc-cr-809/phase-02-man-hinh.md) (ô tham chiếu Hồ sơ, màn Tồn kho v1);
  ô chọn mã Kho v2 chờ K1. Làm thành commit riêng hoặc báo trước người dùng dev.
- **Sau:** P8 (Giá nguyên vật liệu đọc bản hiệu lực), P9 (màn B16, xem trước nạp), Kho K2 (bản hiệu lực), Kho K3 (cặp đã duyệt).
- **Song song:** duoc-CR-821 sửa `assistant/`, `agent_hub/`, `bom/formula_view_log.py`, `formula_view_session/`, `core/config.py`, bài
  canh P6. P7 **không** sửa các tệp đó (bỏ `quiet_audit` nên không còn đụng `core/audit.py`); P7 sửa `bom/header_service.py`,
  `bom/lifecycle_service.py`, ba tệp `import_tool/`.

## 7. Rủi ro chính (đủ ở phase 02 mục 10)

| Rủi ro | Khả năng x Ảnh hưởng | Giảm thiểu |
|---|---|---|
| Đè chỗ người dùng đã sửa (cả lúc giữa lập kế hoạch và ghi) | Trung bình x Cao | Quyết 8; tính chênh lúc ghi trên dòng đã khóa; bài B9, M-4 |
| Ghi nhầm database | Thấp x Cao | Quyết 10; chạy thử là phiên READ ONLY |
| Một dòng bẩn làm chết cả lô | Trung bình x Trung bình | Bộ chạy bắt đủ loại lỗi, `rollback` rồi đi tiếp (phase 02 mục 5) |
| Lượt dài, nhật ký phình | Trung bình x Trung bình | Quyết 4, 5; đo trên dữ liệu tổng hợp trước khi chạy tệp thật |
| Dữ liệu thật lọt vào repo (báo cáo, bài kiểm) | Thấp x Cao | Kiểm đường bằng `realpath`; trường *không in giá trị*; bài kiểm chỉ mã giả số 9 |

## 8. Câu chờ chốt (kèm mặc định)

Danh sách đủ ở cuối [phase 01](phase-01-doc-va-doi-chieu.md) (mục 6). Tóm tắt cho chủ dự án:

| # | Câu | Mặc định nếu không trả lời |
|---|---|---|
| 1 | Định mức nháp hay hiệu lực (quyết 2) | Nháp; lên hiệu lực theo danh sách phòng ký |
| 2 | Cặp mã chờ duyệt hay đã duyệt (quyết 3) | Chờ duyệt |
| 3 | Giữ nhật ký thao tác từng đối tượng (quyết 4) | Giữ, thêm một dòng tổng hợp |
| 4 | Tài khoản đứng tên `created_by` | Một tài khoản *nạp liệu* riêng (không phải tài khoản quản trị cá nhân) có `product.write`, `legal_name.write`, `bom.create`, `bom.write`; `bom.approve` chỉ khi lên hiệu lực |
| 5 | **Tên database thật của dev** (`deverp`), hỏi người vận hành | Chưa có trả lời thì **không** có đường ghi dev |
| 6 | Thêm `defusedxml` (quyết 12) | Thêm |
| 7 | Mã mới từ sheet có trạng thái *Chờ duyệt* (SP-2.3, chưa làm mã)? | Không; theo cột tình trạng |
