---
title: "P8 phần Sản phẩm: Giá nguyên vật liệu đọc định mức chung"
description: "Sáu hàm đọc định mức bao bì của cụm Giá nguyên vật liệu có bản thứ hai đọc tab_bom, chọn nguồn bằng một công tắc cấu hình mặc định tắt; công cụ đối chiếu hai nguồn trước khi bật"
status: pending
priority: P2
effort: 10d
branch: feature-product
tags: [san-xuat, san-pham, dinh-muc, gia-nvl, cong-tac]
created: 2026-12-15
---

# P8 phần Sản phẩm: Giá nguyên vật liệu đọc định mức chung

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.2 | 15/12/2026 | anh Được (NSU231) | Nháp; đã sửa theo [rà cổng 2](reports/ra-ke-hoach-cong-2.md) (C1 đến C4, N-1 đến N-13); chờ thống nhất với người giữ cụm (mục 6) | duoc-CR-825-san-pham-p8-gia-nvl-doc-dinh-muc-chung |

Trạng thái kế hoạch: **đang làm**. Mã phần *làm ngay với công tắc tắt* đã xong 15/12/2026 (sáu hàm đọc, bộ chọn SQL, công tắc, đối chiếu, bài kiểm, nhánh `feature-product`); thông báo hai giao diện, bài HDSD và tài liệu chức năng 18 đã xong 15/12/2026 (công tắc vẫn tắt, chưa deploy); còn đo trên bản sao dev, chạy đối chiếu thật và bật công tắc (chờ P7b và người giữ cụm).

Căn cứ: [tệp 01](../../san-pham/01-co-so-du-lieu.md) bản 1.4 mục 6.6 (chọn bản), 6.7, **11.2** (sáu hàm đọc, quy tắc đọc), 15.3 câu 2;
[tệp 02](../../san-pham/02-bao-cao-va-bo-loc.md) B14; [kế hoạch P4](../261212-san-pham-p4-dinh-muc-duoc-cr-814/plan.md) (`pick_boms` chế độ `exact` / `card`,
`quantity_math.convert`); [kế hoạch P7](../261214-san-pham-p7-script-nap-duoc-cr-822/plan.md) (P7b chờ câu SX-1); [đo tốc độ CR-823](../261214-toc-do-api-san-pham-duoc-cr-823/de-xuat.md);
tài liệu chức năng cụm Giá nguyên vật liệu [thu-mua 21](../../../thu-mua/chuc-nang/21-tac-dong-gia-bao-bi.md). Mã soát 15/12/2026: `backend/app/modules/packaging_cost/`,
`assistant/tools/packaging_cost_tool.py`, `bom/pick.py`, `bom/quantity_math.py`, `core/app_settings.py`, `core/permissions.py`.

## 1. Mục đích

Cụm Giá nguyên vật liệu (Tác động giá, Tổng hợp theo sản phẩm, Bảng giá VTBB, Giá mua gần nhất, Lịch sử mua hàng, công cụ trợ lý) đang tính
chi phí bao bì từ bảng riêng `tab_packaging_bom` + `tab_packaging_bom_part`. Chủ dự án chốt 10/12: dữ liệu bảng đó **chưa chính thống**, định
mức chuẩn sẽ nằm ở bảng chung `tab_bom` / `tab_bom_line` (P4, nạp bằng P7b). P8 cho cụm này đọc bảng chung **mà không đổi hình dạng dữ liệu
người gọi nhận**, chọn nguồn bằng một công tắc, kèm công cụ so hai nguồn để chỉ bật khi mọi loại lệch đã có lý do.

Thay sheet nào: không thay sheet; bỏ được **một nguồn định mức trùng** (màn Định mức bao bì và tệp `DATA_CHAI.xlsx` nhập vào đó) sau bước 5 của mục 11.2.

## 2. Phạm vi

