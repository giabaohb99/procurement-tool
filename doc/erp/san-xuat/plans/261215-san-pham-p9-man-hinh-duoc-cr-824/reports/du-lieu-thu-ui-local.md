# Dữ liệu thử giao diện phần Sản phẩm trên DB local (duoc-CR-825)

Ngày 15/12/2026. DB local `procurement` (compose), giao diện http://localhost:8083. Chỉ ghi DB local; không đụng prod, không đụng dev VPS, không sửa mã ứng dụng.
Script nạp: `backend/scripts/nap_thu_ui_san_pham_local_cr825.py` (kèm các tệp con cùng tiền tố, mỗi tệp dưới 100 dòng). Mọi ghi đi qua **API thật** (TestClient trong tiến trình, phiên đăng nhập thật của tài khoản quản trị) nên đủ luật dịch vụ, nhật ký và lịch sử thay đổi như người bấm trên màn. Chạy lại không đẻ trùng (đã thử: chạy lần hai chỉ in "đã có").

## 1. Cách đăng nhập để bấm thử

- Quản trị đầy đủ quyền: tài khoản `admin` hiện có của local (mật khẩu như cũ của máy anh). Tài khoản anh Được (id 275) và chị Giang (id 4) cũng là quản trị, dùng cho dòng lịch sử.
- Bốn tài khoản vai hạn chế do script tạo, dùng chung mật khẩu **`Thu-Ui-2026`** (tài khoản chỉ có ở DB local, email `.invalid`; luật mật khẩu cấm chứa mã đăng nhập nên không đặt mật khẩu bằng mã):

| Đăng nhập | Vai | Thử gì |
|---|---|---|
| `THUUIMFG1` | `mfg_manager` Quản lý sản xuất | Duyệt mã NCC, xem thống kê lượt xem công thức, mọi nút của định mức |
| `THUUIMFG2` | `mfg_bom_editor` Lập định mức và khai mã | Lập, sửa nháp, lên hiệu lực; không duyệt mã NCC (403), không xem thống kê (403) |
| `THUUIMFG3` | `mfg_legal` Pháp lý | Tên pháp lý sửa được; định mức chỉ xem, in |
| `THUUIMFG4` | `mfg_bom_viewer` Xem định mức | Chỉ xem; mọi nút ghi ẩn hoặc 403 |

Đã thử đăng nhập cả bốn qua `/api/auth/login`: vào được; riêng màn Hạn giấy tờ nơi gia công trả 403 cho cả bốn vai (không có `supplier_license` / `contract`), đúng thiết kế.
- `ZZDEMO_READ`, `ZZDEMO_BOM` (lô khác, vai `zzdemo_*`): mật khẩu không biết, đăng nhập bằng `ZZDEMO_x` không vào được; muốn dùng thì đặt lại mật khẩu ở màn Tài khoản.
- Đăng nhập API giới hạn 10 lần mỗi phút. Muốn gọi API dưới tên người khác không cần mật khẩu: mở phiên bằng `start_session` như ghi chú `local-test-as-another-user`.

## 2. Bảng màn, địa chỉ, dữ liệu để xem

Mã thử mang tiền tố `THUUI-`, tên mang `[THU UI]`. Id lấy theo lần nạp cuối (nạp lại sẽ ra id khác; tra theo mã).

