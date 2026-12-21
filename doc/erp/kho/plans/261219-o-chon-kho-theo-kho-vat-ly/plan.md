# PHIẾU KHO: CHỌN KHO VẬT LÝ, LOẠI NHẬP XUẤT QUYẾT ĐỊNH NGĂN ĐI VÀ NGĂN ĐẾN

| | |
|---|---|
| Bản | 0.3 (sửa theo rà độc lập 19/12, mục 10; bản 0.2 đổi hướng theo chủ dự án: một phiếu một ngăn) |
| Ngày | 19/12/2026 |
| Người phụ trách | A1 Điều phối |
| Trạng thái | Xong |
| Trạng thái kế hoạch | xong (19/12/2026, bản chạy trên dev `c65473e1a`); ý còn giá trị đã rút sang tài liệu phân hệ, mục 12 |
| CR liên quan | bao-CR-810 (Kho) |
| Nguồn | Chủ dự án soát dev 19/12/2026 (mục 7); nối tiếp [rút gọn kho con](../261216-rut-gon-kho-con-theo-loai-ma/plan.md) |
| Bản phác | [mockup-o-chon-kho.html](mockup-o-chon-kho.html) |

## Mục lục

1. [Mục đích](#1-mục-đích)
2. [Hiện trạng và chỗ dở](#2-hiện-trạng-và-chỗ-dở)
3. [Phần mềm lớn làm thế nào](#3-phần-mềm-lớn-làm-thế-nào)
4. [Cách làm mới](#4-cách-làm-mới)
5. [Bảng loại nhập xuất và ngăn](#5-bảng-loại-nhập-xuất-và-ngăn)
6. [Thay đổi theo từng chỗ mã](#6-thay-đổi-theo-từng-chỗ-mã)
7. [Bài kiểm](#7-bài-kiểm)
8. [Khác với cách làm hiện tại](#8-khác-với-cách-làm-hiện-tại)
9. [Điểm tự quyết](#9-điểm-tự-quyết)
10. [Sửa theo rà độc lập](#10-sửa-theo-rà-độc-lập)
11. [Tiến độ lập trình](#11-tiến-độ-lập-trình)
12. [Đã rút sang tài liệu phân hệ](#12-đã-rút-sang-tài-liệu-phân-hệ)

## 1. Mục đích

Người lập phiếu chỉ trả lời hai câu: **hàng ở kho nào** (kho vật lý) và **làm việc gì** (loại nhập xuất). Máy tự biết lấy hàng
ở ngăn nào và đưa vào ngăn nào. **Một phiếu chỉ đi từ một ngăn sang một ngăn**: phiếu xuất bán thì mọi dòng là hàng dùng được
đem bán; phiếu xuất hủy thì mọi dòng là hàng chờ hủy đem hủy. Không trộn hàng tốt và hàng lỗi trong cùng một phiếu.

Ví dụ: trả nhà cung cấp 50 chai lỗi ở Dego Cần Thơ. Chọn Loại = *Xuất trả nhà cung cấp*, Kho = *Dego Cần Thơ*,
Lấy từ = *Lỗi*. Muốn trả thêm 100 chai còn tốt thì lập phiếu thứ hai, Lấy từ = *Dùng được*. Phiếu xuất sản xuất thì ô Lấy từ là
chỉ xem *Dùng được*, người dùng không phải chọn gì thêm.

## 2. Hiện trạng và chỗ dở

- **Phiếu nhập** đã chọn kho vật lý từ 16/12, máy xếp ngăn theo tình trạng (`route_receipt_line` ở
  `backend/app/modules/stock/warehouse_tree.py`).
- **Phiếu xuất, chuyển, điều chỉnh** bắt chọn NGĂN ở ô Kho (`ledgerWarehouses` trong
  `frontend-v2/src/modules/inventory/pages/stock-doc-detail-page.tsx`): mỗi kho vật lý ra 2 đến 4 dòng, 20 kho thành khoảng 60 dòng
  xếp liền, có chữ *Agrifuture › Lỗi* khó đọc.
- Loại nhập xuất và ngăn chọn độc lập nhau nên chọn được tổ hợp vô lý: *Xuất bán* từ ngăn *Chờ hủy*, *Xuất hủy* từ ngăn *Dùng được*.

## 3. Phần mềm lớn làm thế nào

| Phần mềm | Cách làm | Nguồn |
|---|---|---|
| SAP S/4HANA | Mỗi chứng từ hàng hóa mang một **mã nghiệp vụ** (movement type). Mã quyết định lấy từ loại tồn nào: 551 hủy chỉ lấy hàng dùng tự do, 553 hủy hàng chờ kiểm, 555 hủy hàng bị khóa. Người dùng không chọn loại tồn ở từng dòng | SAP Note 3721989, 3002010 |
| Odoo | Mỗi phiếu có **loại thao tác** (Nhận hàng, Giao hàng, Chuyển nội bộ, Hủy). Loại thao tác điền sẵn **một vị trí nguồn và một vị trí đích** ở đầu phiếu; hủy hàng đi vị trí Hủy riêng | Tài liệu Odoo, Warehouses and Locations |
| ERPNext | Phiếu kho có **mục đích** (Xuất vật tư, Nhận vật tư, Chuyển). Đầu phiếu có kho nguồn và kho đích mặc định; dòng được sửa lại kho nhưng mặc định theo đầu phiếu | Tài liệu ERPNext, Stock Entry |

Điểm chung: **loại chứng từ quyết định nguồn và đích**, đầu phiếu một nguồn một đích, người dùng không chọn ngăn từng dòng. Kế
hoạch này đi theo cách của SAP và Odoo.

## 4. Cách làm mới

### 4.1 Đầu phiếu

1. **Loại nhập xuất** chọn trước (đã có).
2. **Kho** chỉ liệt kê **kho vật lý**, chia nhóm theo loại kho có tiêu đề và vạch màu: *Nhà máy*, *Nơi gia công*, *Thương mại*,
   *Kho cảng*, cuối cùng *Chưa phân loại*. Kho hệ thống *Đang vận chuyển* không hiện. Thủ kho chỉ thấy kho mình (L11).
3. **Lấy từ** và **Đưa vào**: loại nhập xuất đã gắn ngăn thì đây là ô chỉ xem (vd *Lấy từ: ngăn Dùng được của Dego Cần Thơ*).
   Loại để trống ngăn (vd *Xuất trả nhà cung cấp*, *Chuyển kho*, *Chuyển chờ hủy*, *Điều chỉnh*) thì ô **Lấy từ** thành ô chọn, chỉ
   liệt kê ngăn kho đó đang có. Dù chọn hay suy, **cả phiếu vẫn một ngăn**.
   Loại chuyển trong một kho (Phát hiện lỗi, Xử lý xong, Kiểm đạt, Chuyển chờ hủy) thì ẩn ô Kho đến, máy đặt cùng kho vật lý.
4. Kho chưa có ngăn cần dùng thì báo ngay dưới ô: *Kho Agrifuture chưa có ngăn Lỗi; thêm ở Danh mục kho*.
5. Đổi loại nhập xuất sau khi đã có dòng: máy giữ dòng, tính lại tồn trước / tồn sau theo ngăn mới.

### 4.2 Bảng dòng

- Cột **Tình trạng** ở phiếu xuất, chuyển thành **chỉ xem**, ghi theo ngăn đi của phiếu. Không chọn được ở từng dòng nữa.
- Tồn trước / Tồn sau tính theo đúng ngăn của phiếu và đúng công ty của phiếu.
- Phiếu nhập giữ như hiện nay: tình trạng Dùng được / Lỗi ở dòng, máy xếp ngăn (nhận một lô hàng về, kiểm ra lỗi một phần là việc
  thường; tách phiếu tự động đã có ở `receipt_split_service.py`).

## 5. Bảng loại nhập xuất và ngăn

Thêm hai cột vào **Loại nhập xuất** (`tab_stock_reason`): *ngăn đi* và *ngăn đến* (bộ mã `SubWarehouseKind`: Dùng được, Lỗi, Giữ
hộ, Chờ hủy; để trống = ra khỏi kho hoặc vào từ ngoài). Quản trị sửa được ở màn Loại nhập xuất, không viết cứng trong mã.

| Loại nhập xuất (mã) | Ngăn đi | Ngăn đến | Ghi chú |
|---|---|---|---|
| Nhập (NHAP_*) | (vào từ ngoài) | trống: tình trạng của dòng quyết định | giữ như hiện nay, máy tách phiếu theo ngăn lúc xác nhận |
| Xuất sản xuất, cho tặng, mẫu thử, đưa vào chi phí, bán nội bộ, bán cho nơi gia công, xuất đi phối | Dùng được | (ra) | |
| Xuất xử lý hàng lỗi (XUAT_XL_LOI) | Lỗi | (ra) | |
| Xuất hủy (XUAT_HUY) | Chờ hủy | (ra) | khớp luật 35 đang có |
| Xuất trả nhà cung cấp (XUAT_TRA), Xuất hao hụt (XUAT_HAO), Xuất khác (XUAT_KHAC) | trống: chọn ở ô Lấy từ | (ra) | trả hàng tốt và trả hàng lỗi là hai phiếu |
| Kiểm đạt (KIEM_DAT) | Chờ kiểm | Dùng được | cùng kho; chỉ kho còn ngăn Chờ kiểm |
| Phát hiện lỗi (PHAT_HIEN_LOI) | Dùng được | Lỗi | cùng kho, bắt ghi lý do (luật 32) |
| Xử lý xong (XU_LY_XONG) | Lỗi | Dùng được | cùng kho, bắt ghi lý do |
| Chuyển chờ hủy (CHUYEN_HUY) | trống: Dùng được, Lỗi hoặc Chờ kiểm | Chờ hủy | cùng kho |
| Chuyển kho, Chuyển thương hiệu, Đổi lô (CHUYEN_KHO, CHUYEN_TH, DOI_LO) | trống: chọn ở ô Lấy từ | cùng loại ngăn với ngăn đi | chuyển hàng lỗi sang kho khác = Chuyển kho, Lấy từ Lỗi |
| Điều chỉnh (DC_*) | trống: chọn ở ô Lấy từ | | kiểm kê ngăn nào lập phiếu ngăn đó |

Không thêm loại nhập xuất mới ở đợt này. *Trả hàng giữ hộ* cần thêm ô chủ hàng ở dòng phiếu xuất (hiện chưa có), để đợt sau.

## 6. Thay đổi theo từng chỗ mã

**Máy chủ** (`backend/app/modules/stock/`):

1. `model.py` + migration: `tab_stock_reason` thêm `from_sub_kind`, `to_sub_kind` (SMALLINT, cho phép NULL). **Chính migration**
   điền hai cột cho 38 loại theo bảng mục 5 (chỉ khi đang NULL); `ensure_stock_reasons` chỉ chèn mã mới, không cập nhật dòng cũ
   nên không dựa vào seed. Đường `/stock/reasons` trả thêm hai cột.
2. `warehouse_tree.py`: hàm `resolve_doc_bin(db, site_id, sub_kind)` trả ngăn đúng loại của kho vật lý; `route_receipt_line` giữ.
3. `doc_service.py`: hàm suy ngăn chạy **trước** `route_via_transit` trong `create_doc` / `update_doc` (sau thì phiếu chuyển cùng
   kho bị chặn, Kho cảng rơi sang hai bước, luật 33 mất tác dụng). Đặt `warehouse_id` = ngăn đi, `to_warehouse_id` (cùng kho) hoặc
   `dest_warehouse_id` (kho khác). Phiếu vẫn lưu ngăn như hôm nay nên **sổ, xác nhận, phiếu hủy, in phiếu, kiểm kê, đồng bộ ĐMH
   không đổi**. Chỉ suy khi: phiếu nháp, không `is_auto`, không lập từ lần nhận hàng (`from_receive`), và ô Kho gửi lên là kho vật
   lý hoặc loại nhập xuất vừa đổi. Loại để trống ngăn thì dùng ngăn người dùng chọn ở ô Lấy từ; không gửi thì giữ ngăn cũ nếu cùng
   kho vật lý. Các đường đã đặt sẵn ngăn (nhận hàng, ghi nhận nội bộ, chuyển hủy, phiếu máy sinh) không bị ghi đè.
4. Kiểm lúc lưu: ngăn đã lưu phải khớp ngăn đi của loại; lệch (phiếu cũ, gọi thẳng API) thì **cảnh báo**, không chặn.
5. Công cụ AI tạo phiếu kho (nếu có) đi qua cùng hàm lưu nên tự theo luật mới.

**Giao diện** (`frontend-v2/src/modules/inventory/`):

1. `stock-doc-detail-page.tsx`: ô Kho mọi loại phiếu chỉ kho vật lý (giữ kho cũ chưa xếp ba cấp như phiếu nhập); phiếu nháp cũ đang
   ở ngăn thì đổi ra kho vật lý để hiện; thêm ô *Lấy từ* / *Đưa vào*; đổi loại thì tính lại. `defectTransfer`, `quickConfirm` đoán theo
   ngăn đi / ngăn đến của loại, không theo ô Kho. `utils/site-stock.ts` `pickDefectReasonCode`: ngăn đến Chờ hủy thì gán CHUYEN_HUY.
2. `shared/ui/search-select.tsx`: thêm khóa tùy chọn `group` cho `SearchSelectOption` để vẽ tiêu đề nhóm và vạch màu; không khai thì
   như cũ, các màn khác không đổi. Tiêu đề nhóm dựng sau khi cắt 60 dòng; tên cũ (`alias`) nhét vào chữ phụ để tìm được.
3. Bảng dòng: cột Tình trạng chỉ xem ở phiếu xuất, chuyển. (Làm sau khi Agent 3 xong popup dòng, tránh sửa trùng tệp.)
4. Nút *Chuyển sang Lỗi*, *Chuyển hủy* ở màn tồn giữ, chỉ điền sẵn loại nhập xuất tương ứng.

## 7. Bài kiểm

- Máy chủ: mỗi dòng bảng mục 5 suy đúng ngăn; kho thiếu ngăn báo đúng câu; seed không đè cột quản trị đã sửa; phiếu cũ lưu ở ngăn
  vẫn mở, sửa, xác nhận, hủy được; XUAT_HUY không lấy được từ ngăn Dùng được.
- Giao diện: ô Kho không còn ngăn; có tiêu đề nhóm theo loại kho; ô Lấy từ đổi theo loại; thủ kho chỉ thấy kho mình; ô chọn không
  nhóm ở màn khác giữ nguyên.

## 8. Khác với cách làm hiện tại

| Hiện tại | Sau khi sửa |
|---|---|
| Chọn ngăn ở ô Kho (*Dego Cần Thơ › Lỗi*) | Chọn kho vật lý; ngăn do loại nhập xuất quyết định, hiện chỉ xem |
| Danh sách kho xếp liền, khoảng 60 dòng | Khoảng 20 dòng, chia nhóm theo loại kho có màu |
| Chọn được tổ hợp vô lý (xuất bán từ Chờ hủy) | Không chọn được; loại nào ngăn nấy |
| Một phiếu trả nhà cung cấp chọn ngăn ở ô Kho | Vẫn một loại, chọn Lấy từ Dùng được hoặc Lỗi; mỗi phiếu một ngăn |

## 9. Điểm tự quyết

- Không tách loại *Xuất trả nhà cung cấp* thành hai: mã XUAT_TRA ghi cứng ở khoảng 10 chỗ (đồng bộ ĐMH, giá trả). Một loại, ô Lấy từ
  chọn ngăn, vẫn đúng luật một phiếu một ngăn.
- Phiếu nhập giữ tình trạng ở dòng (một lần nhận có cả hàng đạt và hàng lỗi); máy đã tự tách phiếu theo ngăn lúc xác nhận.
- Màu nhóm lấy từ bảng màu sẵn của giao diện. Chữ phụ đếm hàng Lỗi / Giữ hộ ở từng kho để đợt sau (cần đường dữ liệu mới theo công
  ty và phạm vi xem).

## 10. Sửa theo rà độc lập

Rà ngày 19/12 (agent khác, đối chiếu mã). Đã đưa vào bản 0.3:

| Điểm rà | Mức | Đã sửa ở |
|---|---|---|
| Seed không cập nhật loại cũ, phải điền bằng migration | chặn | mục 6 máy chủ ý 1 |
| Khoảng một nửa số loại không gắn được một ngăn; cần ô Lấy từ khi loại để trống | chặn | mục 4.1 ý 3, mục 5 |
| Hàm suy ngăn phải chạy trước `route_via_transit`, không ghi đè ngăn của các đường có sẵn | chặn | mục 6 máy chủ ý 3 |
| Bản 0.1 giả định một phiếu nhiều ngăn và tình trạng quyết định ngăn: sai với mã | chặn | bỏ ở bản 0.2 |
| Thiếu ngăn Chờ kiểm, kho cũ chưa xếp ba cấp, phiếu nháp cũ ở ngăn | nên sửa | mục 5, mục 6 giao diện ý 1 |
| `defectTransfer`, `quickConfirm`, `pickDefectReasonCode` đoán theo ô Kho | nên sửa | mục 6 giao diện ý 1 |
| Trả hàng giữ hộ thiếu ô chủ hàng ở dòng | nên sửa | để đợt sau, mục 5 |
| Kho có hai ngăn cùng loại thì chỉ lấy ngăn đầu | nên sửa | dò DB dev trước khi lập trình |
| Bài kiểm còn thiếu (migration, từng loại, không ghi đè, Kho cảng, luật 33, 35, kiểm kê ngăn Lỗi) | | thêm vào mục 7 khi lập trình |

## 11. Tiến độ lập trình

**Máy chủ xong 19/12/2026** (bao-CR-810): migration `stock825` thêm hai cột và điền theo bảng mục 5; `/stock/reasons` trả hai cột;
`source_sub_kind` ở `StockDocCreate` / `StockDocUpdate`; `warehouse_tree.resolve_doc_bin`; `doc_service.apply_reason_bins` chạy
trước `route_via_transit`; phản hồi phiếu thêm `warehouse_site_id`, `to_warehouse_site_id`; luật 40 (cảnh báo) cho ý 4 mục 6. Bài
kiểm `test/backend/test_ngan_theo_loai_nhap_xuat_cr810.py`. Hợp đồng cho giao diện ở `doc/erp/kho/tai-lieu-ky-thuat/api.md` mục 2.

Điểm tự quyết khi lập trình:

- Ngoài hai điều kiện ở mục 6 ý 3, máy cũng suy ngăn khi giao diện gửi `source_sub_kind` (đổi riêng ô Lấy từ), và khi phiếu chuyển
  của loại có ngăn đến đang thiếu kho nhận. Lúc tạo phiếu, `reason_id` không tính là *vừa đổi*: phiếu lập sẵn ngăn (chuyển hủy, sao
  chép) giữ ngăn.
- Loại có ngăn đến: kho đến GỬI LÊN trống hoặc cùng kho vật lý là chuyển trong một kho; kho đến cũ đang lưu không tính.
- Giữ ngăn đang lưu khi cùng kho vật lý và cùng loại ngăn (kho có hai ngăn cùng loại thì không nhảy về ngăn đầu).
- Màn quản trị sửa hai cột: lúc viết mục này chưa có; đã làm cùng ngày 19/12 (`PATCH /api/stock/reasons/{id}`, màn
  `/inventory/reasons`, khóa 19 loại máy gọi đích danh).

**Giao diện xong 19/12/2026:** ô Kho / Kho đến chỉ kho vật lý chia nhóm có màu, ô Lấy từ / Đưa vào, ô Tình trạng và Tình trạng
nhận chỉ xem ở phiếu xuất, chuyển, điều chỉnh.

## 12. Đã rút sang tài liệu phân hệ

| Ý | Nằm ở |
|---|---|
| Chức năng cho người dùng, bảng ngăn mặc định, ví dụ hai phiếu trả nhà cung cấp | [01 CN-KHO-20, 21, 22](../../chuc-nang/01-yeu-cau-chuc-nang.md) |
| Cách lập phiếu chuyển, chuyển trong một kho, chuyển chờ hủy, câu hay hỏi | [06 HDSD](../../chuc-nang/06-hdsd-chuyen-kho-chuyen-huy-in-phieu.md) mục 1.1, 2 |
| Luật cho người viết mã (seed không cập nhật loại cũ, suy ngăn trước `route_via_transit`, không ghi đè ngăn đặt sẵn, khóa loại gọi đích danh) | [thiết kế phần mềm mục 11](../../tai-lieu-ky-thuat/06-thiet-ke-phan-mem.md#11-loại-nhập-xuất-quyết-định-ngăn) |
| Đường API | [api.md](../../tai-lieu-ky-thuat/api.md) |

Còn để sau: trả hàng giữ hộ (cần ô chủ hàng ở dòng phiếu xuất); chữ phụ đếm hàng Lỗi / Giữ hộ ở từng kho trong ô Kho.
