# Dữ liệu thử cho hai tab Lịch sử mua hàng và Tồn kho (duoc-CR-825, 15/12/2026)

Chỉ ghi DB LOCAL (docker compose, `procurement`). Không đụng prod, không đụng dev VPS, không sửa mã ứng dụng. Mọi ghi đi qua API nghiệp vụ thật (TestClient, phiên quản trị), trừ bốn lô thử (xem mục Lý do ghi thô).

## Hai tab lấy dữ liệu thế nào, khi nào hiện dòng

- **Lịch sử mua hàng** (`PurchaseHistoryTable`, `GET /api/products/{mã}/purchase-history`): đọc `tab_purchase_history` theo chuỗi `product_code`, quyền `product.read`, KHÔNG áp phạm vi dữ liệu. Có dòng khi dòng ĐMH **đã nhận hàng (SL nhận > 0)**, ĐMH đã duyệt trở đi, dòng chưa hủy; nhận hàng xong máy tự đồng bộ (`sync_po_history`). Hệ quả: ĐMH nháp, mới duyệt chưa nhận, **đã hủy** KHÔNG hiện ở tab (đơn hủy được lập để thử việc vắng mặt này). Cột Nhà cung cấp, và ô tìm theo tên NCC, chỉ có khi người xem có `supplier.read`; thiếu thì tên rỗng. Dòng `source=legacy` hiện nhãn "Dữ liệu cũ" (không có ĐMH).
- **Tồn kho** (`ProductStockTab`, `GET /api/stock/balances?product_id=&has_stock=1`): chỉ hiện tab với người có `stock.read`; lọc theo phạm vi công ty của dòng tồn; cột Giá trị cần `stock_value.read`. Dòng tồn bằng 0 bị ẩn (`has_stock=1`). Sổ kho cấm tồn âm (luật 4), nên **không thể có tồn âm**. ĐMH chỉ nhận hàng vào được kho **đã bật sổ** (`uses_stock_ledger`); trước lô này local chỉ có 3 kho hệ thống bật sổ và sổ kho trống hoàn toàn.

## Đã nạp gì (script `backend/scripts/nap_thu_ui_mua_kho_local_cr825*.py`)

1. **3 kho vật lý** qua `POST /api/stock/sites`: `THUUIA` Nhà máy Cần Thơ (DEGO), `THUUIB` Kho thương mại TP.HCM (DEGO), `THUUIC` Nhà máy IDA (IDA); kho con do máy sinh (Nguyên liệu, Bao bì, Bán thành phẩm, Thành phẩm, Chờ kiểm, Lỗi, Hủy).
2. **39 ĐMH** đi đủ luồng: lập nháp, gửi duyệt, duyệt, thủ kho ghi lần nhận (`POST /api/goods-receipt/.../receipts`, máy tự lập và xác nhận phiếu nhập, ĐMH cộng số, lịch sử mua hàng tự sinh). 37 dòng lịch sử, 2 ĐMH hủy. 8 nhà cung cấp thật có sẵn, 2 công ty, ngày từ 01/2025 đến 12/12/2026 (12 đơn cũ hơn một năm), nhận đủ / nhận thiếu (6 đơn) / nhận nhiều lần, đổi đơn vị (thùng sang chai hệ số 12, bao 25 kg sang kg, gram sang kg), đơn giá TP1 tăng 3.200 sang 3.820.
3. **18 phiếu kho** qua `POST /api/stock/docs` rồi `.../confirm` (nhận cảnh báo chưa có giá, ghi lùi ngày): nhập đầu kỳ, hàng chờ kiểm (tình trạng 4), lỗi (2), thu hồi (3), thương hiệu DEGO và IDA, 3 phiếu xuất, 1 phiếu chuyển giữa hai kho vật lý (3.000 chai TP1 đang ở "Hàng đang đi đường", chờ bấm Nhận hàng), 1 cặp nhập rồi xuất để có dòng tồn 0 (tab ẩn, màn Tồn kho thấy).
4. **Tồn của 4 mã thật** (đã có 40 đến 45 dòng lịch sử cũ, thiếu tồn): NAP0136, COC0004, NLT0017, NLT0015.

## Bảng để bấm (mở `http://localhost:8083/production/products/<id>`)

| Mã | id | Dòng lịch sử mua | Giá đơn thấp - cao | Dòng tồn | Tổng tồn |
|---|---|---|---|---|---|
| THUUI-TP1 | 18668 | 9 | 3.200 - 41.000 (thùng) | 6 | 46.050 chai |
| THUUI-TP2 | 18669 | 3 | 4.100 - 4.400 | 3 | 8.540 chai |
| THUUI-TP3 | 18670 | 2 | 5.200 - 5.480 | 2 | 3.300 chai |
| THUUI-TP4 | 18671 | 1 | 3.900 | 2 | 4.000 chai |
| THUUI-TP5 | 18672 | 2 | 4.650 - 4.700 | 3 | 5.500 chai |
| THUUI-TP6 | 18673 | 1 | 6.100 | 2 | 1.300 chai |
| THUUI-BTP1 | 18674 | 3 | 62.000 - 68.000 | 1 | 2.820 kg |
| THUUI-NL1 | 18675 | 7 | 47.500 - 1.325.000 (bao) | 5 | 5.550 kg |
| THUUI-NL2 | 18676 | 3 | 95 (gram) - 118.000 (kg) | 2 | 1.450 kg |
| THUUI-PK1 | 18677 | 6 | 1.450 - 1.700 | 4 | 97.100 cái |
| NAP0136 | 1554 | 40 (cũ) | 900 - 1.400 | 2 | 50.800 cái |
| COC0004 | 1420 | 40 (cũ) | 600 - 850 | 2 | 15.000 cái |
| NLT0017 | 6921 | 45 (cũ) | 30.200 - 47.500 | 1 | 250.000 gram |
| NLT0015 | 6919 | 44 (cũ) | 24.500 - 32.000 | 2 | 130.000 gram |

