# Biên bản rà gộp phần còn lại của ngày 24/12/2026

Bản 0.1, 25/12/2026, Agent 4 (quản lý kiểm thử). Theo luật ba cỡ việc 24/12: việc nhỏ và vừa đẩy trước, rà sau. [Biên bản
24/12](261224-bien-ban-ra-gop-cuoi-ngay.md) đã rà 9 commit; biên bản này rà các commit **mã** còn lại đẩy ngày 24/12 (không tính
commit chỉ có tài liệu, ảnh, seed HDSD).

## 1. Phạm vi và người rà

| Nhóm | Người rà | Số commit | Ghi chú |
|---|---|---|---|
| Giao diện của Agent 2 | Agent 4 (qua một agent rà riêng, Agent 4 kiểm lại điểm nặng nhất) | 7 | |
| Công cụ AI, Trợ lý và lỗi nhỏ Kho của Agent 3 | Agent 5 | 24 | Chờ kết quả |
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

Chờ kết quả.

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
| S1 | Agent 5 | Cần sửa nhẹ (lộ số ĐMH ngoài phạm vi, không lộ giá) | Đã gửi |
| S2 | Agent 5 | Cần sửa nhẹ (hiệu năng prod) | Đã gửi |
| S3 | Agent 5 | Cần sửa nhẹ (tệp nhập quá lớn) | Đã gửi |
| S4 | Agent 5 | Cần sửa nhẹ (bài canh phạm vi) | Đã gửi |
