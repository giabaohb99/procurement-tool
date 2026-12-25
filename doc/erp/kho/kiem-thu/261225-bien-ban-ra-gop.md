# Biên bản rà gộp phần còn lại của ngày 24/12/2026

Bản 0.1, 25/12/2026, Agent 4 (quản lý kiểm thử). Theo luật ba cỡ việc 24/12: việc nhỏ và vừa đẩy trước, rà sau. [Biên bản
24/12](261224-bien-ban-ra-gop-cuoi-ngay.md) đã rà 9 commit; biên bản này rà các commit **mã** còn lại đẩy ngày 24/12 (không tính
commit chỉ có tài liệu, ảnh, seed HDSD).

## 1. Phạm vi và người rà

| Nhóm | Người rà | Số commit | Ghi chú |
|---|---|---|---|
| Giao diện của Agent 2 | Agent 4 (qua một agent rà riêng, Agent 4 kiểm lại điểm nặng nhất) | 7 | |
| Công cụ AI, Trợ lý và lỗi nhỏ Kho của Agent 3 | Agent 5 | 24 | Xong: 6 điểm cần sửa (T1 đến T6), 4 nhỏ |
| Máy chủ Kho, nhận hàng, dọn bài kiểm của Agent 5 | Agent 3 | 12 | Xong: 4 điểm cần sửa nhẹ, 5 nhỏ |
| Không tính lại | | | 9 commit của biên bản 24/12; 0fe85b6fa, eaab5ad53 (Agent 3 đã rà 24/12); commit duoc-CR (khu của Được); bộ soát local của Agent 4 |

## 2. Giao diện của Agent 2

vitest thư mục assistant và màn Mã chưa có đơn vị: 15 tệp, 135 bài, đạt hết.

| Commit | Nội dung | Kết luận |
|---|---|---|
| 418506753 | Giao diện màn Mã chưa có đơn vị | Đạt (một điểm chưa chắc n4) |
| 50eff705c | Hộp xác nhận Ghi đơn vị nói phần đã chọn trong bao nhiêu mã khớp lọc | Nhỏ (n1) |
| 78de36e8d | Sửa U1, U4, U5 màn Mã chưa có đơn vị | Nhỏ (n2) |
| ffc0e6911 | Sửa lỗi kiểm dev lượt 2 màn Mã chưa có đơn vị | **Cần sửa nhẹ** (R2) |
| e81b2ee7f | Lỗi gửi câu (429) hiện cố định trên ô nhập Trợ lý | Nhỏ (n3) |
| 264dfc15b | Sửa R1, R2, N1 đến N6 biên bản 24/12 (thẻ phiếu kho, hộp duyệt, hiện menu) | Đạt |
| 71674ad42 | Thẻ phiếu kho cho bấm lại khi mất mạng; trang /assistant hiện lại thẻ đã dùng | **Cần sửa** (R1) |

| Mã | Tệp | Điểm |
|---|---|---|
| R1 | `assistant/pages/assistant-page.tsx` (ReplyOffers `update={updateOffer ?? recallConversationOffer(activeId)}`), `assistant-widget.tsx:269` | Dựng lại **mọi loại** thẻ đã nhớ của hội thoại, nhưng chỉ thẻ Lập phiếu nháp và Xác nhận vào sổ đọc `recallProposalResult`. Bấm Duyệt trên thẻ duyệt ở bong bóng rồi Mở toàn trang thì thẻ hiện lại với nút sáng; bấm lần hai máy chủ báo *không còn chờ duyệt*. Thẻ Sửa phiếu có thể ghi lần nữa (chưa chắc, tùy máy chủ). Sửa: chỉ dựng lại thẻ phiếu kho, hoặc cho các thẻ kia nhớ kết quả theo mã ký. Lượt kiểm 7 dòng D3g canh chỗ này |
| R2 | `inventory/pages/unit-suggestion-page.tsx:191` | `warned = summary.one - picked.total`: dòng đếm bỏ qua ô Kiểu dòng, còn Chọn nhanh gửi kind. Lọc Kiểu dòng = Nhiều đơn vị, Chọn nhanh (0), tick tay 2 dòng, Ghi: hộp báo *2.700 mã một đơn vị có cảnh báo đóng gói không được chọn nhanh*, sai |
| n1 | `unit-suggestion-page.tsx` | quickInfo không xóa khi đổi bộ lọc: hộp xác nhận nói số mã khớp theo bộ lọc cũ |
| n2 | `shared/ui/dialog.tsx:55` | Mặc định `closeLabel = 'Close'`: mọi hộp ngoài ba hộp đã truyền *Đóng* vẫn đọc tiếng Anh cho máy đọc màn hình. Việc *Close toàn ứng dụng* đang gác, A1 quyết |
| n3 | `assistant-widget.tsx:107`, `assistant-page.tsx:86` | Đổi hội thoại không gọi `sendMessage.reset()`: khung lỗi đỏ còn ở hội thoại mới. Bài kiểm chưa thử bong bóng và trang có truyền câu lỗi vào không |
| n4 | `inventory/hooks/use-unit-suggestions.ts:41` | Chưa chắc: ghi đơn vị xong chỉ làm mới khóa unit-suggestions; màn Sản phẩm / Kho có thể còn đơn vị cũ tới khi tải lại |

Đã gửi Agent 2 và A1 lúc 25/12 sáng. A1 quyết: Agent 2 sửa R1, R2 như việc nhỏ. n2 gộp vào việc *đổi Close toàn ứng dụng*: A1 đã mở việc này và giao Agent 2 sáng 25/12.

**Máy chủ có chặn bấm lại không (cho R1):** Agent 4 đọc mã ngày 25/12.
- Sửa phiếu: `update_tool.confirm_update` so dấu trạng thái `_state_sig` (`update_tool.py:1007`). Đã ghi một lần thì giá trị lệch dấu, máy trả 409 *Đề xuất này đã dùng rồi, hoặc phiếu đã đổi sau lúc đề xuất*, không ghi.
- Duyệt: `approval_action_tool.py:257` trả 409 khi phiếu đã đổi trạng thái hoặc sang chặng khác.
- Agent 3 xác nhận (25/12):
  - Sửa phiếu không có ca bấm lại làm đổi dữ liệu lần hai: ops chỉ add / remove / set_qty theo giá trị tuyệt đối. Ca lọt duy nhất là đề xuất đặt đúng giá trị đang có: lần hai qua nhưng ghi lại giá trị cũ, chỉ có thể thêm một dòng nhật ký trùng.
  - Duyệt: chặng nhiều người duyệt có thể chưa đổi dấu, nhưng `pending_task_of` không còn việc chờ của người đã duyệt nên trả 404.
  - **Thẻ Lập bộ tài khoản (cr435) KHÔNG chặn**: bấm lại là ghi lần hai, ghi đè vai trò. Đã có sổ BM-037 (Thấp, đang mở) và việc để sau TRO-LY-XAC-NHAN-MOT-LAN-DE-SAU-2412-1; Agent 6 đang thiết kế cách sửa.