Gợi ý bấm TP1: lịch sử 9 dòng (đơn PO00418 nhận đủ, PO00417 đặt 6.000 nhận 1.000, PO00412 nhận thiếu, PO00413 đơn vị thùng, đơn hủy vắng mặt); tồn có kho Thành phẩm Cần Thơ (24.900 và lô TP1-2612A 4.000), Thương mại (12.000), Chờ kiểm (2.000), Lỗi (150), Hàng đang đi đường (3.000). NL1 có hai lô `NL1-2611A`, `NL1-2612B`.

Xác nhận bằng API (phiên admin): cả 14 mã trả `purchase-history` và `stock/balances` không rỗng, không 4xx/5xx (`--chi-kiem` in lại bảng này, thoát mã 1 nếu có tab rỗng).

## Lý do ghi thô và hạn chế

- **Lô (`tab_stock_lot`, 4 dòng)** chèn bằng mô hình `StockLot`: không có đường API nào tạo lô (lô sẽ đến từ phiếu nhập tệp ở giai đoạn sau). Ghi chú `[THU UI]`.
- **Dọn bằng DELETE có điều kiện** (không có API xóa ĐMH đã nhận hàng, phiếu kho đã xác nhận).
- Tình trạng phiếu có tiền: mã thật nhập tồn "chưa có giá" (mã chưa từng mua qua ĐMH) nên cột Giá trị của 4 mã thật là 0; mã THUUI có giá từ ĐMH.
- Tồn âm: không thể (luật cấm). Phiếu `XUAT_SX` đòi chứng từ gốc nên dùng `XUAT_KHAC`.
- Dòng lịch sử `legacy` (nhãn "Dữ liệu cũ") không tự tạo thêm: 4 mã thật đã có sẵn hàng chục dòng loại này để xem.
- Tên kho ở tab chỉ ghi tên kho con ("Thành phẩm", "Nguyên liệu"), không kèm tên kho vật lý: hiển thị hiện hữu của tab, không phải lỗi dữ liệu.
- Tác dụng phụ ngoài hai tab: ĐMH duyệt/nhận sinh thêm `tab_inventory(_move)` (kho cũ của Thu mua), `tab_payable`, `tab_goods_receipt`, sổ giá `tab_product_price_ledger`; tất cả có trong lệnh dọn. Số phiếu `tab_stock_doc_seq` và số ĐMH không lùi lại sau khi dọn.

## Lệnh

Gốc repo; `RUN` như ở `du-lieu-thu-ui-local.md` nhưng module `scripts.nap_thu_ui_mua_kho_local_cr825`:

```bash
RUN='docker compose exec -T -w /app -e PYTHONPATH=/app -e P7_LOCAL_DB_HOSTNAME=dac3995880f3 api python -m scripts.nap_thu_ui_mua_kho_local_cr825'
$RUN --dry-run                                  # xem trước, chỉ đọc
$RUN --cho-ghi-local --xac-nhan-db procurement --xac-nhan-may 3a526f2b-8d7d-11f1-8943-0242ac130002 --thu-muc-sao-luu /tmp/p8-sao-luu          # nạp (chạy lại không trùng)
$RUN --cho-ghi-local --xac-nhan-db procurement --xac-nhan-may 3a526f2b-8d7d-11f1-8943-0242ac130002 --thu-muc-sao-luu /tmp/p8-sao-luu --chi-kiem   # kiểm lại hai tab
$RUN --cho-ghi-local --xac-nhan-db procurement --xac-nhan-may 3a526f2b-8d7d-11f1-8943-0242ac130002 --thu-muc-sao-luu /tmp/p8-sao-luu --xoa-lo     # DỌN đúng lô này
```

Sao lưu trước khi ghi (đọc được, 264 MB): `/Users/tmduoc/working/comapy/dego-holding/ket-qua-nap-p7/sao-luu-procurement-20261215-083611-truoc-mua-kho.sql`.

Đã chạy trên MySQL local: nạp, nạp lại (0 đơn / phiếu mới, không trùng), dọn (số ĐMH, phiếu kho, kho, lịch sử mua, tồn kho về đúng mức trước lô: 98 ĐMH, 26 kho, 6.505 dòng lịch sử, 86 dòng `tab_inventory`), nạp lại. Hiện đang ở trạng thái ĐÃ NẠP. Bài kiểm hẹp `test/backend/test_nap_thu_ui_mua_kho_local_cr825.py` 7 bài xanh; ruff sạch.
