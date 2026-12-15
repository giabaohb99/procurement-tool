# Rà độc lập: duyệt phiếu kho sau khi xác nhận (bao-CR-810 phase-02 mục 12)

| Mục | Nội dung |
|---|---|
| Mã rà | commit 69e25b251 (cây local đã gộp erp-v2) |
| Thước đo | phase-02-chuyen-hai-buoc-va-mau-in.md mục 12.1 đến 12.6; G6, G15, G17; bảng 12.4 |
| Ngày | 15/12/2026 |
| Cách rà | đọc mã + bài dò SQLite chép tạm vào test/backend rồi xóa (bản gốc ở D:/tmp/ra_duyet_810/test_zz_*.py) |

## Bài kiểm đã chạy

| Tệp | Kết quả |
|---|---|
| test_duyet_phieu_kho_cr810.py | 16 đạt |
| test_dong_phien_he_thong_cr810.py | 5 đạt |
| test_bo_may_phe_duyet_hanh_dong.py (bộ máy dùng chung) | 25 đạt |
| test_bo_may_duyet_ca_hiem.py | 15 đạt |
| test_nghi_phep_thong_bao_duyet.py (bài canh nhãn G6) | 11 đạt |
| test_nghi_phep_qua_bo_may_duyet.py | 20 đạt |
| test_zz_ra_duyet_810_a.py (bài dò A1, A2) | đạt, xác nhận lỗi C1 và N1 |
| test_zz_ra_duyet_810_b.py (bài dò B1, B2) | đạt, xác nhận N3 và H3 |

`git status` cuối cùng: không còn tệp test_zz_* trong repo (chỉ có `backend/CLAUDE.md` chưa theo dõi, có sẵn từ trước, không phải của bài rà).

## Trả lời bốn câu hỏi

1. **Ca thường gặp đúng thiết kế.** Phiếu một bước mở phiên ở cuối `/confirm` khi công tắc bật và có luồng khớp; công tắc kiểm trước `start` (G6); chuyến hai bước chỉ mở trên phiếu gửi khi `result.finished` (nhận nhiều lần, có hao hụt đều đúng, bài có sẵn phủ); start-review trên chuyến chưa xong trả 400 (G17); hủy phiếu và hủy phiếu nhận làm chuyến mở lại đều đóng phiên bằng `close_by_source`, kể cả khi đã có người ký; phiên đã duyệt / đã từ chối rồi chuyến xong lần nữa mở phiên mới; Trả lại chặn ở đầu `send_back` cho cả hai đường (về người nộp, về một bước), phiên vẫn chạy (G15). Lệch: đường hủy và đường ghi sổ của màn Nhận hàng theo ĐMH đi ngoài cầu nối (C1, N1); nút Gửi kiểm duyệt lại của chuyến không tới tay người nộp (N3).
2. **Quyền.** `/steps`, `/of`, `/{id}`, `/trail` đều qua `can_read` = `load_scoped_doc(read)` hoặc đang có việc chờ: người ngoài không đọc được (bài có sẵn phủ `/of`, đọc mã thấy `/steps` dùng cùng hàm). `close_by_source` không có đường API, chỉ gọi từ `close_review` sau khi hủy phiếu đã qua `stock_doc.cancel` trong phạm vi. Chuông từ chối báo đúng người lập và người có `stock_doc.cancel` phủ phiếu, không báo người từ chối; thừa thủ kho kho đó dù họ không hủy được (H3); Web Push chạy đồng bộ trong giao dịch từ chối (N2).
3. **Giao dịch.** Mở / đóng phiên đều sau commit, bọc try, cuộn rồi ghi log; hook không commit (chỉ flush). Có phiên mồ côi chắc chắn qua đường Hủy lần nhận (C1); ca hiếm do đua giữa nhận xong và hủy phiếu nhận (H2); lỡ mồ côi thì không có đường quản trị đóng (H1).
4. **Chứng từ khác không hỏng.** Ba chỗ đổi ở `approval/` chỉ kích hoạt theo khóa `stock_doc` (`_NO_RETURN` rỗng với loại khác; `close_by_source` chỉ kho gọi; thêm nhãn / đường dẫn). Bốn tệp bài kiểm bộ máy dùng chung đều xanh.

