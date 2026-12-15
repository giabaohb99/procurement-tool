# 18 — GIÁ NGUYÊN VẬT LIỆU ĐỌC ĐỊNH MỨC CHUNG: CÔNG TẮC, THÔNG BÁO VÀ CẢNH BÁO MỚI

| | |
|---|---|
| Bản | 0.1 |
| Ngày | 15/12/2026 |
| Người phụ trách | anh Được (NSU231) |
| Trạng thái | Nháp. Mã và giao diện xong ở nhánh `feature-product`, công tắc TẮT, chưa deploy, chưa soát bằng mắt trên dev |
| CR liên quan | duoc-CR-825 (P8 phần Sản phẩm) |

| Mục | Nội dung |
|---|---|
| Giao diện v2 | `frontend-v2/src/modules/procurement`: `components/packaging-bom-source-notice.tsx` (dải thông báo), `hooks/use-packaging-bom-source.ts`, gắn ở năm trang `pages/packaging-{impact,product-overview,price-list,last-prices,history}-page.tsx` và `config/packaging-bom-crud.tsx` (màn cũ) |
| Giao diện v1 | `frontend/src/components/packaging/PackagingBomSourceNotice.tsx`, năm trang `pages/packaging/*`, `config/packaging-cruds.tsx` |
| Bài Help Center | Bài **Giá NVL sản xuất — Định mức đọc từ bảng chung: công tắc, thông báo và cảnh báo mới** (con của thẻ **Hướng dẫn sử dụng Giá nguyên vật liệu sản xuất**) và đoạn trỏ ở ba bài cũ; `backend/scripts/seed_help_gia_nvl_dinh_muc_chung_cr825.py` |
| Hợp đồng kỹ thuật | `GET /api/packaging-cost/bom-source` → `{shared, uncovered}` (xem [`../plans/261215-san-pham-p8-gia-nvl-duoc-cr-825/phase-02-cong-tac-va-sau-ham-doc.md`](../plans/261215-san-pham-p8-gia-nvl-duoc-cr-825/phase-02-cong-tac-va-sau-ham-doc.md)) |
| Nguồn thiết kế | [`../plans/261215-san-pham-p8-gia-nvl-duoc-cr-825/plan.md`](../plans/261215-san-pham-p8-gia-nvl-duoc-cr-825/plan.md), phase 02 và 03 |

> Nội dung ở đây và ở seed phải khớp nhau. Sửa chữ thông báo hay nhãn cảnh báo thì sửa cả bài trong seed, tệp này, hai bản giao diện (v1, v2) trong cùng đợt.

## 1. Công tắc

| | |
|---|---|
| Khóa cấu hình | `packaging_bom_source_shared` (bool, mặc định TẮT), nhãn *Giá nguyên vật liệu đọc định mức chung* |
| Chỗ đổi | Quản trị ▸ Cấu hình hệ thống ▸ tab **Chung**; cần quyền Sửa cấu hình hệ thống (`setting.write`) |
| Tắt | Cụm đọc `tab_packaging_bom` như cũ; giao diện không hiện gì |
| Bật | Cụm đọc bản định mức hiệu lực ở `tab_bom` / `tab_bom_line` (nội bộ, vai 1 đến 5); mỗi vai lấy dòng đầu |
| Chặn bật | Còn mã định mức bao bì cũ chưa phủ thì lưu bị từ chối: *Còn N mã ở định mức bao bì cũ chưa phủ đủ thành phần ở phần Sản phẩm, chưa bật được*. Tắt luôn được |
| Độ trễ | Đổi xong chờ khoảng một phút (đọc một lần mỗi lượt gọi, đường `bom-source` đệm 30 giây ở máy chủ, 30 giây ở giao diện) |

## 2. Thông báo trên giao diện (chỉ khi công tắc bật)

| Màn | Chữ hiện | Điều kiện |
|---|---|---|
| Tác động giá bao bì, Tổng hợp theo sản phẩm, Bảng giá VTBB, Giá mua gần nhất, Lịch sử mua hàng (VTBB) | Dải vàng dưới tiêu đề: *Định mức đang đọc từ bảng định mức chung ở phần Sản phẩm.* | `shared = true` |
| Cùng năm màn | Dòng thứ hai in đậm: *N mã ở định mức bao bì cũ chưa có bản ở phần Sản phẩm nên không được tính.* (N theo kiểu số Việt Nam, ví dụ 1.234) | `shared = true` và `uncovered > 0` |
| Định mức bao bì (cũ), cạnh nút **Nhập từ Excel** | *Giá nguyên vật liệu đang đọc định mức ở phần Sản phẩm. Sửa ở màn này không làm đổi giá.* (kèm dòng số mã chưa phủ như trên) | `shared = true` |

Không hiện ở **Lịch sử mua nguyên liệu** (không đi qua định mức) và **Bảng giá nguyên liệu**. Lỗi gọi đường `bom-source` (kể cả 403 của người
không có khóa nào của cụm) coi như công tắc tắt: không hiện dải, màn vẫn dùng bình thường. Dải chỉ báo, không chặn thao tác.

## 3. Ba cảnh báo mới ở cột Ghi chú

Nhãn lấy từ bộ mã sinh tự động (`frontend-v2/src/shared/constants/statuses.ts`, nguồn `backend/app/core/packaging_price_codes.py`); v1 chép tay cùng chữ
ở `frontend/src/utils/packaging-price.ts`. Gắn tên vai sau dấu hai chấm, ví dụ *Do khách hoặc nơi gia công lo, không tính tiền: Chai*.

| Mã | Nhãn | Khi nào |
|---|---|---|
| 8 | Vai có nhiều dòng, đang tính dòng đầu | Bản chung có nhiều dòng cho một vai; chỉ tính dòng đầu |
| 9 | Do khách hoặc nơi gia công lo, không tính tiền | Vai do khách hoặc nơi gia công cấp (kể cả chai): cộng 0, không báo *Thiếu giá chai* |
| 10 | Thiếu quy cách hoặc đơn vị, chưa tính được | Không đổi được đơn vị dòng sang đơn vị tồn của thành phần; chi phí cả mã để trống |

## 4. Bài Help Center

Bài mới là con của thẻ **Hướng dẫn sử dụng Giá nguyên vật liệu sản xuất** (đứng sau chín bài của duoc-CR-784). Ba bài cũ (*Các màn, ai được xem...*,
*Khai và nhập định mức bao bì từ Excel*, *Lỗi thường gặp...*) có thêm một đoạn trỏ sang bài mới, nằm giữa dấu `<!-- cr825:begin -->` và
`<!-- cr825:end -->`. Seed idempotent; chạy lại `seed_help_gia_bao_bi_cr784.py` (dựng lại cả cây) thì chạy lại script cr825.
Chỉ seed LOCAL; seed lên dev theo đợt gộp, prod theo đợt riêng. Nạp lại chỉ mục Trợ lý (`reindex_help_rag.py`) khi `AI_RAG_ENABLED` bật.

## 5. Chưa làm

- Bật công tắc (chờ P7b nạp định mức thật, người giữ cụm Giá NVL, chủ dự án duyệt Q6).
- Dải báo đầu trang dùng chung của `shared/crud` (v2 màn Định mức bao bì cũ đặt chữ cạnh nút nhập).
- Cập nhật [`../../thu-mua/chuc-nang/21-tac-dong-gia-bao-bi.md`](../../thu-mua/chuc-nang/21-tac-dong-gia-bao-bi.md) (nguồn định mức, hệ số, cảnh báo 8 đến 10) khi bật.
