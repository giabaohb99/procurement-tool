# Biên bản rà thiết kế quản theo lô

Bản 0.1, 25/12/2026, Agent 4 rà [plan.md](plan.md) bản 0.1 (dfb04384d, mục 8 theo 701f2d2ff) với mã nguồn erp-v2. Một agent rà riêng đọc
mã; Agent 4 kiểm lại ba điểm nặng (P1, P4, P6). Chưa chạy thử gì; số đếm dev ở mục 8 không kiểm lại.

## Kết luận: ĐẠT CÓ SỬA, sửa plan trước khi lập trình

Hướng đi dựa đúng vào mã hiện có, phần lớn số dòng plan dẫn đều khớp. Bảy điểm phải viết rõ thêm ở bản 0.2, không phải đổi hướng.
Migration nằm ở `backend/migrations/versions`.

## Đã đối chiếu, đúng với mã

- Mục 5: chia lô dồn phần thiếu vào lô cuối rồi luật 7 chặn (`lot_service.py:290-294`, `posting_service.py:604-607`); quét seri giữ lô của
  seri; né lô chỉ khi lấy từ ngăn Dùng được (`lot_service.py:167`); trả nhà cung cấp lấy lô theo dòng gốc.
- Mục 6.2: `balance_bucket` (`warehouse_tree.py:56-65`), các dòng `stock_matrix`, `report_controller:257`, `_line_bucket`, hai hàm thứ tự
  lô, lọc ở `_LotStock.take`, bẫy `ordered[0]` ở cả hai hàm chia lô, `refresh_auto_lots` chỉ chia lại khi lô thiếu, số luật 44 còn trống,
  KB02 lọc theo `lot_id` trong khóa, Trợ lý đang bỏ số lô (`stock_draft_tool.py:492`), gỡ `qc-done-dialog` và công tắc `qcDone`.
- Mục 6.3: phiếu TO_DEFECT loại Phát hiện lỗi, luật 32 bắt ghi chú, luật 21 không áp cho phiếu chuyển vào Lỗi, phiếu máy không hủy tay
  được, `four_eyes_cancel_error` (chỉ khi bật `stock_distinct_confirmer`), phạm vi như `_check_lot_scope`.
- Mục 7: `stock.write` gồm sửa số lô, ngày; `stock.approve` mở ghi lùi ngày; khóa `stock_lot` chưa có (thêm phải khai bảy sổ).

## Phải sửa trước khi lập trình