## Phát hiện

### C1. Hủy lần nhận ở màn Nhận hàng không đóng phiên đang chạy: phiên mồ côi trên phiếu đã hủy

- Tệp: `backend/app/modules/goods_receipt/receiving_service.py:581-613` (`cancel_receipt`, gọi `posting_service.cancel_stock_doc` ở dòng 606, không gọi `approval_bridge.close_review`). Cùng họ: `backend/app/modules/stock/po_receipt_sync.py:647` (máy hủy phiếu tự sinh theo ĐMH).
- Mô tả: mục 12.4 đòi mọi lần hủy phiếu khi phiên đang chạy phải đóng bằng hàm hệ thống. Chỉ đường `/api/stock/docs/{id}/cancel` gọi `close_review`. Phiếu nhập mua lập trên màn kho (`po_sync_mode` = STOCK_SCREEN) được xác nhận qua `/confirm` nên tự mở phiên khi có luồng khớp; phiếu đó lại hủy được qua `POST /api/goods-receipt/receipts/{id}/cancel` (`_receipt_doc` nhận cả mã 1 và mã 2). Hậu quả: phiếu Đã hủy mà phiên vẫn Đang chạy, kế toán vẫn thấy việc trong hộp Việc chờ duyệt và ký được, ô ký in mang tên trên phiếu đã hủy; khối `review` báo đang chạy nên không ai có nút làm gì.
- Tái hiện (bài dò A2): bật công tắc `stock_doc`, một luồng không điều kiện; thủ kho ghi lần nhận theo ĐMH; mở phiên (`approval_bridge.start_review`, tương đương phiếu mã 1 xác nhận qua `/confirm` hoặc nút Gửi kiểm duyệt lại); gọi `/api/goods-receipt/receipts/{id}/cancel` ⇒ phiếu `status` = Đã hủy, `latest_instance.status` = 1 (đang chạy), `has_pending_task(kế toán)` = đúng.
- Sửa gợi ý: gọi `approval_bridge.close_review(db, doc_id, reason, actor_id)` sau commit ở `cancel_receipt` và sau mỗi lần hủy thành công ở `po_receipt_sync._run_round`; hoặc gom về một hàm *sau khi hủy phiếu* mà mọi đường hủy cùng gọi. Thêm bài kiểm cho đường Nhận hàng.

### N1. Phiếu ghi sổ ngoài `/confirm` không bao giờ tự mở phiên (nhập mua ở màn Nhận hàng, phiếu tự sinh theo ĐMH, phiếu điều chỉnh giá theo ĐMH)

- Tệp: `backend/app/modules/goods_receipt/receiving_service.py:418-514` (`record_receipt`, ghi sổ qua `_post` dòng 527-530); `backend/app/modules/stock/po_receipt_sync.py:605`; `backend/app/modules/stock/po_price_sync.py:392`.
- Mô tả: bảng 12.2 ghi *phiếu nhập ... mỗi phiếu một phiên, mở khi phiếu được xác nhận* và *phiếu máy lập từ ĐMH theo điều kiện `source_type` của luồng*. Mục 12.3 chỉ liệt kê hai chỗ gọi (`/confirm`, `/receive`), nên ba đường trên lặng im: lần nhận do thủ kho ghi ở màn Nhận hàng (đường nhập mua thường gặp nhất) không vào luồng dù luồng không điều kiện; điều kiện `source_type` = ĐMH trên luồng là ô chết. Khối `review` của các phiếu này lại trả `can_restart` = đúng, nên người dùng thấy nút Gửi kiểm duyệt lại trên phiếu chưa từng vào luồng mà không rõ vì sao.
- Tái hiện (bài dò A1): công tắc bật, luồng không điều kiện; `POST /api/goods-receipt/purchase-orders/{po}/receipts` ⇒ phiếu Đã xác nhận, `latest_instance` = None.
- Sửa gợi ý: gọi `approval_bridge.start_review` sau commit ở `record_receipt` (người nộp = người ghi lần nhận) và ở các vòng máy ghi sổ (người nộp = người lưu đơn), hoặc chốt lại tài liệu 12.2 / 12.3 rằng các đường này không vào luồng và bỏ dòng *Phiếu máy lập từ ĐMH* khỏi bảng (khi đó `can_restart` cũng nên tắt cho chúng).