| Màn | Địa chỉ | Dữ liệu để xem | Cách vào |
|---|---|---|---|
| Danh sách Sản phẩm và Vật tư | `/production/products` | 13.449 mã (13.438 cũ + 10 `THUUI-*` + `MAU3123`); lọc loại mã: 0 chưa phân loại 1.206, 1 bao bì 6.457, 2 nguyên liệu 386, 3 bán thành phẩm 2, 4 thành phẩm 5.398 | Menu Sản xuất, Sản phẩm và Vật tư, lọc theo loại mã |
| Chi tiết mã, các tab | `/production/products/18668` (`THUUI-TP1`) | TP1 có đủ bốn tab Định mức, Mã nhà cung cấp, Pháp lý, Lịch sử thay đổi | Tìm `THUUI-TP1` |
| Tab Định mức: nháp, hiệu lực, đã thay | `/production/products/18668`, tab Định mức | TP1: v1 Hết hiệu lực (2050), v2 Hiệu lực mặc định (2051), v3 Nháp (2052). Dòng gồm bao bì, ruột ghim bản của BTP1, nguyên liệu, phụ gia, phí | Mở TP1, chọn từng bản |
| Sửa nháp, lập bản sửa, lên hiệu lực, xóa nháp | `/production/boms/2052` (nháp TP1), `/production/boms/2053` (nháp duy nhất của TP2) | Sửa dòng, lưu; "Lập bản sửa" từ bản hiệu lực 2051 (đang có nháp v3 nên máy trả lại nháp đó); "Lên hiệu lực" 2052; "Xóa nháp" nên thử ở 2053 (TP2 chỉ có bản này) | Bấm nút ở đầu trang bản |
| Định mức nhiều tầng, bản thuế, nơi gia công, nhiều bản mặc định | `/production/products/18670` (`THUUI-TP3`) | 2054 nội bộ mặc định; 2055 nội bộ giao nơi gia công id 27 (mặc định riêng); 2056 bản thuế công ty 1, hiệu lực 01/12/2026 đến 30/11/2027. Dòng ruột ghim bản 2049 của BTP1 | Mở TP3 |
| Phiếu in, xuất Excel | `/production/boms/2051`, nút In và Xuất | In và xuất của bản hiệu lực; API đã thử 200 | Nút trên trang bản |
| Bảng thống kê lượt xem công thức | `/production/boms/2051` (và 2050, 2052, 2054 đến 2056, 2049) | 49 phiên rải 21 ngày, ba người (Dego Admin, anh Được, chị Giang), có phiên rỗng 3 giây, phiên hết nhịp, phiên dài 13 phút. Chỉ vai có `bom.approve` mới thấy: admin, `THUUIMFG1` | Đăng nhập admin, mở bản, bảng thống kê |
| Tab Mã nhà cung cấp | `/production/products/18675` (`THUUI-NL1`), `18676` (NL2), `18677` (PK1), `18674` (BTP1) | NL1: A1 đã duyệt (bao 25 kg, hệ số 25), A2 đã duyệt (kg), A1-LOI chờ duyệt (hàng lỗi). NL2: B1 chờ duyệt (gram, hệ số 0.002, là cặp đã duyệt rồi bị sửa nên về chờ duyệt), B2 chờ duyệt, A2 chờ duyệt (cố ý trùng mã bên họ với A2 của NL1). PK1: C1 và C2 Ngưng dùng kèm lý do. BTP1: D1 chờ duyệt | Mở từng mã, tab Mã nhà cung cấp |
| Màn Duyệt mã nhà cung cấp | `/production/supplier-codes/pending` | 11 cặp chờ duyệt (6 của lô này: ids 49, 50, 51, 54, 55 và cặp xung đột; 5 của lô ZZ-CR817). Cặp id 55 (`THUUI-A2` của NL2) khi duyệt sẽ ra hộp lỗi xung đột | Cần `product.approve`: admin, `THUUIMFG1` |
| Tab Lịch sử thay đổi | `/production/products/18668`, tab Lịch sử thay đổi | 13 dòng: sửa quy cách, tên thương mại, hạn dùng, ghi chú thiết kế, mã thuế, đổi trạng thái thiết kế và sử dụng, gắn tên pháp lý; có diff trước và sau; ba người sửa. Lịch sử bản định mức 2051: 8 dòng | Mở TP1 |
| Tab Pháp lý trên mã (đủ chín nhãn) | `THUUI-TP1` 18668 Còn hạn (3); `THUUI-TP2` 18669 Sắp hết hạn (4); `THUUI-TP3` 18670 Thiếu ngày (5); `THUUI-NL1` 18675 Hết hạn, đang gia hạn (6); `THUUI-NL2` 18676 Hết hạn (7); `THUUI-BTP1` 18674 Chưa có hồ sơ áp dụng (8); `THUUI-TP4` 18671 Thiếu giấy tờ (1, đặt tay); `THUUI-TP5` 18672 Đủ giấy tờ (2, đặt tay); `THUUI-TP6` 18673 Không áp dụng (0) | Số trong ngoặc là mã nhãn của máy chủ, đã đọc lại qua `/api/legal-checks` | Mở từng mã, tab Pháp lý |
| Tên pháp lý (danh sách) | `/production/legal-names` | 268 tên (262 cũ + 6 thử `[THU UI]` ids 285 đến 290). Tab Giấy sắp hết hạn: `/production/legal-names?view=expiring`, 80 giấy trong 180 ngày | Menu Tên pháp lý |
| Tên pháp lý (chi tiết, hồ sơ, giấy) | `/production/legal-names/285` đến `290` | 285 còn hạn 400 ngày và ủy quyền vô thời hạn; 286 còn 45 ngày; 287 thiếu ngày, hợp quy không xét hạn; 288 hết hạn 20 ngày trước, đang gia hạn kèm ghi chú; 289 quá hạn 200 ngày, thông báo hợp quy hết hạn; 290 hai hồ sơ chỉ áp cho mã khác, hồ sơ 2 ngưng sử dụng, có bên cho thuê và nhận thuê, phạm vi theo thương hiệu và nơi gia công | Bấm một tên |
| Giấy không thời hạn, còn hạn, quá hạn quá nhiều | cùng chi tiết tên pháp lý | Trong 262 tên cũ đã có sẵn giấy vô thời hạn (13), thiếu ngày (30), quá hạn (160 giấy) | Mở bất kỳ tên cũ |
| Hạn giấy tờ nơi gia công (ghim hợp đồng, giấy phép sắp hết hạn) | `/production/processor-documents` | Bản giả DEMO của bao-CR-818: 4 nơi gia công `DEMOGCA` đến `DEMOGCD` (ids 200 đến 203), 7 hợp đồng `DEMOHD01` đến `07`, 8 giấy phép. Tổng 8 dòng cần chú ý: sắp hết hạn 3, thiếu ngày 1, đang gia hạn 2, quá hạn 2 | Cần `supplier_license` hoặc `contract`: admin |
| Giá NVL, dải thông báo nguồn định mức | `/procurement/packaging-cost` (Tác động giá), `/products`, `/prices`, `/last-prices`, `/history`, `/boms` | Công tắc BẬT: dải hiện ở 5 màn và ở màn Định mức bao bì cũ. Xem mục 4 | Menu Thu mua, Giá bao bì |
| Giá NVL, cảnh báo 8, 9, 10 | `/procurement/packaging-cost/products`, ô tìm `THUUI` | `THUUI-TP4` cảnh báo 8 (vai Bao bì chứa có hai dòng, tính dòng đầu); `THUUI-TP5` cảnh báo 9 hai lần (nắp do khách lo, nhãn do nơi gia công lo); `THUUI-TP6` cảnh báo 10 (dòng chai đổi sang kg không đổi được). Thành phần là mã thật có lịch sử giá | Chỉ hiện khi công tắc BẬT |
| Tổng quan phân hệ | `/production` | Số liệu tổng quan đọc từ `/api/dashboard/production` (kpi, nhóm sản phẩm, hợp đồng sắp hết hạn) | Menu Sản xuất |