- Kết luận:
  - Với thẻ Duyệt và Sửa phiếu, R1 không gây ghi đôi.
  - Với thẻ Lập bộ tài khoản, R1 làm BM-037 **dễ gặp hơn**: nút sáng lại sau khi chuyển bong bóng sang toàn trang.
  - Đề nghị Agent 2 sửa R1 theo hướng **chỉ dựng lại thẻ phiếu kho** cho tới khi BM-037 sửa xong.

## 3. Công cụ AI, Trợ lý và lỗi nhỏ Kho của Agent 3 (Agent 5 rà)

Agent 5 tự rà 3252d02dd, 5709556ac, 70535893e, 7380127bd; 21 commit còn lại giao hai agent phụ rồi tự kiểm lại các điểm Cần sửa. Agent 4
kiểm lại hai điểm nặng nhất (T1, T2).

| Commit | Nội dung | Kết luận |
|---|---|---|
| 3252d02dd | confirm-update chạy ở ERP khi tách dịch vụ AI | Đạt (nhỏ n10) |
| 5709556ac | Thẻ lập phiếu / xác nhận phiếu kho dùng một lần | **Cần sửa** (T1) |
| 70535893e | Duyệt phiếu kho, xác nhận phiếu Nháp qua Trợ lý, cổng MCP | Đạt |
| 7380127bd | draft_stock_doc soạn phiếu kho Nháp | Đạt: gọi thẳng hàm route nên bỏ qua Depends, nhưng `ctx.can` create và `_ensure_in_scope` vẫn chạy |
| 263da8486 | Công ty theo kho, tìm kho theo tên | **Cần sửa** (T3) |
| f21bf25ad, 7933e5993, aef767702 | Đúng công ty và dòng tồn; phiếu nhập luôn hỏi; công ty theo tồn | **Cần sửa** (T2); nhỏ n11 |
| d783006fa | Lượt 4b: câu máy dựng, đối chiếu số lô | **Cần sửa** (T4) |
| aa957aea7 | Lượt 4: câu cố định khi có thẻ | Nhỏ (n12) |
| 06e896889 | Bài kiểm chế độ tách C1, câu dặn D1 | Nhỏ (n10) |
| 0af40e224, 63a34361f, 3401dde94, 94abd14c4, 1ebc34bb1, 1335187e0, ab8893dd6, 8c2c0d7cc | | Đạt (ab8893dd6: danh mục cẩm nang trong lời nhắc từ khoảng 1.500 lên 3.800 ký tự, chỉ tốn token) |
| 642333544, d273d44ef, d7c4a0e75 | N24, N25, N3 | Đạt |
| 31336755f | N1, N2 | Nhỏ (n13) |
| 9795e94b3 | N20 ô ngày chọn tháng năm | **Cần sửa** (T5) |
| ad366c128 | N22, N23 cột Còn của lô | **Cần sửa** (T6) |

| Mã | Tệp | Điểm |
|---|---|---|
| T1 | `assistant/tools/stock_draft_tool.py:880-886`, `_used_proposal` `:827` | Khóa dòng người dùng rồi tra dấu bằng **câu đọc thường**. DB không đặt mức cô lập nên MySQL chạy REPEATABLE READ mặc định; giao dịch đã đọc từ đầu request (bước dựng phiếu), nên lần bấm thứ hai chờ xong FOR UPDATE nhưng vẫn đọc nhật ký theo ảnh chụp cũ, không thấy dấu của lần một: **hai phiếu**. Agent 4 đọc lại mã: đúng. Sửa: `_used_proposal` đọc có khóa (`with_for_update`), hoặc commit trước khi lấy khóa. Nhỏ: chuỗi `nonce=...` nằm trong câu nhật ký thao tác người dùng xem được; xác nhận phiếu (stock_confirm) không khóa nên bấm đồng thời thì lần sau nhận lỗi thay vì `already_done` (không ghi đôi vì route kiểm trạng thái) |
| T2 | `stock_draft_tool.py:609-610` | `build` gọi `_company` **trước** `_check_warehouse`. Gõ mã kho ngoài phạm vi thì câu lỗi lộ tên kho và tên các công ty đang có tồn (*chưa gắn công ty và đang có tồn của 2 công ty (IDA, ...)*), đáng lẽ chỉ là *Không thấy kho*. Cùng lỗi ở nhánh phiếu nhập (gợi ý công ty có tồn) và khi gửi công ty lạ ở kho có công ty. Agent 4 đọc lại thứ tự gọi: đúng. Sửa: kiểm phạm vi kho trước khi đoán công ty; bài kiểm kho ngoài phạm vi cho ba ca (phiếu nhập, xuất có tồn nhiều công ty, xuất có gửi công ty) |
| T3 | `stock_draft_tool.py:260-261` | Tìm kho theo tên lọc bằng `is_warehouse_allowed(công ty quản kho)`; kho chưa gắn công ty ra công ty 0, nên thủ kho có phạm vi gắn công ty gõ *Cần Thơ* nhận *Không thấy kho*, gõ mã kho thì qua. Dev 22/23 kho chưa gắn công ty. Bài kiểm chỉ dùng kho có công ty |
| T4 | `stock_draft_tool.py` `_from_user_text` | Đọc 6 tin cũ của người dùng: lượt 1 hỏi tồn lô L2024 của SP01, lượt 2 *xuất 3 cái SP02* thì máy gán lô L2024 cho SP02 rồi báo lỗi, hoặc gắn nhầm nếu SP02 có lô trùng số. Sửa: chỉ đối chiếu câu hiện tại |
| T5 | `frontend-v2/src/shared/ui/date-picker.tsx:118` | Khóa khoảng năm ±30: hạn dùng 01/01/2060 mở lịch ở 12/2056, ngày đang chọn không hiện, ô năm không có 2060. Sửa: nới khoảng để bao cả ngày đang chọn |
| T6 | `inventory/components/stock-doc-line-fields.tsx:259` `lotQtyTakenElsewhere` | (a) Cộng `other.qty` thô thay vì số theo đơn vị tồn: dòng A lấy lô B0910 2 Thùng × 24 thì dòng B vẫn hiện Còn 120, đúng là 72. (b) Dòng chưa chọn lô bị trừ vào *Không lô*, trong khi máy chủ tự lấy lô hạn gần nhất. Bài `stock-lot-picker.test.tsx:96` đang chốt kết quả sai (*Không lô* Còn -10). N23 đúng nhưng thiếu ca giữ số đã gõ |
| n10 | `test_nut_xac_nhan_che_do_tach_cr810.py` | Bài tự dựng app, không import `main.py`: đổi thứ tự router ở `main.py` thì bài vẫn xanh |
| n11 | `stock_draft_tool.py` | Lúc bấm, `_pick_stock` chọn lại dòng tồn: dòng thương hiệu trên thẻ về 0 mà còn đúng một dòng khác thì phiếu lặng lẽ lấy thương hiệu khác thẻ. Phiếu kiểm kê cho công ty chưa có tồn sổ bị ép sang công ty đang giữ tồn. `stated()` đòi mã công ty từ 3 ký tự |
| n12 | `assistant/service.py` `_stock_draft_text` | Có thẻ thì câu máy dựng thay cả câu trả lời: câu hỏi gộp (hỏi tồn và lập phiếu) mất phần trả lời tồn |
| n13 | `inventory/pages/stock-item-page.tsx:126` | Chưa có bài kiểm N1, N2. Máy chủ lọc subs theo brand_id: chọn thương hiệu A thì ô chỉ còn A, muốn sang B phải về *Mọi thương hiệu* |