| Làm | Không làm (để sau hoặc thuộc phần khác) |
|---|---|
| Hai truy vấn con dùng chung: `chosen_internal_boms()` (chọn bản, tương đương `pick_boms`) và `chosen_packaging_lines()` (một dòng mỗi vai), kèm bài so | Chép dữ liệu bảng cũ sang `tab_bom` (quyết 5) |
| Bản thứ hai của **sáu hàm đọc** (phase 02), cùng tên, cùng kiểu trả về | Đổi hợp đồng *mỗi vai một phần tử* sang nhiều dòng mỗi vai |
| Công tắc `packaging_bom_source_shared` (toàn cục, mặc định TẮT), đọc **một lần mỗi lượt gọi** | Đọc vai 6 trở lên (hộp, vật tư khác, ruột, phí) |
| `cost_service`: hệ số lượng, vai do bên khác lo (kể cả chai), đơn vị không đổi được; ba mã cảnh báo mới | Khóa màn Định mức bao bì cũ, bỏ hai bảng cũ (bước 5 mục 11.2) |
| Dịch vụ đối chiếu B14 + so số từng sản phẩm, script xuất tệp ngoài repo | Màn B14 trên giao diện |
| Đường `bom-source` (vị trí công tắc, số mã bảng cũ chưa phủ); dải báo; chặn bật khi còn mã chưa phủ | Migration, chỉ mục mới (dùng chỉ mục `component_id` sẵn có) |
| Bộ dựng dữ liệu song sinh dựng lại trước mỗi lần đọc; 13 tệp bài cũ chạy hai vị trí | Nạp định mức thật (P7b) |

## 3. Các phase

| Phase | Việc | Làm trước P7b được không | Ước |
|---|---|---|---|
| [01 Đọc và đối chiếu](phase-01-doc-va-doi-chieu.md) | Bảng ánh xạ; hai truy vấn con chọn bản, chọn dòng; quy đổi đơn vị qua `convert`; bộ đọc ra `BomRow`; dịch vụ đối chiếu + so số; script | Có (chạy thật cần dữ liệu P7b) | 3,5 ngày |
| [02 Công tắc và sáu hàm đọc](phase-02-cong-tac-va-sau-ham-doc.md) | Công tắc đọc một lần; rẽ nhánh sáu hàm; `cost_service`; `bom-source` + chặn bật; dải báo hai giao diện | Có, công tắc để TẮT | 3 ngày |
| [03 Kiểm thử và đổi số](phase-03-kiem-thu-va-doi-so.md) | Bộ dựng song sinh; 13 tệp hai vị trí; bài so sáu hàm, so từng sản phẩm; T-01 trên MySQL; chạy bóng; bật dev; bật prod; diễn tập lùi | Phần bài kiểm có; chạy bóng và bật thì không | 3 ngày (+ lịch chờ) |

Tổng khoảng 9 đến 10 ngày làm việc, chưa tính lịch chờ P7b. Phụ thuộc: P4 (`tab_bom`, `pick_boms`, `quantity_math`), P3, P7b (dữ liệu thật, chặn ở
SX-1). Không đụng tệp agent CR-824 đang giữ (`bom/controller.py`, `bom/serializer.py`, `legal_name/`, `frontend-v2/src/shared/crud`,
`frontend-v2/src/modules/production`).

## 4. Điều kiện bắt đầu code

- **Làm NGAY được với công tắc tắt** (người dùng không thấy gì đổi): sáu hàm + bộ chọn bản SQL + `chosen_packaging_lines` + công cụ đối chiếu + bài
  kiểm tương đương cả sáu hàm + bài so từng sản phẩm; công tắc, `bom-source`, dải báo. Gộp vào `erp-v2` được khi bài kiểm xanh ở cả hai vị trí.
- **Chờ P7b + người giữ cụm Giá NVL: bật công tắc** (dev trước, prod sau). Bật trên dev cần P7b nạp định mức thật lên bản sao dev và người giữ cụm
  gật bảng câu mục 8. Bật trên prod cần thêm: `uncovered = 0` (đường lưu cấu hình tự chặn), lượt chạy script **ngay trước khi bật** không có loại
  lệch nào chưa có lý do, chủ dự án duyệt Q6, anh ra lệnh deploy theo quy trình.

## 5. Xong khi