Lô khác sẵn có và cũng bấm thử được: `ZZ-CR817-*` (định mức 6 bản, cặp mã cả ba trạng thái), `ZZ-CR824-*`, 995 bản `THU825_*` của P8.

## 3. Kết quả đọc API bằng phiên admin (bước 4)

Tất cả 200, có dữ liệu thật: danh sách mã 13.449; bản định mức 1.022 (TP1 ra "Nháp, Hiệu lực, Hết hiệu lực"); thẻ mã; dùng ở đâu của NL1 (5); phiếu in và xuất; thống kê lượt xem 3 người; cặp mã chờ duyệt 11, đã duyệt 5, ngưng 3; lịch sử mã 13 dòng, lịch sử bản 8 dòng; tên pháp lý 268; giấy sắp hết hạn 80; hạn giấy tờ nơi gia công 8 dòng; sáu nhãn pháp lý 3 đến 8 đúng như bảng; `bom-source` = `{shared: true, uncovered: 0}`; tổng quan Giá bao bì ra đúng cảnh báo 8, 9, 10; bảng giá 1.137 dòng.

## 4. P8: công tắc nguồn định mức chung đã BẬT được

Làm được và an toàn, đã làm trên local:

1. Sao lưu trước hai lần, đọc được và kết thúc bằng dòng `Dump completed` (tệp ngoài repo, mode 0600, 270 MB):
   - `/Users/tmduoc/working/comapy/dego-holding/ket-qua-nap-p7/sao-luu-procurement-20261215-150100-truoc-thu-ui.sql` (trước mọi việc của lượt này)
   - `/Users/tmduoc/working/comapy/dego-holding/ket-qua-nap-p7/sao-luu-procurement-20261215-151100-truoc-p8-cong-tac.sql` (trước bước P8)