### N2. Chuông từ chối đẩy Web Push đồng bộ, ngay trong giao dịch từ chối, trước commit

- Tệp: `backend/app/modules/stock/notify_service.py:305-312` (trong `notify_review_rejected`, gọi từ `approval_bridge._on_rejected` qua `entity_hooks.fire` ở `action_service.reject`).
- Mô tả: `push_service.send_to_users` gọi `webpush` lần lượt từng thiết bị, mỗi lần tới 10 giây, ngay trong hook; lúc đó giao dịch từ chối đang giữ khóa dòng việc (UPDATE ở `claim_task`) và dòng phiên chưa commit. Nhiều người nhận, nhiều thiết bị là lượt bấm Từ chối treo hàng chục giây, giữ khóa, dễ chạm 1205 ở lượt khác. Push còn đi trước commit: commit hỏng (409 tranh chấp, `run_with_contention_retry` chạy lại) thì người nhận đã được đẩy tin về lượt từ chối không thành, lượt chạy lại đẩy lần hai. Các chỗ khác của Kho đẩy bằng `background_tasks` sau commit (`notify_service._send`); bộ máy duyệt dùng chung (`task_notification`) không đẩy Web Push. Prod có VAPID nên đường này chạy thật.
- Tái hiện: đọc mã; bật VAPID, gắn vài đăng ký push trỏ tới máy chủ chậm, bấm Từ chối ⇒ yêu cầu chờ tới hết thời gian chờ của từng thiết bị.
- Sửa gợi ý: trong hook chỉ thêm dòng chuông; đẩy Web Push sau commit (ví dụ gom người nhận vào `db.info` rồi đẩy ở sự kiện `after_commit`, hoặc chạy luồng nền), hoặc bỏ Web Push cho chuông này như bộ máy dùng chung.

### N3. Chuyến hai bước: người nộp (thủ kho kho đến) không thấy nút Gửi kiểm duyệt lại, còn đường API thì để họ mở qua id phiếu nhận

- Tệp: `backend/app/modules/stock/approval_bridge.py:247-250` (`can_restart` đòi `is_doc_in_scope(target=phiếu gửi, "approve")`); `backend/app/modules/stock/controller.py:648-652` (đường start-review gác `_load(doc_id, "approve")` trên phiếu được gọi, rồi mở trên phiếu gửi).
- Mô tả: mục 12.3, 12.4 cho người nộp của chuyến là người bấm nhận lần cuối và cho người nộp rút rồi bấm Gửi kiểm duyệt lại. Quyền xác nhận phiếu gửi thuộc thủ kho kho đi (`_check_own_rule`, NOT_SOURCE_KEEPER), nên khối `review` của thủ kho kho đến luôn `can_restart` = sai ở cả phiếu gửi lẫn phiếu nhận. Trong khi đó `POST /docs/{id phiếu nhận}/start-review` của họ chạy được (quyền approve trên phiếu nhận), tức nút và đường lệch nhau: người có quyền không thấy nút, người không thấy nút gọi thẳng vẫn được. Kết quả trả về còn mang `send_doc_id` = null vì dựng khối trên phiếu gửi.
- Tái hiện (bài dò B1): chuyến 4 cái, thủ kho kho đến nhận đủ ⇒ phiên mở, người nộp = kho đến; người nộp rút ⇒ `GET` phiếu nhận và phiếu gửi của họ đều `can_restart` = False; `POST /docs/{phiếu gửi}/start-review` = 403; `POST /docs/{phiếu nhận}/start-review` = 200, mở phiên 2.
- Sửa gợi ý: dùng một luật cho cả hai chỗ. Ví dụ với phiếu gửi cho phép người có approve trên phiếu gửi HOẶC người qua `scope_guard.get_receive_error` (người nhận được chuyến); đường start-review kiểm đúng luật đó trên `target`; `review_block` trả về dựng theo phiếu được gọi để giữ `send_doc_id`.