1. 13 tệp bài cũ của cụm xanh ở cả hai vị trí; bài so sáu hàm, bài so từng sản phẩm, T-01 (SQLite và MySQL) xanh.
2. Số truy vấn mỗi đường không đổi giữa hai vị trí; thời gian trên bản sao dev trong ngưỡng phase 02 mục 7.
3. Script đối chiếu chạy trên bản sao dev sau P7b, mỗi loại lệch có lý do trong biên bản.
4. Công tắc bật trên dev một kỳ soát; tắt lại trả đúng số cũ (diễn tập lùi).

## 6. Thống nhất với người giữ cụm

Người giữ cụm theo lịch sử mã (`git log backend/app/modules/packaging_cost`): **anh Được** (duoc-CR-784, 27 commit, lõi tính và định mức bao
bì) và **người giữ dải `bao-CR`** (tài khoản git `giabaohb99`, 7 commit: bao-CR-791, 792, 793, 800, 801, tách quyền và nguyên liệu). Không có
`CODEOWNERS`. Ghi chú: số **CR-804** trong đề bài là `bao-CR-804-nstm-huy-don-chua-dat` (hủy đơn mua hàng), **không thuộc** cụm Giá NVL.

Quyết định của người giữ cụm: Q1 đến Q14 ở mục 8 (mỗi câu kèm mặc định áp khi chưa trả lời). Q6 là **quyết định chính sách của chủ dự án**, không
phải mặc định của người viết. Liên hệ: hỏi anh Được trực tiếp; phần quyền hỏi người giữ dải `bao-CR` qua sổ `change-log-bao.md` hoặc agent điều phối.

## 7. Khác với cách làm hiện tại

| Hiện tại | Sau khi bật | Ai cần xác nhận |
|---|---|---|
| Định mức bao bì sửa ở màn Định mức bao bì, nhập `DATA_CHAI.xlsx` | Sửa ở phần Sản phẩm; màn cũ còn sửa được nhưng không ảnh hưởng giá (có dải báo) | Người giữ cụm, phòng Sản xuất |
| Khoảng 1.000 mã hàng có định mức (dữ liệu local) | Mọi mã có bản nội bộ hiệu lực có ít nhất một vai 1 đến 5 bên mình lo (P7 ước 4.547 mã): số sản phẩm bị ảnh hưởng, số đếm dùng, số cặp Lịch sử tăng. **Đo trên bản sao dev sau P7b trước khi bật** | Người giữ cụm (Q4) |
| Mã chỉ có ở bảng cũ vẫn được tính | Mã chỉ có ở bảng cũ **biến mất** khỏi năm màn (không hiện giá 0); chặn bằng `uncovered = 0` | Người giữ cụm |
| Đầu phiếu không có thành phần vẫn đếm là có định mức | Không đếm (bản không có dòng vai 1 đến 5 không vào cụm) | Người giữ cụm |
| Tên sản phẩm lấy `fg_name` bảng cũ | `tab_product.name`; tên pháp lý chỉ từ cột chữ `tab_product.legal_name` (không đọc `tab_legal_name`, C2) | Người giữ cụm |
| Mỗi vai lượng 1, chai luôn bên mình mua | Nhân lượng theo `qty_basis`; vai do khách hoặc nơi gia công lo không tính tiền, có cảnh báo riêng | Người giữ cụm |

## 8. Câu chờ chốt (kèm mặc định)