2. Thêm `MAU3123` vào `tab_product` qua `POST /api/products` (tên lấy đúng ở bảng định mức bao bì cũ, thành phẩm, đơn vị tồn Chai, `design_note` mang `[THU UI]`).
3. Kích hoạt lại 4 mã hàng ngưng dùng **và thêm nhãn `NHG1096`** (thành phần của HH1096, cũng ngưng dùng; không có nó HH1096 vẫn còn 1 mã chưa phủ). Qua `PATCH /api/products/{id}` `is_active = true`.
4. Nạp bản định mức chung cho 5 mã bằng `nap_thu_dinh_muc_bao_bi_local_cr825` (`THU825_HH0720`, `HH0721`, `HH0855`, `HH1096`, `MAU3123`; cách cũ). Mã chưa phủ: 5 về 0.
5. Bật công tắc qua `PUT /api/settings` (đường cấu hình thật, cửa chặn `_check_bom_source_switch` cho qua). `GET /api/packaging-cost/bom-source` trả `{shared: true, uncovered: 0}`. Cấu hình có bộ đệm khoảng 30 đến 60 giây: sau khi bật, đợi một phút rồi tải lại trang.

Trạng thái CŨ ghi lại chính xác (trước khi đổi):

| Mã | id | is_active | biz_status | design_status | legal_status | updated_by | updated_at |
|---|---|---|---|---|---|---|---|
| HH0720 | 12658 | 0 | 3 (Ngưng) | 0 | 0 | 1467 (tài khoản nạp liệu) | 14/12/2026 10:00:39 |
| HH0721 | 12659 | 0 | 3 | 0 | 0 | 1467 | 14/12/2026 10:00:39 |
| HH0855 | 13437 | 0 | 3 | 0 | 0 | 1467 | 14/12/2026 10:00:39 |
| HH1096 | 15078 | 0 | 3 | 0 | 0 | 1467 | 14/12/2026 10:00:39 |
| NHG1096 | 2423 | 0 | 3 | không đọc trước khi đổi | không đọc | 1467 | đã bị ghi đè |

Hoàn nguyên đã thử thật trên MySQL (tắt, hoàn nguyên, dọn lô, rồi nạp lại toàn bộ): về đúng `is_active = 0`, `biz_status = 3`, số bản `THU825_` về 995, số bản định mức về 1.006. Phần KHÔNG khôi phục được bằng lệnh hoàn nguyên: `updated_by` và `updated_at` của 5 mã (thành tài khoản admin và giờ hoàn nguyên). Muốn về đúng từng byte thì nạp lại tệp sao lưu `...150100-truoc-thu-ui.sql`.

## 5. Lệnh

Mọi lệnh chạy từ gốc repo, cần ba cờ chặn đích (tên máy MySQL local và `server_uuid` của máy này là `dac3995880f3` và `3a526f2b-8d7d-11f1-8943-0242ac130002`; đổi nếu db bị tạo lại). Gói thành `RUN` dưới đây:

```bash
RUN='docker compose exec -T -w /app -e PYTHONPATH=/app -e P7_LOCAL_DB_HOSTNAME=dac3995880f3 api python -m scripts.nap_thu_ui_san_pham_local_cr825 --cho-ghi-local --xac-nhan-db procurement --xac-nhan-may 3a526f2b-8d7d-11f1-8943-0242ac130002 --thu-muc-sao-luu /tmp/p8-sao-luu'
```