### H1. Lỡ có phiên mồ côi thì không có đường quản trị đóng

- Tệp: `backend/app/modules/stock/approval_bridge.py:202-220`; `backend/app/modules/approval/instance_controller.py:307-312`; tài liệu 12.4 câu *để quản trị rút tay*.
- Mô tả: `close_review` lỗi chỉ ghi log. Đường `/withdraw` chỉ cho người trình và chỉ khi chưa ai ký; không có đường quản trị gọi `close_by_source`. Đã có người ký bước đầu thì phiên trên phiếu đã hủy treo mãi. Ca hiếm (lỗi DB sau commit hủy) nhưng cộng với C1 thì đang xảy ra được.
- Tái hiện: giả lập `action_service.close_by_source` ném lỗi, hủy phiếu có phiên đã có người ký bước 1 ⇒ phiếu Đã hủy, phiên chạy, `/withdraw` của người trình trả 400 *Đã có người duyệt*.
- Sửa gợi ý: đường quản trị (ví dụ `approval_flow.write` phạm vi tất cả) gọi `close_by_source`, hoặc `review_block` tự đóng khi thấy phiên đang chạy trên phiếu không còn đủ điều kiện.

### H2. Đua giữa nhận xong và hủy phiếu nhận có thể mở phiên trên chuyến đã mở lại

- Tệp: `backend/app/modules/stock/controller.py:625-626`, `controller.py:554`, `approval_bridge.py:179-188`.
- Mô tả: `/receive` commit rồi mới `start_review` ở giao dịch mới; `/cancel` phiếu nhận commit rồi `close_review`. Thứ tự: nhận commit, `start_review` đọc *chuyến xong* (ảnh đọc REPEATABLE READ lập trước khi hủy commit), hủy commit, `close_review` chưa thấy phiên nên bỏ, rồi `start_review` chèn phiên ⇒ phiên chạy trên chuyến đang mở lại; lần chuyến xong sau, `start_review` báo *đang có phiên* và ghi log, phiên giữ dữ liệu cũ.
- Tái hiện: cần hai luồng song song trên MySQL; chặn `start_review` sau `_ineligible` rồi cho hủy phiếu nhận chạy hết.
- Sửa gợi ý: trong `open_review` khóa đầu phiếu gửi (`transit_service.lock_send_doc`) trước khi kiểm `trip_finished`, như đường nhận và đường hủy đã làm.

### H3. Chuông từ chối báo cả thủ kho có grant *của mình* dù họ không hủy được phiếu

- Tệp: `backend/app/modules/stock/notify_service.py:267-291` (`_cancel_role_ids` tính cả scope `own`; `_covering_user_ids` theo `keeper_scope_cond` gồm kho mình, không áp luật CREATOR_ONLY của `scope_guard._check_own_rule`).
- Mô tả: câu chuông bảo *hủy phiếu hoặc lập phiếu điều chỉnh*, người nhận bấm Hủy thì 403 *Chỉ sửa, xóa, hủy được phiếu do chính bạn lập*.
- Tái hiện (bài dò B2): phiếu nhập do người lập khác tạo ở kho của thủ kho kho đi; kế toán từ chối ⇒ chuông thủ kho kho đi +1; thủ kho đó gọi `/cancel` ⇒ 403.
- Sửa gợi ý: lọc thêm bằng `scope_guard.is_doc_in_scope(db, doc_id, u, "cancel")` như `_can_confirm` đang làm cho chuông chờ xác nhận, hoặc chấp nhận và sửa câu chuông.

### H4. Mốc so `changed_since` trộn giờ UTC và giờ máy