Đã gửi Agent 3 và A1.

## 4. Máy chủ Kho của Agent 5 (Agent 3 rà)

Không có lỗi chặn. Agent 3 chạy lại bài: SQLite 213 đạt (goi_y_don_vi, nhan_hang_ghi_lan_nhan, gia_kho_theo_dmh, seri_cum_9,
pham_vi_thu_mua, pham_vi_luat_bat_bien); MySQL 66 đạt (bốn tệp đầu).

| Commit | Nội dung | Kết luận |
|---|---|---|
| a40bb0e17 | Máy chủ màn Mã chưa có đơn vị | **Cần sửa nhẹ** (S1, S2, S3; nhỏ n5) |
| ba1436613 | Xếp mã có gợi ý lên trước | Đạt |
| 30669b7c4 | Sửa U1, U2, U3 | Nhỏ (n6) |
| b3eca82b7 | Nhận hàng không tự điền đơn vị chứa hàng | Đạt |
| f8008d6e9 | Câu dòng chờ trung tính, lỗi bước lập phiếu gỡ lần giao rỗng | Đạt (nhỏ n7) |
| 923d6d21d | Cảnh báo nhận hàng theo quyền xem giá | Đạt (nhỏ n8); không còn đường nào trả cảnh báo có tiền mà bỏ qua show_value |
| 9e536441d | Luật 13 giá bình quân theo đơn vị tồn (sửa R3 24/12) | Đạt |
| e61b46337 | local_dev_data nạp DB riêng (sửa R5 24/12) | Nhỏ (n9) |
| 46a9c1842 | Bài sổ seri cụm 9 chạy cả SQLite và MySQL | Đạt |
| ff6ef89e4 | Dọn bài kiểm đỏ nhóm 1 | Đạt: bài chặt hơn; hai bài quét mã cr784 trước đây quét thư mục rỗng trong container nên xanh mà không quét gì |
| 0bf71a886 | Dọn bài kiểm đỏ nhóm 2 | **Cần sửa nhẹ** (S4) |
| 319ea59b2 | Dọn bài kiểm đỏ nhóm 3 (job_run/registry.py) | Đạt |

| Mã | Tệp | Điểm |
|---|---|---|
| S1 | `stock/unit_suggest.py` `_last_text` (dòng 193), `build_rows` | Có quyền purchase_order read là hiện số ĐMH của **mọi** đơn, không qua `apply_scope`. Người bị khoanh phạm vi ĐMH (ví dụ chỉ phòng mình) vẫn thấy số, ngày, số lượng ĐMH ngoài phạm vi ở cột Lý do, popup và Excel. Không lộ giá. Agent 4 đọc lại mã: đúng, chỉ xét `viewer.can_po`. Sửa: lấy tập id ĐMH qua `apply_scope`, ngoài tập thì ghi *ngày dd/mm* như người không có quyền |
| S2 | `unit_suggest.py` `_purchases` (dòng 111) | Quét toàn bộ POItem và sổ giá nguồn 1, 3 ở mọi lần gọi, kể cả popup một mã và apply (apply quét hai lần). Dữ liệu prod lớn thì popup chậm. Sửa: khi số mã ít thì lọc `product_code IN` ở SQL |
| S3 | `unit_suggest.py` `parse_import` | `list(sheet.iter_rows())` đọc hết tệp vào bộ nhớ rồi mới so `MAX_IMPORT_ROWS`; một xlsx nén nhỏ có thể bung ra hàng triệu dòng. Sửa: dừng ngay khi vượt trần trong lúc đọc |
| S4 | `test/backend/test_pham_vi_thu_mua.py` (d7) | Miễn trừ **cả tệp** `stock/controller.py` khỏi luật goods_receipt chỉ vì một route `/stock/pack-factors`. Route khác trong tệp đó sau này trả dữ liệu nhận hàng thì bài không bắt. Sửa: miễn theo tên hàm hoặc route |
| n5 | `unit_suggest.py` | Dòng cảnh báo *Mã NCC {item_code}* hiện cả cho người không có supplier read |
| n6 | `unit_suggest.py` `unit_key` | Bỏ dấu bằng NFD nên màn này gộp được *Cá́i* (dấu chồng), còn đường nhận hàng (`unit_by_name` trong `ensure_stock_unit`) coi là không có trong danh mục: hai nơi lệch nhau |
| n7 | `goods_receipt/receiving_service.py` | `ensure_lots` tự commit: bước lập phiếu lỗi thì lô mới tạo vẫn còn (không tồn, lần sau dùng lại được). Lỗi lạ ngoài SyncError / HTTPException vẫn để lại lần giao rỗng |
| n8 | `stock/controller.py:792` | `_can_see_value` gọi một lần cho mỗi cảnh báo (N truy vấn); nên tính một lần |
| n9 | `scripts/local_dev_data.py` | Máy chưa có schema *dego-erp* thì collation rỗng, CREATE DATABASE lỗi; GRANT cho *app@%* lỗi nếu chưa có user. Lỗi rõ, không hỏng dữ liệu |