| Việc | Lệnh |
|---|---|
| Xem trước (chỉ đọc) | `docker compose exec -T -w /app -e PYTHONPATH=/app api python -m scripts.nap_thu_ui_san_pham_local_cr825 --dry-run` |
| Nạp cả lô thử (mã, định mức, mã NCC, pháp lý, gia công, lịch sử, phiên xem, tài khoản) | `$RUN` |
| Bước P8 (MAU3123, kích hoạt 5 mã, nạp 5 bản định mức) | `$RUN --p8-chuan-bi` |
| BẬT công tắc | `$RUN --bat-cong-tac` |
| **TẮT công tắc** | `$RUN --tat-cong-tac` (hoặc màn Cấu hình hệ thống, ô "Giá nguyên vật liệu đọc định mức chung") |
| Hoàn nguyên P8 (xóa 5 bản `THU825_`, ngưng lại 5 mã, bỏ MAU3123 thêm tạm). Tắt công tắc TRƯỚC | `$RUN --hoan-nguyen-p8` |
| Dọn đúng lô thử (mã `THUUI-*`, định mức, cặp mã, tên pháp lý `[THU UI]`, bản giả `DEMO*`, 4 tài khoản, phiên đăng nhập do script mở, nhật ký của chúng). KHÔNG đụng `THU825_*`, `ZZ-*` | `$RUN --xoa-lo` |
| Khôi phục toàn bộ DB về trước lượt này | nạp `.../sao-luu-procurement-20261215-150100-truoc-thu-ui.sql` bằng `mysql` trong container `db` (kiểm kỹ, ghi đè mọi thay đổi sau đó của các phần khác) |

Mỗi lệnh ghi tự chạy `mysqldump` vào `/tmp/p8-sao-luu` trong container (mất 20 đến 30 giây); thêm `--da-sao-luu <tệp>` nếu đã có bản dưới 24 giờ.

## 6. Không tạo được, và vì sao

- **Cặp mã trạng thái "từ chối"**: không có trạng thái này (chỉ Chờ duyệt, Đã duyệt, Ngưng dùng). Muốn xem "bị từ chối" dùng cặp Ngưng dùng kèm lý do hoặc cặp xung đột khi duyệt.
- **Bản định mức "chờ duyệt" (trạng thái 2)**: chưa có đường chuyển ở P4; chỉ có Nháp, Hiệu lực, Hết hiệu lực.
- **Bản quét giấy pháp lý, tệp thiết kế, tệp chứng nhận**: không nạp tệp (cần tệp thật qua kho lưu trữ); các nút Tải bản quét thử bằng tay.
- **Phiên xem công thức dựng giờ**: mở phiên qua API thật (có dòng "Xem công thức" ở nhật ký), rồi cập nhật `started_at`, thời lượng, số nhịp, lý do đóng bằng SQL về các ngày trước, vì không thể chờ nhiều ngày. Số trên bảng thống kê là số dựng, không phải đo thật.
- **Cảnh báo Giá NVL ngoài 8, 9, 10** (thiếu giá, thiếu mã chai...): không dựng thêm; dữ liệu cũ đã có sẵn.
- **Cờ gia hạn "đang gia hạn" ở giấy pháp lý cũ**: 262 tên cũ không có giấy nào đang gia hạn; chỉ có ở tên thử 288.
- **Tài khoản mfg_***: trước lượt này không ai giữ vai `mfg_*`; đã tạo bốn tài khoản thử (mục 1).
- **"Ghim hợp đồng giấy pháp lý sắp hết hạn"**: tôi hiểu là hàng hợp đồng gia công / giấy phép sắp hết hạn trên màn Hạn giấy tờ nơi gia công, nay có 8 dòng. Nếu ý khác (nút ghim riêng) thì chưa thấy mã tương ứng trong `routes.tsx`.
- Cảnh báo `component_no_stock_unit` (2 dòng) hiện ở bản định mức của TP1 vì hai thành phần thật được chọn chưa có đơn vị tồn: đó là dữ liệu cũ, không phải lỗi script, tiện để xem hộp cảnh báo.
- Không viết bài kiểm tự động cho script (chạy thật trên MySQL local; ca nạp, nạp lại không trùng, dọn, hoàn nguyên đều đã chạy và đối chiếu số).