| # | Câu | Mặc định nếu chưa trả lời |
|---|---|---|
| Q1 | Ai ký bật công tắc trên prod? | Anh Được đề nghị, chủ dự án duyệt |
| Q2 | Vai do khách hoặc nơi gia công lo, **kể cả chai** | Không tính tiền vai đó (cộng 0, không làm chi phí rỗng), không báo *thiếu giá chai* / *thiếu mã*, hiện cảnh báo 9 *vai do khách hoặc nơi gia công lo*. Mã mà mọi vai 1 đến 5 do bên khác lo **không vào cụm** (chi phí 0 là số giả) |
| Q3 | Vai có nhiều dòng: mã cảnh báo 8 lên màn? | Có (hai giao diện) |
| Q4 | Vũ trụ mã tăng (khoảng 1.000 lên khoảng 4.547) | Chấp nhận, nhưng **đo trên bản sao dev sau P7b trước khi bật**; nêu trong thông báo bật |
| Q5 | Mã chưa có bản ở bảng chung khi đã bật: rơi về bảng cũ từng mã? | Không; đường lưu cấu hình chặn bật khi `uncovered > 0` |
| Q6 | **Chính sách, chủ dự án duyệt**: người chỉ có khóa Giá NVL (không có `bom.read`, khóa này mặc định chỉ admin) xem mã thành phần vai 1 đến 5 lấy từ bảng định mức chung | Giải pháp không cần quyền mới: chỉ đọc vai 1 đến 5 (lọc ở WHERE), không đọc dòng khác, không đọc bản nháp, không nơi làm, không ghi `formula_view`; tên pháp lý chỉ lấy cột chữ đã mở cho `product.read` (C2). Chưa duyệt thì không bật |
| Q7 | Ngưỡng lệch để bật prod | Mỗi **loại** lệch có một lý do trong biên bản (không đòi từng dòng); không còn loại *chưa giải thích* |
| Q8 | SX-1 kéo dài: cho P7b lấy bảng cũ làm nguồn tạm? | Không |
| Q9 | Vai hộp (6), vật tư khác (7) có tính vào chi phí bao bì? | Không trong P8; ghi ở biên bản |
| Q10 | Dải báo làm cả ở giao diện cũ (`frontend/`, cụm này đang chạy prod ở `thumua`)? | Có |
| Q11 | Đơn vị không đổi được (thiếu đơn vị tồn, khác nhóm, thiếu hệ số, đơn vị dòng khác đơn vị tồn của thành phần) | Loại dòng, **chi phí cả mã rỗng** (như thiếu giá chai), cảnh báo 10 lên màn, vào đối chiếu; **không** rơi về hệ số 1 |
| Q12 | Mã phòng xác nhận không còn dùng mà vẫn ở bảng cũ | Xóa ở màn cũ (có nhật ký) để `uncovered` về 0 |
| Q13 | Vai mà dòng đầu do khách lo, dòng sau bên mình lo | Theo dòng đầu: cả vai coi là do khách lo |
| Q14 | Trợ lý AI đọc gián tiếp vai 1 đến 5 của `tab_bom_line` qua cụm Giá NVL (cam kết *AI chỉ qua một cửa* của CR-821 không còn đúng chữ) | Chấp nhận, ghi nợ có tên ở docstring bài `test_ai_cua_dinh_muc_cr821.py` |

## 9. Nợ

- Bước 5 mục 11.2 (khóa màn cũ, bỏ hai bảng, ba đường ghi, công tắc, dịch vụ đối chiếu, script): CR riêng sau một kỳ chạy ổn.
- Hợp đồng nhiều dòng mỗi vai (màn, Excel, xếp, lọc của cụm Giá NVL): việc riêng của người giữ cụm.
- Dải báo đầu trang đầy đủ ở v2 chờ `shared/crud` rảnh (phase 02 mục 5); P8 dùng `renderToolbarExtra`.
- Tệp chưa theo dõi `frontend-v2/src/modules/procurement/components/packaging-bom-import-button.tsx` và
  `frontend/src/components/packaging/PackagingBomImportButton.tsx` còn gác khóa cũ `packaging_cost.create` (đã nghỉ ở bao-CR-792): P8 không đụng, báo người giữ cụm.
- Cập nhật tài liệu chức năng thu-mua 21, HDSD cụm giá, sổ nhật ký task khi bật.

## 10. Lịch sử bản

| Bản | Đổi |
|---|---|
| 0.1 | Bản đầu |
| 0.2 | Sửa theo rà cổng 2: chai do khách lo (C1), tên pháp lý chỉ cột chữ và Q6 là chính sách (C2), `chosen_packaging_lines` (C3), đơn vị không đổi được (C4); đẩy lọc mã vào truy vấn con, dùng chỉ mục `component_id`, thêm năm tệp bài, bỏ móc `after_flush`, T-01 trên MySQL, đọc công tắc một lần, `uncovered`, đầu phiếu rỗng, hao hụt vào B14, bỏ câu sai về `lru_cache`, dải báo v2 qua `renderToolbarExtra`, chạy lại script ngay trước khi bật; ước 9 đến 10 ngày |
