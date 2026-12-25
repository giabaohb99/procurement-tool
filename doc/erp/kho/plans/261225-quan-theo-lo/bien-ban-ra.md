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

## Bản 0.2: đọc lại phần đổi (bcf3af51f), ĐẠT CÓ SỬA nhỏ, lập trình được sau khi thêm ba câu

Agent 4 đọc phần đổi của plan (chưa đọc kỹ từng dòng phiếu kiểm L0 đến L18), đối chiếu thêm với mã ở `5624aab09`.

| Điểm | Bản 0.2 | Kết quả |
|---|---|---|
| P1, P2 | `ensure_lots` không đổi; `settle_new_lots` đặt trạng thái trong `_post_once` lúc xác nhận, theo `lot_qc_status` của dòng; mọi lối tạo lô có dòng riêng trong bảng; `condition = 4` đổi ở máy chủ | Đạt, trừ điểm Q1 |
| P3 | *Kiểm lúc giao* (`qc_result`) và *Kết quả kiểm nghiệm* (`lab_note`), hai ô không tự đổi nhau | Đạt |
| P4 | KB16 gom thêm theo **trạng thái lô** thay vì `lot_id` | Đạt: ngăn chỉ phụ thuộc trạng thái lô (cùng kho, tình trạng, chủ hàng), nên gom theo trạng thái cho cùng kết quả mà ít nhóm hơn. Dòng sổ không lô (`lot_id` trống) nối ngoài ra trạng thái trống, phải coi là Dùng được |
| P5 | Gộp ngăn Chờ kiểm cũ trước đợt 2; *Không đạt* quét cả ngăn đó | Đạt |
| P6 | Bước 1 commit trước khi khóa; bước 2 mỗi cặp công ty và ngăn một giao dịch, khóa lô tới khi phiếu vào sổ, phiếu bị chặn thì lùi cả giao dịch; tách `after_confirm` | Đạt, thêm điểm Q2 |
| P7 | `stock_lot` khai PUBLIC, phạm vi đo bằng `stock` qua `_check_lot_scope`; Lab ghi qua `PATCH /lots/{id}/lab` | Đạt. Khóa quyền mới nhớ khai đủ bảy sổ (skill them-entity-moi) |
| 13 chỗ sót | Đã vào bảng 6.3 | Đạt |

### Bốn điểm Agent 6 tự thêm

| # | Điểm | Nhận xét |
|---|---|---|
| 1 | Đổi lô, gộp lô: lô mới theo lô đi | Đúng hướng, nhưng còn hở: xem Q3 |
| 2 | Xét *còn phiếu đang hiệu lực* thay vì *có dòng sổ* | Đúng (ca hủy lần nhận rồi nhận lại). Nhưng câu đọc này đang chạy sau nhiều lần đọc thường: xem Q1 |
| 3 | Thứ tự khóa phiếu, lô, dòng tồn, seri, ĐMH; phiếu xuất chạm khóa lô qua khóa ngoại sau dòng tồn | Đúng là ngược chiều với bước 2 và `settle_new_lots`; ca này hiếm, vòng làm lại đủ. Chấp nhận, miễn vòng làm lại ở bước 2 lùi trọn giao dịch rồi mới thử lại |
| 4 | Máy né lô dời từ đợt 1 sang đợt 2 | Đúng, tránh lúc phiếu báo thiếu mà màn ghi đủ |

### Phải thêm trước khi lập trình

| # | Điểm | Đề nghị |
|---|---|---|
| Q1 | `settle_new_lots` khóa lô rồi xét *còn phiếu khác đang hiệu lực*. `_post_once` đã đọc nhiều lần trước đó nên, ở REPEATABLE READ, câu xét này đọc ảnh chụp cũ. Hai phiếu nhập cùng một lô mới xác nhận gần nhau: phiếu sau chờ khóa lô, tới lượt vẫn không thấy phiếu trước, nên đặt lại trạng thái theo lựa chọn của mình. Cùng loại T1 | Câu xét phiếu đang hiệu lực dùng đọc có khóa (`with_for_update(read=True)`), hoặc đặt dấu ngay trên dòng lô (đã khóa nên luôn đọc bản mới nhất) |
| Q2 | Bước 2 lập phiếu chuyển hàng của lô **đã là Lỗi**. Nếu khi lập trình luật 7 hoặc phần kiểm tồn đổi sang trừ lô Lỗi khỏi số dùng được, chính phiếu dời hàng sẽ bị chặn vì *không còn hàng dùng được* | Ghi rõ: luật 7 vẫn so với số thật của lô ở ngăn, không trừ theo trạng thái lô; chỉ việc máy **tự chọn** lô (`_LotStock.take`) mới né. Thêm một bài kiểm: Không đạt dời được hàng khi lô đã Lỗi |
| Q3 | Gộp lô **vào một lô đã có** (lô đích đã có phiếu hiệu lực, giữ trạng thái của nó) cho phép gộp lô Chờ kiểm vào lô Dùng được để lách cổng. Gộp hai lô đi khác trạng thái thì luật *lấy Chờ kiểm* chưa xét Lỗi | Lô đích lấy trạng thái **xấu nhất** trong các lô đi và chính nó (Lỗi, rồi Chờ kiểm, rồi Dùng được), hoặc chặn gộp lô khác trạng thái. Thêm vào phiếu kiểm |

Nhỏ: mỗi giao dịch ở bước 2 phải bắt đầu bằng câu khóa lô, không đọc gì trước đó, thì phần đọc *số còn lại* mới là số mới nhất. Ghi một câu.

## Rà mã đợt 1 máy chủ 2b3684ce7 (M1–M3, Agent 5, 25/12): ĐẠT, một điểm nhỏ

Agent 4 đọc `report_service.py` (`_lot_no_filter`, `F_LOT_NO`, `build_ledger`, `build_lots`), `lot_controller.get_lot`, `receiving_service.CHANGE_LABELS`;
chạy lại `test_kho_loc_so_lo_cr810.py` và `test_nhat_ky_lan_giao_cr810.py`: 8 đạt.

- M1: lọc trong SQL theo `lot_id IN (lô có số khớp)`, nên hàng không lô tự rơi; thoát `%`, `_`, `\` dùng chung `serial_lookup._escape_like`.
  KB02: điều kiện vào `keys` trước khi cộng đầu kỳ, và khóa cộng dồn đã có `lot_id`, nên *Tồn sau giao dịch* đúng theo từng lô. KB05: có số
  lô thì dòng Không lô không hiện dù bật *Gồm hàng không lô*, đúng hợp đồng.
- M2: `first_doc_date` lấy `min(doc_date)` của dòng sổ trong phạm vi `stock.read` của người gọi; không thấy dòng nào thì null, giao diện ẩn
  nút (G2). Không lộ ngày của kho ngoài phạm vi.
- M3: nhãn nhật ký `qc_result` thành *kiểm lúc giao*; bài nhật ký lần giao sửa theo.

Điểm nhỏ (không chặn): ô *Số lô* khớp một phần, nên nút *Xem mọi phiếu của lô* (G2, gửi `product_id` + `lot_no`) mở lô KT-01 thì KB02 hiện
cả lô KT-010, KT-011 của cùng mã nếu có. Hiện dữ liệu ít nên chấp nhận; nếu muốn chặt thì G2 gửi thêm `lot_id` và máy chủ nhận tham số đó
(khớp đúng một lô). Phiếu kiểm L18 nên dùng số lô không là đầu chuỗi của lô khác.