Đã gửi Agent 5 và A1.

## 5. Việc phải sửa

| Mã | Chủ | Mức | Trạng thái |
|---|---|---|---|
| R1 | Agent 2 | Cần sửa (giao diện; máy chủ đã chặn ghi đôi) | **Đã sửa 2dcab661a**, Agent 4 rà lại Đạt: chỉ thẻ `stock_draft_proposal`, `stock_confirm_proposal` được nhớ theo hội thoại; thẻ khác vẫn hiện ở lượt đang chat, mở toàn trang thì không dựng lại |
| R2 | Agent 2 | Cần sửa nhẹ | **Đã sửa 2dcab661a**, rà lại Đạt: chỉ tính câu cảnh báo khi Kiểu dòng trống hoặc Một đơn vị |
| n1, n3, n4 | Agent 2 | Nhỏ | **Đã sửa 2dcab661a**, rà lại Đạt (số Chọn nhanh gắn bộ lọc; đổi hội thoại gọi `reset()`; ghi đơn vị làm mới khóa inventory và production) |
| n2 | Agent 2 | Nhỏ | Gộp vào việc đổi Close toàn ứng dụng (Agent 2 đang làm) |
| Ghi chú A2 | Agent 2 | Có từ trước | Đóng rồi mở lại bong bóng, thẻ duyệt vẫn còn trong trạng thái của bong bóng (có từ trước 71674ad42). A1 quyết có sửa riêng không |
| T1 | Agent 3 | **Cần sửa** (thẻ có thể lập hai phiếu khi bấm đồng thời trên MySQL) | **Đã sửa 2a3c49551**: `db.commit()` trước câu khóa ở `confirm_stock_draft`, bài MySQL hai phiên (mã cũ ra hai phiếu). Agent 4 đọc mã, đúng. Chưa lên dev; kiểm tay ở lượt 7 phần T |
| T2 | Agent 3 | **Cần sửa** (câu lỗi lộ tên công ty có tồn ở kho ngoài phạm vi) | **Đã sửa 2a3c49551**: `_in_scope_somewhere` kiểm ngay sau khi tìm kho, trước `_company`; kho ngoài phạm vi trả đúng câu của kho không có. Agent 4 đọc mã, đúng |
| T3 | Agent 3 | Cần sửa | **Đã sửa 2a3c49551**: tìm theo tên lọc phạm vi sau khi khớp tên, kho chưa gắn công ty xét từng công ty. Agent 4 đọc mã, đúng |
| T4 | Agent 3 | Cần sửa | Đã sửa 3c686e4ac, Agent 4 rà đạt (mục 9) |
| T5, T6 | Agent 3 (giao diện, A1 có thể chuyển Agent 2) | Cần sửa | Đã gửi |
| S1 | Agent 5 | Cần sửa nhẹ (lộ số ĐMH ngoài phạm vi, không lộ giá) | **Đã sửa db05fa83c**: số ĐMH lọc qua `apply_scope`, ngoài phạm vi chỉ hiện ngày. Agent 4 đọc mã, đúng. Agent 3 rà lại |
| S2 | Agent 5 | Cần sửa nhẹ (hiệu năng prod) | **Đã sửa db05fa83c**: tập mã tới 300 thì lọc ở SQL, kết quả vẫn lọc lại bằng `_code_key`. Agent 3 rà lại |
| S3 | Agent 5 | Cần sửa nhẹ (tệp nhập quá lớn) | **Đã sửa db05fa83c**: đọc từng dòng, dừng khi quá trần. Agent 3 rà lại |
| S4 | Agent 5 | Cần sửa nhẹ (bài canh phạm vi) | **Đã sửa db05fa83c**: miễn trừ theo hàm `get_pack_factors`, không miễn cả tệp. Agent 3 rà lại |
| n5 đến n9 | Agent 5 | Nhỏ | **Đã sửa** db05fa83c (n5), 75b8c19e1 (n6 đến n9); Agent 5 báo 117 và 184 bài đạt. Agent 3 rà lại |

## 6. Rà sau khi đẩy: bộ tài khoản demo Kho 86d4a7016 (A1, bao-CR-822)

Agent 4 rà theo luật việc nhỏ, trọng tâm chốt môi trường. **ĐẠT, không có điểm chặn lượt dựng dev.**

| Điểm | Kết quả |
|---|---|
| Từ chối khi `APP_ENV` là prod | Đúng: `seed_kho_accounts` so `prod`, `production` sau khi bỏ khoảng trắng, chữ thường. Prod đặt `APP_ENV: prod` ở `docker-compose.production.yml:52` |
| `seed_prod.py` không gọi | Đúng; có bài kiểm đọc mã nguồn `seed_prod` để canh |
| Khối bọc lỗi trong `seed.py` | Nằm trong nhánh `SEED_DEMO_ACCOUNTS`, bắt lỗi thì hoàn tác và in câu *Bỏ qua*, không làm `start.sh` dừng |
| Bài kiểm | `test_seed_tai_khoan_kho.py` 8 đạt, có ca prod, production, ` PROD ` không ghi gì |

Ghi chú, không chặn:

- Mật khẩu bằng mã tài khoản, theo quy ước CR-414. Dev mở ra internet và chứa bản sao dữ liệu thật; KHO_QL xem được giá và hủy được phiếu.
  Có từ trước với các bộ tài khoản demo khác; Điều phối cân nhắc khi nào đổi.
- Mỗi lần seed chạy lại, mật khẩu và vai trò ba mã về đúng bản seed. Ai chỉnh tay trên dev sẽ mất (docstring đã ghi).
- `add_keeper` tự commit từng dòng gán kho, nên lỗi giữa chừng có thể để lại một phần dòng gán. Chạy lại là đủ, chấp nhận cho seed demo.


## 7. Rà sau khi đẩy: ba commit Agent 5 chiều 25/12

Agent 4 rà thay Agent 3 (Agent 3 đang làm plan 2, plan 3), chỉ đọc mã, không chạy lại bài kiểm.