| # | Điểm | Đề nghị |
|---|---|---|
| P1 | Trạng thái lô đặt trong `ensure_lots`, mà hàm này **tự commit** (`lot_service.py`, cuối hàm) lúc lưu nháp, lúc bấm *Tạo lô* và trước khi phiếu nhận được xác nhận (`receiving_service.py:932`). Nháp bỏ dở, phiếu bị chặn, hoặc thủ kho đổi Tình trạng sau khi đã tạo lô, thì trạng thái cũ dính vào mọi lần nhận sau của số lô đó. Plan ghi *lô của nháp bỏ dở không ảnh hưởng số nào*: sai | Đặt trạng thái lúc xác nhận phiếu nhập đầu tiên của lô, hoặc cho ghi đè khi lô chưa có dòng sổ kho |
| P2 | Chưa nói trạng thái đi theo đường nào ở **mọi** lối tạo lô: `POST /lots` (`lot_controller.py:35`, hộp chọn lô ở phiếu nhập kho), Trợ lý (`stock_draft_tool.py:875`), nạp tồn đầu (`opening_import.py:266`); plan chỉ nêu `ReceiptLotIn`. Ô *Tình trạng* ở hộp Ghi lần nhận là **một ô cho cả lần nhận** (`receiving_schema.py:54`), trong khi một lần nhận có nhiều lô | Chốt ô ba lựa chọn nằm ở dòng lô hay ở lần nhận; ánh xạ thế nào để không thành `condition = 4` |
| P3 | Hộp nhận đã có ô **Kết quả kiểm** (`qc_result`: Đạt / Thiếu / Lỗi; gõ Lỗi thì lần giao thành Lỗi, `delivery_service.py:251`). Thủ kho gõ Đạt ở đó trong khi lô vẫn Chờ kiểm là chắc chắn lẫn. Plan cũng chưa nói *Kết quả kiểm* của Lab là ô `lab_note` (255 ký tự) đang có hay ô mới | Đặt tên khác nhau và nói rõ quan hệ giữa hai ô; nói rõ cột |
| P4 | KB16 *Tính đến ngày*: `_value_moves_after` (`report_service.py:1307-1330`) gom theo kho, công ty, tình trạng, **không** có `lot_id`. Đổi luật ngăn theo lô thì phần trừ ngược vẫn chia theo ngăn, cột Dùng được / Chờ kiểm của ngày cũ sai | Gom thêm `lot_id`; ghi rõ dùng trạng thái lô hôm nay cho ngày cũ |
| P5 | Kho còn ngăn Chờ kiểm cũ (1 trên 22): *Đạt* không lập phiếu thì hàng kẹt ở ngăn đó; *Không đạt* chỉ quét ngăn Dùng được nên sót hàng ở ngăn này | Gộp ngăn trước đợt 1, hoặc cho hai nút lập phiếu từ ngăn đó |
| P6 | Bước 2 của mục 6.3 gọi `post_stock_doc` trực tiếp. Hàm này không làm các việc đường xác nhận thường làm sau commit (`controller.py:597-616`: `po_receipt_sync.after_doc_saved`, `approval_bridge.start_review`, ghi nhật ký). Khóa lô nhả ngay ở commit bước 1, nên bấm trùng sẽ lập phiếu trùng; phiếu bị chặn thì còn lại nháp rác. Bài kiểm *hai người bấm cùng lúc* chưa có cơ chế bảo đảm. Lưu ý thêm: MySQL chạy REPEATABLE READ, xem T1 ở [biên bản rà gộp](../../kiem-thu/261225-bien-ban-ra-gop.md) | Tách hàm dùng chung với đường xác nhận thường; giữ khóa tới hết bước 2 hoặc thêm dấu một lần; đọc lại sau khi khóa trong giao dịch mới |
| P7 | Quyền của Lab: `PATCH /lots/{id}` đòi `stock.write` cho mọi ô (`lot_controller.py:137`); KB05 và `GET /lots/{id}` đòi `stock.read` (`report_controller.py:361, 388`). `StockLot` không có công ty, nên khóa `stock_lot` phải trỏ bảng nào để lọc phạm vi đính tệp thì chưa rõ | Chỉ rõ Lab ghi kết quả bằng đường nào, xem KB05 bằng khóa nào (và có ý định cho Lab thấy mọi màn tồn không), `stock_lot` trỏ bảng nào |

## Bảng 6.2 còn sót (nhỏ, thêm vào bảng)

| # | Chỗ | Vì sao |
|---|---|---|
| 1 | `report_service.py:819-870` KB08 tồn ở nơi gia công | Chia ngăn theo `condition`, không qua `balance_bucket` |
| 2 | `stock_matrix.py:807-818` `_sub_stock` | Lọc Lỗi / Chờ kiểm theo loại ngăn; `pending_qc_items` ghi cứng 0 |
| 3 | `stock_matrix.py:989, 1004` `build_lookup` và `stock-lookup-page.tsx:81-85` | Lọc *Chỉ Lỗi* theo `sub_kind`, lô Lỗi chưa dời ngăn không hiện |
| 4 | `item_detail.py:30` `_KPI_SUM` | Không có số chờ kiểm; Dùng được + Lỗi sẽ không bằng Tồn |
| 5 | `report_service.py:596, 622, 1365` KB05 | Ô lọc `unusable`, cột `is_usable` phải thành *Trạng thái lô* |
| 6 | `report_service.py:736` KB06 và ô Tình trạng ở `site-stock.ts`, `stock-matrix.ts` | Chữ *đang chờ kiểm* ở mục 4 chưa có chỗ |
| 7 | `report_overview.py:78-84` | `key_of[kind_label]` lỗi nếu KB15 ra nhãn khác |
| 8 | `stock-doc-line-fields.tsx:478`, `utils/receipt-route.ts:25-39` | Ô Tình trạng phiếu nhập chỉ có Dùng được / Lỗi |
| 9 | `report_controller.py:247-275` `/balances` | Phải trả trạng thái lô để hộp chọn lô gắn nhãn |
| 10 | `stock_draft_tool.py:557-559` `_pick_stock` | Báo *không còn tồn khớp* mà không nói còn hàng ở lô bị giữ |
| 11 | `stock_matrix.py:864-880` | Hàng chờ kiểm đang vận chuyển vẫn tính *đang tới* để bù thiếu |
| 12 | `site-stock-panel.tsx:442` | Tiêu đề *Tồn tại kho* ghi *gồm Lỗi*, phải thêm Chờ kiểm |
| 13 | `report_service.py:1179-1201` | `_line_bucket` có bản chép thứ ba ở `_value_moves_after` (xem P4) |