- Tệp: `backend/app/modules/stock/approval_bridge.py:134-136` so `StockDoc.posted_at` (ghi bằng `datetime.utcnow()`, `posting_service.py:800`) với `ApprovalInstance.finished_at` (ghi bằng `datetime.now()`, `action_service.py`, `instance_service.advance`); cột `DateTime` không phần giây lẻ.
- Mô tả: container api hiện chạy UTC nên hai giờ bằng nhau (đã kiểm: `now` = `utcnow`, `TZ` trống). Ai đặt `TZ=Asia/Ho_Chi_Minh` cho container thì `finished_at` lệch +7 giờ: chuyến đã duyệt, hủy phiếu nhận rồi nhận lại trong 7 giờ thì `changed_since` = sai, không mở phiên mới, khối review không báo dữ liệu đổi. Thêm ca cùng một giây khi MySQL làm tròn.
- Tái hiện: đặt `TZ` khác UTC cho container rồi chạy lại `test_chuyen_da_duyet_huy_phieu_nhan_bao_doi_du_lieu_xong_lai_mo_phien_moi` với dữ liệu MySQL.
- Sửa gợi ý: so theo id phiếu (phiếu liên quan có id lớn hơn id phiếu mới nhất lúc phiên mở) hoặc ghi mốc cùng một nguồn giờ.

### H5. Lỗi DB khi dựng chuông trong hook làm hỏng cả lượt từ chối

- Tệp: `backend/app/modules/stock/notify_service.py:285-304`.
- Mô tả: bắt `Exception` rồi trả 0 nhưng không cuộn; lỗi ở câu SQL (ví dụ 1205 khi đọc vai trò, hay `flush` chuông) để phiên làm việc ở trạng thái hỏng, `db.commit()` của `reject` ném tiếp, người duyệt nhận 500 và lượt từ chối mất. Tài liệu đầu hàm nói đúng là không được cuộn; cách an toàn là bọc phần chuông trong `db.begin_nested()` (SAVEPOINT) để lỗi chỉ cuộn phần chuông.
- Tái hiện: monkeypatch `_cancel_role_ids` ném `OperationalError` sau khi đã chạy một câu SQL hỏng, gọi `action_service.reject` ⇒ commit ném lỗi.

## Kết luận

Phần lõi đúng thiết kế mục 12 ở các ca của màn Kho và không làm hỏng chứng từ khác của bộ máy duyệt (71 bài liên quan xanh). Một lỗi chặn: đường Hủy lần nhận của màn Nhận hàng (và máy hủy phiếu tự sinh theo ĐMH) để lại phiên duyệt đang chạy trên phiếu đã hủy, trái mục đích *hủy phiếu thì phiên đang chạy phải được đóng*. Sửa nhỏ (gọi `close_review` sau commit ở hai chỗ, kèm bài kiểm) và phải xong trước khi bật công tắc `stock_doc` cho bất kỳ luồng nào phủ phiếu nhập mua. N1 đến N3 nên sửa hoặc chốt lại tài liệu trước khi đưa lên prod; H1 đến H5 ghi để làm sau.

NHẬN KÈM SỬA

## Quyết định của điều phối (15/12)

- Sửa trước khi bật công tắc `stock_doc` ở bất kỳ đâu: C1 (hủy phiếu qua đường Nhận hàng / đồng bộ ĐMH phải gọi `close_review`), N1 (phiếu ghi sổ ngoài `/confirm` cũng mở phiên sau commit theo bảng 12.2; phiếu không mở phiên được thì khối `review` không hiện nút), N2 (đẩy Web Push sau commit, không trong hook), N3 (nút và đường `start-review` dùng chung một luật: người nộp lần cuối hoặc người có `stock_doc.approve`, gọi qua phiếu nhận hay phiếu gửi đều ra cùng kết quả), H3 (chuông từ chối chỉ báo người hủy được phiếu này), H5 (phần dựng chuông bọc SAVEPOINT).
- Ghi giới hạn đã biết: H1 (không có đường quản trị đóng phiên mồ côi), H2 (đua giữa nhận xong và hủy phiếu nhận), H4 (so giờ UTC với giờ máy; container chạy UTC).