| Commit | Kết quả |
|---|---|
| ad3f3e8c6 đường cũ `PATCH /api/warehouses` không đổi công ty, nơi gia công, loại của kho vật lý và ngăn | Đạt. Kho cũ chưa xếp vẫn đổi được; gửi `null` cho kho vật lý đang có công ty cũng bị coi là đổi và bị từ chối, đúng ý |
| 47b071243 báo cáo bài kiểm cả bộ | Chỉ tài liệu, không rà |
| c473d1f53 quy cách nhớ theo nhà cung cấp | Đạt có sửa nhỏ, hai điểm dưới |

| # | Điểm | Đề nghị |
|---|---|---|
| R5-1 | `supplier_factors` và nhóm `product` khi `by_supplier` tính **mọi** phiếu nhập đã xác nhận có `partner_id`, kể cả nhập khác, nhập trả, hàng nơi gia công trả về (`pack_spec.py`, `posted_factor_query` + lọc `doc_type == RECEIPT`). Một phiếu nhập khác gõ sai quy cách sẽ tự áp vào lần nhận ĐMH sau của nhà cung cấp đó. Đây là chỗ Agent 5 tự nêu | Chỉ tính phiếu nhập có loại Nhập mua (`PURCHASE_REASONS`) hoặc nguồn ĐMH; các phiếu khác vẫn vào nhóm gợi ý, không tự áp |
| R5-2 | `GET /pack-factors?po_item_id` không lọc phạm vi ĐMH: dòng ĐMH ngoài phạm vi trả 404 hay 200 tùy có tồn tại, và nhóm `supplier_other` loại đúng nhà cung cấp của đơn nên so hai lần gọi đoán được nhà cung cấp. Lộ ít, cùng loại S1 | Theo luật A1 chốt cho S1: ĐMH ngoài phạm vi (hoặc không tồn tại) thì coi như không biết nhà cung cấp, trả như ĐMH không có mã NCC, không 404 |

ĐMH không có mã NCC thì không bao giờ tự áp quy cách: chấp nhận. Hộp vẫn liệt kê quy cách của các nhà khác để người nhận chọn tay.

**8797593c8 + 773062d29** (dòng CSV *Ngừng* của danh mục kho qua cùng luật với nút sửa): đạt. `deactivate_error` dùng chung cho hai đường, kho vật
lý xét từng ngăn. Nhỏ, có từ trước ở cả hai đường: hàng đang trên đường **tới** kho (phiếu chuyển đã xuất, chưa nhận) nằm ở kho Đang vận chuyển
nên `has_stock_on_hand` không thấy, và phiếu đó không còn là nháp. Đề nghị thêm điều kiện *còn phiếu chuyển đang đi tới kho này*.

**R5-1, R5-2 đã sửa ở b3a10ab1c**, Agent 4 đọc mã: đạt. Chỉ phiếu nguồn ĐMH hoặc loại Nhập mua được tự áp (`purchase_receipt_clause`).
ĐMH ngoài phạm vi (màn thủ kho mục 4.2, hoặc `purchase_order.read`) hay không có thì trả như ĐMH không nhà cung cấp; lúc đó nhóm
`supplier_other` không loại nhà nào, nên không còn đoán được nhà cung cấp của đơn. Kèm sửa lỗi Agent 6 báo (hai nhà cùng thùng 24 thì 24 được chọn sẵn).

**549875858 Việc B** (nhận hàng chỉ tự điền đơn vị tồn khi màn Mã chưa có đơn vị chọn sẵn đúng một đơn vị): đạt. `receipt_auto_unit` gọi
đúng `build_rows` của màn đó, nên một luật cho hai nơi; người xem dựng với `can_po=False, can_supplier=False` nên câu báo không lộ số đơn, mã
NCC; cảnh báo vẫn có mặt bất kể quyền, nên kết quả chọn sẵn không đổi theo người bấm. Chạy lại `test_nhan_hang_ghi_lan_nhan_cr810.py` và
`test_kho_don_vi_ton_theo_id_cr810.py`: 32 đạt. Việc Chai, Hộp (nhóm đóng gói) không còn tự điền chờ A1 quyết; không phải lỗi mã.

## 8. Rà sau khi đẩy: a1cdf3799 Việc C, script nạp tồn đầu (Agent 5)

Agent 4 đọc `stock/opening_import.py` (`_UnitBook`, `last_purchase_prices`, `_stock_qty`, `OpeningPlan.recount`, `unit_errors`), `scripts/import_stock_opening.py`
(cột *Đơn vị*, `--recount`, dòng BA SỐ), đối chiếu `po_receipt_sync.in_stock_unit` / `common_factor`, `unit_factor.auto_factor`,
`pack_spec.latest_factors`, `doc_service.apply_entry_unit`. Chạy lại `test_kho_ton_ban_dau.py`: 9 đạt. Kết luận: **đạt, hai điểm nhỏ**.

- (a) Đơn vị: trống hoặc trùng đơn vị tồn thì dùng thẳng; khác thì hệ số chung trước, rồi quy cách phiếu nhập đã xác nhận gần nhất.
  Số vào kho `số kiện × hệ số` khớp cách `apply_entry_unit` tính lại khi tạo dòng (không có `qty_overridden`), nên hai đầu không lệch.
  `unit_cost` vẫn theo đơn vị tồn vì không gửi `entry_unit_cost`. Đơn vị không có trong danh mục thì báo riêng.
- (b) Giá: duyệt dòng ĐMH mới nhất trước, bỏ dòng Thùng (`auto_factor` trả None cho đơn vị đóng gói, kể cả tên đơn vị không có trong danh mục)
  rồi lấy dòng cũ hơn hợp lệ; Kg sang Gram chia hệ số đúng chiều. Nguồn giá tách ba loại.
- (c1) Số âm vào `recount`, không vào `errors`; TSV giữ số trên tệp.

Điểm nhỏ:

1. Số 0 không bao giờ tới `recount` khi chạy từ tệp: `read_stock` chỉ tạo dòng khi `qty != 0`. Bài kiểm có ca số 0 là do dựng `OpeningRow`
   thẳng. Nếu A1 muốn dòng ghi 0 trên tệp cũng ra danh sách kiểm kê lại thì phải đọc cả ô 0 (cẩn thận ô trống); không thì sửa nhãn
   *Dòng cần kiểm kê lại (số âm hoặc 0)* và tài liệu 07 cho khỏi hiểu lầm.