## Nhỏ khác

- `item_serials.py:59` không cần đổi: chỉ so với `COUNTED_BUCKETS`, mà Chờ kiểm và Lỗi đều nằm trong đó.
- Cột `track_lot` đã có (`product/model.py:69`); chỉ thêm ô trên form mã và sửa chỗ tạo mã để mã mới bật sẵn.
- Luật 14 hiện chỉ xét phiếu xuất và cờ `is_usable` (`rules.py:333-338`), dùng `elif` nên lô vừa hết hạn vừa chờ kiểm chỉ ra một câu, chưa
  xét phiếu điều chỉnh giảm. Khai luật 44 vào `RULE_TITLES` và bảng tệp 01 mục 7.
- Mục 5 *nháp cũ, lô vừa thành Lỗi thì máy chọn lại*: lô do người chọn mà hàng đã sang ngăn Lỗi thì luật 7 **chặn**, không chỉ cảnh báo.
- `StockCondition` có thêm số 3 *Thu hồi* (`product_codes.py:70-73`): nên một bộ mã riêng cho trạng thái lô; cột có `server_default`;
  PATCH thôi nhận `is_usable`, sửa hai bài kiểm cũ (`test_kho_lo_chon_theo_han_cr810.py:356`, `test_kho_lo_cum_c_cr810.py:105`).
- `GET /lots/{id}` hiện chỉ trả thông tin lô (`lot_controller.py:93-101`); plan cần thêm kho, số, phần chưa vào Lỗi.
- Chạy lùi migration làm Lỗi và Chờ kiểm cùng về `is_usable = 0`. Đợt 1 có lúc luật 7 báo thiếu trong khi màn vẫn ghi đủ: ghi là tạm thời.
- Ví dụ mục 3.5 ghi *còn 0* nhưng ngăn Lỗi vẫn còn 420; KB02 bắt buộc ô Từ ngày (`report_service.py:1351`).

## Theo vai người dùng

- **Thủ kho**: mã theo dõi lô mà thiếu số lô thì hàng vẫn tính dùng được, chỉ có nhắc; dev có 57 trên 65 dòng tồn không lô, nên cổng chờ
  kiểm dễ bị lách. Nêu rõ cho chủ dự án ở câu 1 mục 11. Hủy lần nhận sau khi lô đã Không đạt: luật 7 chặn, phải hủy phiếu Phát hiện lỗi
  trước, do người khác người bấm; plan chưa nói. Nhận thêm vào lô đang Chờ kiểm mà chọn Dùng được: cần câu nhắc. Nhận thêm vào lô đang Lỗi:
  nên xếp thẳng vào ngăn Lỗi.
- **Quản lý sản xuất**: không có chuông khi có lô mới chờ kiểm. Hộp xem trước *Không đạt* phải nói cả phần **đã xuất cho sản xuất** từ lô đó.
  *Kiểm lại đạt* cần lập hoặc hủy phiếu kho: nói rõ người này có quyền ở kho đó không. Nút trên KB05 tác động lên cả lô ở mọi kho: hộp ghi rõ.
- **Lab**: chỉ cần sửa đúng ô kết quả và đính tệp, nhưng hộp chi tiết lô hiện cho sửa mọi ô theo `stock.write` (`stock-lot-dialog.tsx:102`).

## Phiếu kiểm

Plan chưa có phiếu kiểm tay. Viết sau bản 0.2, gồm ít nhất: lô Chờ kiểm không được máy chọn khi xuất; Không đạt khi một phần đã xuất; hai
người bấm Không đạt cùng lúc chỉ ra một bộ phiếu; hủy lần nhận sau khi lô Không đạt; KB16 tính đến một ngày trước khi đổi trạng thái.