2. BA SỐ không cộng lại thành tổng dòng: dòng vướng kho, mã, lô, seri nằm ở *Dòng không nạp được* (đã in phía trên). Đề nghị thêm số thứ tư
   *không nạp vì lý do khác* vào cùng dòng BA SỐ, để người đọc không tưởng ba số là đủ.

Ghi nhận, không phải lỗi: quy cách dự phòng lấy từ mọi phiếu nhập đã xác nhận (một luật với `latest_factors`), không chỉ phiếu nhập mua như
đường tự áp sau R5-1. Với tồn đầu thì hợp lý, vì chưa có ĐMH đi kèm.

## 9. Rà sau khi đẩy: 3c686e4ac T4, số lô theo yêu cầu hiện tại (Agent 3)

Agent 4 đọc `confirm_fields.user_text_args` / `request_text`, `stock_draft_tool._from_user_text` / `_line` / `_run_draft`, hai chỗ chèn tham số
ẩn ở `assistant/service.py` và `agent_hub/core_v2.py`. Chạy lại `test_cong_cu_ai_kho_lap_nhap_cr810.py`: 34 đạt, 1 bỏ qua. Kết luận: **đạt**.

- Số lô tự điền chỉ lấy từ `_user_request`: câu vừa gõ, cộng tối đa ba cặp câu trước khi ngay sau là câu hỏi lại của công cụ. Câu hỏi lại do
  máy dựng, mở đầu bằng `STOCK_ASK_HEAD`, và đúng câu đó được lưu vào tin trợ lý (`conversation.py:287` lưu `result["text"]`), nên lịch sử ở
  lượt sau nhận ra được. Model tự viết câu khác thì cắt yêu cầu ở đó: an toàn (thiếu lô thì hỏi lại, không gán nhầm).
- Bỏ cổng `track_lot` đúng chốt 21/12. Chặn bịa lô chuyển sang: phiếu nhập khác chỉ giữ số lô có trong lời của yêu cầu này, bỏ kèm câu báo.
  Gọi cũ không có `_user_request` thì coi cả `user_text` là yêu cầu: không gãy.

Ghi nhận (không chặn):

1. Bot (`core_v2`) dùng chung `user_text_args` nhưng không dựng câu hỏi lại bằng `STOCK_ASK_HEAD`, nên ở bot yêu cầu luôn chỉ là câu vừa gõ:
   người dùng nói lô ở tin đầu, bot hỏi lại, người dùng trả lời, thì phiếu nhập khác bị bỏ lô. Bot đang gác nên chỉ ghi lại.
2. Luật bỏ lô chỉ áp phiếu nhập khác. Phiếu xuất, chuyển mà model tự mang lô của tin cũ (lô có thật của cùng mã) thì vẫn giữ. Phiếu kiểm B1
   trên dev thêm ca *hỏi tồn lô ở tin trước rồi xuất cùng mã không nói lô* để xem model có tự mang lô không.
3. So lô bằng chuỗi con (`lot_no in request`): lô *A1* qua được khi người dùng nói *DEMO-A12*. Chỉ nới chứ không chặn nhầm; ghi lại.

## 10. Rà sau khi đẩy: 8f1e38451 và 854286976, ngưng dùng kho (Agent 5)

Agent 4 đọc `warehouse_rules.deactivate_error` / `_incoming_transfer` / `deactivate_subs` / `validate_warehouse_deactivate` /
`before_update_warehouse`, `warehouse_admin.update_site`, đường nhập CSV ở `core/crud.py`. Chạy lại `test_kho_danh_muc.py` và
`test_chuyen_hai_buoc_cr810.py`: 44 đạt. Kết luận: **đạt**.

- 8f1e38451: còn phiếu gửi đang trên đường tới kho (hoặc ngăn của kho vật lý) thì chặn, câu báo nêu số phiếu. Đúng điểm mục 7.
- 854286976: một luật cho ba đường (màn Danh sách kho mới, PATCH cũ, dòng CSV *Ngừng*). Ngăn chỉ tắt sau khi `deactivate_error` cho qua,
  cùng giao dịch với việc tắt kho; nhập CSV không có chạy thử nên việc tắt ngăn ngay trong bước kiểm dòng không để lại trạng thái lửng.
  `update_site` nay có thêm điều kiện phiếu chuyển đang tới.
- Nhỏ: ngăn tắt theo không ghi `updated_by` (đường cũ cũng không ghi). Không chặn.

## 11. Rà sau khi đẩy: df3936f87 Việc C theo A1 chốt (Agent 5)

Hai điểm nhỏ của mục 8 đã xử lý: danh sách `--recount` chỉ còn số âm; dòng có mã mà hai cột tồn đều 0 được đọc để đếm *bỏ qua vì số 0*;
dòng in BỐN SỐ cộng đúng tổng (nạp được + không nạp vì đơn vị + lý do khác + số âm + số 0 = số dòng tồn đọc được). Bù danh mục kho chỉ tính
kho có số khác 0; tra mã và giá chỉ cho dòng số dương. Chạy lại `test_kho_ton_ban_dau.py` và `test_kho_seri_cum_9_cr810.py`: 25 đạt. **Đạt.**
Nhỏ: dòng số 0 có ghi seri thì seri bị bỏ lặng lẽ; hiếm, không chặn.

## 12. Rà sau khi đẩy: 0154ed2a6 (KB02 `lot_id`) và c8ee88fce (L8-6), Agent 5

Chạy lại `test_kho_loc_so_lo_cr810.py` và `test_nhan_hang_ghi_lan_nhan_cr810.py`: 29 đạt. Kết luận: **đạt**.

- 0154ed2a6: `lot_id` là ô ẩn (`Filter.hidden`, không lên danh sách ô lọc), đọc như số nguyên nên sai kiểu 400; có cả `lot_id` và `lot_no`
  thì `and_`; bản xuất ghi *Lô: số lô*. Xử lý đúng điểm nhỏ khớp một phần của biên bản rà lô. Phần G lượt 8 sửa mong đợi G4 theo (khớp đúng một lô).
- c8ee88fce: đuôi câu theo đường ghi. Đường thủ kho (`receiving_service` gọi `ensure_stock_unit` không `retry`) giữ *ghi lại lần nhận*;
  phiếu tự sinh theo số nhận trên ĐMH (`stock_line_for`, gọi từ `_create_auto_doc`) kết *bấm Thử ghi lại sổ kho*.
- Nhỏ: nút *Thử ghi lại sổ kho* ở màn Nhận hàng theo ĐMH chỉ hiện khi `po.can_write`. Người Thu mua gõ số trên ĐMH mà không mở được màn Kho
  đó thì câu báo chỉ tới nút họ không thấy. Nếu gặp thì thêm *(hoặc nhờ thủ kho)*; chưa chặn.

## 13. Rà sau khi đẩy: ae8f8ef1c n10–n13 (Agent 3)

Agent 4 đọc `stock_draft_tool._pick_stock` / `_company` / `_from_user_text`, `service._with_other_part_note`, `use-brand-options.ts` và màn
chi tiết mã. Chạy lại `test_cong_cu_ai_kho_lap_nhap_cr810.py` + `test_nut_xac_nhan_che_do_tach_cr810.py`: 43 đạt, 1 bỏ qua; vitest
`use-brand-options.test.tsx`: 3 đạt. Kết luận: **đạt, một điểm nhỏ**.

- n11 `_pick_stock`: thương hiệu (cả *none*), tình trạng, lô máy tự chọn ghi vào chính dòng của `draft` (cùng đối tượng `build` duyệt), nên nằm
  trong mã ký; lúc bấm dựng lại đúng dòng tồn, không lặng lẽ đổi sang dòng khác. Kiểm kê giữ công ty người dùng nêu, kèm giả định số đếm sẽ thành
  tồn của công ty đó. Mã công ty hai chữ so nguyên từ, phân biệt hoa thường.
- n13 hook: đặt state lúc vẽ theo kiểu điều chỉnh có chặn (chỉ khi có tên mới hoặc đổi mã), lần vẽ sau dừng; đổi mã thì quên tên cũ.
- Nhỏ: n12 câu nhắc *còn phần hỏi khác* bật khi có dấu `?` hoặc từ hỏi và có công cụ khác ngoài thẻ. Câu *Lập phiếu xuất CAN0002 1 cái được không?*
  mà model gọi tìm mã trước sẽ có câu nhắc thừa (chú thích trong hàm nói ca tìm mã thì không nhắc, mã chưa phân biệt). Không chặn.

## 14. Rà sau khi đẩy: bốn việc nhỏ vòng 2 của Agent 5 (ec9e7017a, c42c11f30, 354b01e48, 9aad0e0c5)

Chạy lại `test_kho_phieu_nhap_xuat.py`, `test_kho_hoa_don_phieu_nhap_cr810.py`, `test_bieu_do_bao_cao_kho_cr810.py`, `test_rut_gon_kho_con_cr810.py`,
`test_kho_ton_ban_dau.py`: 85 đạt. `alembic heads`: một đầu `stock829`. Kết luận: **đạt cả bốn**, hai điểm nhỏ.

- a. Luật 44 cảnh báo, không chặn: chỉ phiếu xuất lý do bán (nội bộ, cho nơi gia công), bỏ phiếu hủy, mỗi dòng `sale_price` trống một câu có
  số dòng, mã. `SALE_REASONS` chuyển về `rules.py`, bản in dùng chung. Có XUAT_BAN_GC: A1 quyết giữ hay bỏ.
- b. `invoice_date` (migration `stock829`, nối `asoffer810`), sửa được sau xác nhận, gửi null là xóa trắng; chép sang phiếu con khi tách.
  `no_invoice=1`: phiếu nhập mua (`purchase_receipt_clause`) đã xác nhận, trống số hóa đơn; phiếu gốc bị hủy đã ở trạng thái Hủy, phiếu hủy có
  `reverses_doc_id` nên đều loại. **Plan prod Kho 0.8 (ae8f8ef1c) ghi đếm migration tới `asoffer810`: phải thêm `stock829`.**
- c. Ô *Lô sắp hết hạn* dựng bằng chính `build_lots(expiring_days=30)` trong cùng phạm vi, mở KB05 kèm `filter`. Nhỏ: ô đếm số **lô** khác nhau,
  KB05 liệt kê theo lô × kho × thương hiệu, nên một lô nằm hai kho thì ô ghi 1 mà KB05 có 2 dòng. Ghi chú *hint* hoặc đếm dòng cho khớp.
- d. Bỏ hẳn phần tạo kho con `*_DEGO`; tên chưa có trỏ về *Dego Cần Thơ*, tra ra ngăn thì `route_opening_warehouse` vẫn dồn về ngăn Dùng
  được (hay ngăn Lỗi với `XL_`) của kho vật lý. Đúng lỗi thật đã nêu. Nhỏ: nhiều tên `*_DEGO` mang mã kế toán khác nhau nay cùng trỏ một kho vật
  lý, chỉ mã đầu tiên được điền (kho còn trống mã), các mã sau bỏ lặng lẽ; nên liệt kê vào báo cáo `--prepare` để người chạy biết.

## 15. Rà sau khi đẩy: 5cf344496 L8-3, L8-4, L8-5, n12 (Agent 3)

Chạy lại `test_cong_cu_ai_kho_lap_nhap_cr810.py` + `test_assistant_gon_luot_cr183.py`: 48 đạt, 1 bỏ qua. Kết luận: **đạt**, ba điểm nhỏ.

- L8-3: câu trống (không phải lượt dừng ở thẻ) thì thay bằng `EMPTY_REPLY_NOTE`. Gốc lỗi (model yếu không gọi công cụ xuất tệp) chưa đổi: H4 sẽ
  thấy câu dự phòng thay vì nút Tải báo cáo nếu model vẫn không gọi.
- L8-4: `_check_stated_numbers` chạy trong `_from_user_text` lúc soạn, không chạy lại lúc bấm. Câu lỗi có *hỏi người dùng* nên đi đường `ask`,
  câu hỏi lại mở đầu `STOCK_ASK_HEAD`; lượt trả lời sau ghép cả tin đầu (T4), nên lô và ngày nói ở tin đầu vẫn giữ. Ca D2 đúng.
- L8-5: bỏ khóa `track_lot` ở `stock_tool` và `erp_read` (thành `lot_tracking_label`). n12: tìm mã, tìm nhà cung cấp không tính là phần hỏi khác.

Điểm nhỏ (không chặn):

1. *het* (bỏ dấu) khớp cả *hết hạn*: câu có *hết hạn* thì bỏ qua bước kiểm số lượng.
2. Người dùng nói *2 thùng* mà model gửi thẳng `qty = 48` (không `entry_qty`) thì 48 không có trong lời, máy hỏi lại số lượng thừa.
3. Hạn dùng nói kiểu *12/2027* hay *hạn 2 năm* không ra ngày đủ, nên bị bỏ kèm câu báo; người dùng phải gõ đủ ngày.

**Đã sửa (548f6c6eb), kèm ad2602470:** Agent 4 đọc mã, chạy lại bốn tệp bài kiểm hóa đơn, tổng quan, nạp tồn, rút gọn kho con: 56 đạt. Đạt.
(c) ô *Lô sắp hết hạn* thêm câu *báo cáo hiện N dòng vì một lô có thể nằm ở nhiều kho* khi số dòng khác số lô. (d) `--prepare` liệt kê
*mã kế toán không điền* (không ghi đè). ad2602470: phiếu nhập máy sinh theo ĐMH đã xác nhận chỉ mở số và ngày hóa đơn, ô khác 400; khớp lọc
*Chưa có số hóa đơn* (lọc này đã gồm phiếu nhập theo ĐMH).

## 16. Rà sau khi đẩy: 09f6b18be và f41d10c21, câu báo việc B và tự sang sổ sau Ghi đơn vị (Agent 5)

Chạy lại `test_nhan_hang_ghi_lan_nhan_cr810.py`: 24 đạt. Kết luận: **đạt**, hai điểm nhỏ.

- 09f6b18be: câu theo đường ghi nói rõ đã lưu gì (thủ kho: *chưa được lưu*; thu mua: *số trên đơn đã lưu, chỉ phần sang sổ chờ*, cấm ghi
  lại). Lý do cắt ở 180 ký tự để phần việc phải làm ở cuối câu không bị cắt khi dòng chờ giữ 500 ký tự.
- f41d10c21: `apply_units` ghi xong gọi `retry_pending_receipts` cho đúng các mã vừa ghi, từng đơn qua `sync_po` (tự commit, nuốt lỗi), nên đơn
  lỗi không làm mất đơn vị vừa ghi; phần còn chờ giữ lý do mới, câu kết quả nêu số đã sang sổ, số còn chờ và lý do đầu.

Điểm nhỏ:

1. `posted` = số dòng không còn ở trạng thái Chờ, nên dòng bị `sync_po` chuyển sang *Bỏ qua* cũng được đếm là *đã sang sổ kho*.
2. Phiếu nhập tự sinh lúc này mang người bấm Ghi đơn vị (thường là người khai mã, không phải thủ kho) làm người lập. Đúng với đường đồng bộ
   hiện có, nhưng người đó có thể không có quyền Kho; ghi lại để A1 biết khi soát nhật ký.

## 17. Rà sau khi đẩy: 9961460a3 nút Chọn quy cách trên dòng chờ thiếu quy cách (Agent 5)

Kết luận: **ĐẠT** phần máy chủ. Bài kiểm `test_nhan_hang_ghi_lan_nhan_cr810.py` + `test_nhan_hang_o_loc_va_don_vi_cr810.py`: 34 đạt.
Chưa kiểm trên dev: chờ giao diện Agent 2 và A1 cho phép ghi trên DEMO-DMH-QCB1.

- `POST /api/goods-receipt/receipt-deltas/{row_id}/pack` gác `require(goods_receipt, write)`, rồi `set_delta_pack` qua cùng cổng
  `_delivery_for_write` với sửa lần giao (phạm vi kho, đơn khóa 400, ngoài phạm vi 404). `entry_factor` dùng kiểu `Factor` chung.
- Khóa dòng chờ rồi kiểm: còn chờ, chiều ĐMH → kho, lỗi bắt đầu bằng `PACK_ERROR_PREFIX`; sai thì 400 *Dòng này không còn chờ chọn
  quy cách...*. Sau đó mới commit và chạy `apply_group_with_factor`.
- Bấm hai lần cùng lúc: cả hai có thể qua bước kiểm (khóa nhả ở commit), nhưng `_run_group` / `_run_round` khóa lại nhóm dòng và chỉ
  lập phiếu cho dòng còn chờ, nên lần sau không lập phiếu thứ hai. Đúng như docstring.
- Nhật ký ĐMH chỉ ghi khi dòng thành DONE, có hệ số và mã.
- Ghi nhận (không phải lỗi): hệ số người dùng chọn áp cho cả nhóm (lần giao, kho) ở vòng đó. Nhóm thường chỉ có một dòng tăng, nên
  chấp nhận được.

## 18. Rà sau khi đẩy: 2a2c4b744 + ea9814193, đơn ghi kho vật lý, nhãn Lệch, Không đủ tồn, Nhân bản đơn (Agent 5)

Kết luận: **ĐẠT** phần máy chủ. Bài kiểm `test_dmh_ghi_kho_vat_ly_cr810.py`, `test_ton_rieng_cong_ty_cr810.py`, nhóm B, đồng bộ hai chiều,
ghi lần nhận: 54 đạt. Chưa kiểm trên dev (phiếu lượt 8 phần M).

- `receipt_delta._stock_targets` thay `_ledger_warehouse_codes`: mã kho vật lý trên ĐMH dẫn về ngăn Dùng được qua
  `warehouse_tree.po_stock_bin` (cùng luật đường thủ kho), cả chiều giảm (lấy mã cũ rồi dẫn). Kho tổng và kho vật lý thiếu ngăn vẫn ghi
  dòng chờ để bước đồng bộ báo cách gỡ, không còn im lặng. Kho chưa bật sổ, kho nhóm kiểu cũ: giữ như cũ.
- `po_receipt_sync` tách ba câu: kho vật lý thiếu ngăn Dùng được, Kho tổng, kho nhóm kiểu cũ; mỗi câu nói ai làm gì. `_kho` tránh lặp
  *Kho Kho tổng*.
- `stock_gap_qty` tính theo ngăn đã dẫn, nên đơn nhận trước bản sửa (FB2) gỡ được bằng nút Ghi vào sổ kho.
- Ghi nhận cho lượt prod (không phải lỗi): đơn thật đang ghi mã kho vật lý mà đã nhận trước bản này sẽ hiện Lệch kèm nút ghi bù. A1
  đếm dev có 0 dòng đơn thật ghi kho vật lý; nên đếm lại trên prod trước khi lên.
