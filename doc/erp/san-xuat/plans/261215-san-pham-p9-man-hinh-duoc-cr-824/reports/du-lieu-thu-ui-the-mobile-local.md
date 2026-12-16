# Dữ liệu thử giao diện thẻ điện thoại và bảng máy tính, phần Sản phẩm (duoc-CR-835)

Ngày 16/12/2026. DB local `procurement` (compose), giao diện http://localhost:8083 (cổng dev 5174 của anh dùng cùng đường dẫn, đổi gốc địa chỉ). Chỉ ghi DB local; không đụng dev, prod, VPS; không sửa mã ứng dụng. Bổ sung cho lô `THUUI-` của CR-825 (không xóa, không sửa lô cũ `THUUI-*`, `THU825_*`, `NV*`, `ZZ-*`).

Script: `backend/scripts/nap_thu_ui_the_mobile_local_cr834*.py` (12 tệp, mỗi tệp dưới 110 dòng) + bài kiểm `test/backend/test_nap_thu_ui_the_mobile_local_cr835.py`. Mọi ghi đi qua **API thật** (TestClient trong tiến trình, phiên đăng nhập thật của tài khoản quản trị id 2, 275, 4) nên đủ luật dịch vụ, nhật ký, lịch sử thay đổi. Lô mang mã `THUUI2-*`, ghi chú `[THU UI 2]`, kho vật lý `UIT2A` đến `UIT2D`.

## 1. Đăng nhập

Dùng tài khoản `admin` hiện có của local (đủ quyền, thấy cả cột giá trị tồn kho). Muốn thử vai hạn chế dùng bốn tài khoản `THUUIMFG1` đến `4` của lô CR-825 (mật khẩu `Thu-Ui-2026`, xem `du-lieu-thu-ui-local.md` mục 1); nếu lô đó đã bị dọn thì tạo lại bằng script CR-825.

## 2. Bảng màn / tab, địa chỉ, mã, dữ liệu để xem

Id sẽ đổi mỗi lần dọn rồi nạp lại; **tra theo mã** ở ô tìm của danh sách. Id dưới đây là của lần nạp cuối (30 mã, id 18722 đến 18751; `THUUI2-X` có id = 18722 + thứ tự, ví dụ T01 = 18739).

| Màn / tab | Địa chỉ | Mã (id) | Dữ liệu để xem | Cách vào |
|---|---|---|---|---|
| Danh sách (thẻ trên điện thoại, bảng trên máy tính) | `/production/products` | 30 mã `THUUI2-*` | Tìm `THUUI2-`: 30 mã, **trang 1 có 25, trang 2 có 5** (cỡ trang 25). Lọc loại mã: 0 chưa phân loại 2, 1 bao bì 6, 2 nguyên liệu 6, 3 bán thành phẩm 3, 4 thành phẩm 13 (nhớ chọn loại mã, mặc định chỉ hiện 0, 1, 2) | Menu Sản xuất, Sản phẩm và Vật tư |
| Thẻ: ba trạng thái sử dụng | như trên | Đang dùng 24 mã; Tạm ngưng B02, N03, T08; Ngưng hẳn U02, B05, S03 | Huy hiệu xám với mã đã ngưng | Lọc trạng thái |
| Thẻ: có / không thương hiệu | như trên | Có: DEGO, IDA, AGRICARE, BAMBOO, DR.XANH, N2SBIO, PESTICIDEX. Không: U01, B03, B05, N03, N06, S03, T08 | Chip thương hiệu hiện / vắng | |
| Thẻ: tên dài, thông số dài | như trên | B03 và T07 (tên 200 ký tự, thông số 255, tên hóa đơn dài); N05 (tên 86 ký tự) | Cắt hai dòng, mục dài chiếm cả hàng | |
| Thẻ: phân loại tên rất dài, thiếu phân loại | như trên | B03 (phân loại "Tem Hologram bạc (tem chống hàng giả icare)"); S01 đến T13 và U01 không có phân loại | Chip phân loại dài / vắng | |
| Thẻ: ảnh đại diện | như trên | Có ảnh PNG nhỏ: B01, N01, T01, T02, T07; còn lại không ảnh (biểu tượng ảnh trống) | Ô ảnh bên trái thẻ | |
| Thẻ: HSD, quản lý lô, không theo dõi tồn | như trên | HSD 30 ngày N03; 180 ngày N02, N05, S01, T04, T05; 365 ngày B06; 730 ngày N01, N04, T01, T03, T07, T12, T13; 1095 ngày T02; các mã còn lại không có HSD. Quản lý lô: N01, N02, N03, N05, S01, T01, T02, T07, T13. Không theo dõi tồn: B05, T06 | Mục lưới HSD, Quản lý lô; chân thẻ "Không theo dõi tồn" | |
| Thẻ: thiết kế 0 đến 6, ghi chú thiết kế | như trên | 1 B03, 2 B04 và T03, 3 B01 và T02, 4 B06 và T01, 5 B02, 6 B05; còn lại 0 | Chân thẻ "Thiết kế: ..." | |
| Thẻ: pháp lý tay 0, 1, 2 | như trên | 1 (thiếu giấy tờ): B02, N05, T02; 2 (đủ giấy tờ): N04, T01, T04; còn lại 0 (thẻ đọc cột nhãn tay này) | Chân thẻ "Pháp lý (tay): ..." | |
| Thẻ: mã thành phẩm, mã thuế | như trên | HH-AB95 N01, HH2101 T01, HH2150 T03, HH-RUOT2 S02, HH2199 T07; thuế 3923 B01, 2933 N01, 3808 T01 và T07 | Mục "Thành phẩm" cả hàng | |
| Chi tiết mã, tab **Lịch sử mua hàng** | `/production/products/<id>`, tab Lịch sử mua hàng | B01 (6 dòng, 5 nhà cung cấp trong đó hai nhà tên rất dài, hai công ty, đổi đơn vị thùng, nhận hai lần, nhận thiếu, giá tăng 1.450 đến 1.710, một đơn hủy vắng mặt), N01 (5), N02 (3, đơn vị gram), N03 (2), N05 (1), S01 (3), T01 (3), T02 (2), B02 (3), B03 (2), B04 (2) | 33 ĐMH qua luồng thật (lập nháp, gửi duyệt, duyệt, thủ kho nhận); hai công ty DEGO và IDA; B01-07 là đơn hủy không hiện | Mở mã, tab |
| Tab **Tồn kho** | `/production/products/<id>`, tab Tồn kho | T01 (6 dòng) và T02 (5): nhiều kho; N01 (6), B01 (5) | 4 kho vật lý, 12 kho con; đủ 4 tình trạng (xem mục 4 về thu hồi); 4 lô; hai thương hiệu chính DEGO, IDA cộng AGRICARE (T04) và dòng "Đang vận chuyển" của T01; số lượng nhỏ (N04 0,75; T05 2,5) đến lớn (N06 1.250.000 gram, B01 60.000); các mã chỉ có phiếu nhập đầu kỳ (T04, T05, T09, T10, T11...) giá trị 0 hiện *Chưa có giá* | Mở mã, tab |
| Tab **Mã nhà cung cấp** | `/production/products/<id>`, tab Mã nhà cung cấp | N01 (4 cặp), N02 (4), B01 (4), B02 (2), B03 (2), N03 (2), T01 (3), S01 (2), T02, N05 | 25 cặp: 14 đã duyệt (cả mặc định), 9 chờ duyệt, 2 ngưng; quy đổi bao 25 kg, gram 0,001, thùng 100, can 20; cả ba tình trạng hàng (thường, lỗi, thu hồi); tên hàng bên họ dài (B03, 170 ký tự); nhà cung cấp tên dài (Thành Công, Cẩm Hùng) | Mở mã, tab |
| Màn Duyệt mã nhà cung cấp | `/production/supplier-codes/pending` | 9 cặp chờ của lô này (tổng chờ toàn hệ 20) | Thẻ có liên kết sang mã; cần `product.approve` (admin) | Menu Sản xuất |
| Tab **Định mức** (dòng ruột dạng thẻ) | `/production/products/<id>`, tab Định mức | T09 (nháp **0 dòng**, id bản 2084), T10 (**1 dòng**, 2085), T11 (**8 dòng**, 2086, ghim bản ruột), T13 (**32 dòng**, 2087), T12 (v1 hết hiệu lực 2089, v2 hiệu lực 2090, v3 nháp 2091), T03 (chỉ nháp, 2088), S01 (ruột, 2083) | T13 phủ vai 1 đến 13 (bao bì chứa, nắp, nhãn, nhãn thùng, thùng, hộp, vật tư khác, ruột, nguyên liệu, phụ gia, phí phối, phí đóng gói, chi phí khác), hao hụt 0,5 đến 3,5%, cách tính theo đơn vị đầu ra / theo thùng / theo hộp, bên lo bên mình / khách / nơi gia công, một dòng không lượng do nơi gia công lo; ghim bản ruột S01 (2083) ở T10, T11, T13 | Mở mã, chọn bản; hoặc `/production/boms/<id bản>` |
| Tab **Pháp lý** | `/production/products/<id>`, tab Pháp lý | T01 Sắp hết hạn (hồ sơ 1 bốn giấy, hồ sơ 2 ngưng kinh doanh); T02 Sắp hết hạn; T03 Hết hạn; T04 Còn hạn (hai ủy quyền vô thời hạn); T05 và N05 Hết hạn đang gia hạn; T06 Thiếu ngày; T07 và N01 hồ sơ theo thương hiệu (DEGO, IDA, nơi gia công), có bên cho thuê và nhận thuê, 5 giấy trong một hồ sơ; T08 và T10 **4 hồ sơ** khung riêng; T13 Chưa có hồ sơ áp dụng; B02 Thiếu giấy tờ và N04 Đủ (nhãn tay, không tên); U01 Không áp dụng | Mở mã, tab |
| Tên pháp lý (chi tiết) | `/production/legal-names/301` đến `309` | 9 tên `[THU UI 2]` | Giấy còn hạn, sắp hết (20, 45 ngày), quá hạn (200 ngày), đang gia hạn, vô thời hạn, thiếu ngày; hồ sơ nhiều giấy | Menu Tên pháp lý |
| Tab **Lịch sử thay đổi** | `/production/products/<id>`, tab Lịch sử thay đổi | T01 (8 dòng), T02 (11), B01 (10), N01 và N02 (9, do gắn tên pháp lý, đổi trạng thái) | Sửa quy cách, tên thương mại, hạn dùng, ghi chú thiết kế, mã thuế, tên hóa đơn, đổi trạng thái thiết kế và pháp lý; ba người sửa; có diff trước / sau | Mở mã, tab |

Số ĐMH: 33 (32 đã nhận, 1 hủy). Số phiếu kho: 16 do script lập, cộng 34 phiếu nhập tự sinh từ các lần nhận hàng.

## 3. Lệnh

Gói thành `RUN` (tên máy MySQL local và `server_uuid` của máy này là `dac3995880f3` và `3a526f2b-8d7d-11f1-8943-0242ac130002`; đổi nếu db bị tạo lại; lần đầu bị từ chối thì câu từ chối in mã máy):

```bash
RUN='docker compose exec -T -w /app -e PYTHONPATH=/app -e P7_LOCAL_DB_HOSTNAME=dac3995880f3 api python -m scripts.nap_thu_ui_the_mobile_local_cr834 --cho-ghi-local --xac-nhan-db procurement --xac-nhan-may 3a526f2b-8d7d-11f1-8943-0242ac130002 --thu-muc-sao-luu /tmp/p8-sao-luu'
```

| Việc | Lệnh |
|---|---|
| Xem trước (chỉ đọc) | `docker compose exec -T -w /app -e PYTHONPATH=/app api python -m scripts.nap_thu_ui_the_mobile_local_cr834 --dry-run` |
| Nạp cả lô (tự sao lưu trước 20 đến 30 giây, tự kiểm cuối) | `$RUN` |
| Chỉ kiểm các tab (không ghi dữ liệu; vẫn sao lưu) | `$RUN --chi-kiem` |
| **Dọn đúng lô** (mã `THUUI2-*`, 9 bản định mức, 25 cặp mã, 9 tên pháp lý cùng hồ sơ và giấy, 33 ĐMH và sổ kho kèm theo, 4 kho `UIT2*`, 4 lô, ảnh, phiên đăng nhập do script mở, nhật ký) | `$RUN --xoa-lo` |
| Ruff | `docker compose exec -T api sh -c "python -m ruff check scripts/nap_thu_ui_the_mobile_local_cr834*.py"` |
| Bài kiểm | `docker compose exec -T api python -m pytest test/backend/test_nap_thu_ui_the_mobile_local_cr835.py -q --timeout=120` |

Sao lưu: bản **trước mọi ghi của lượt này** (kiểm đọc được, kết thúc `Dump completed`, 266 MB, mode 0600, ngoài repo): `/Users/tmduoc/working/comapy/dego-holding/ket-qua-nap-p7/sao-luu-procurement-20261216-103642-truoc-the-mobile.sql`. Mỗi lệnh ghi còn tự dump vào `/tmp/p8-sao-luu` trong container api (xóa khi cần, mỗi bản ~265 MB).

## 4. Kết quả đã chạy thật trên MySQL local

- Nạp lần 1: 30 mã, 4 kho vật lý, 33 ĐMH, 16 phiếu kho, 4 lô, 25 cặp mã, 9 bản định mức, 9 tên pháp lý (14 hồ sơ, 27 giấy), 5 ảnh, lượt sửa lịch sử. Chạy lại: toàn bộ "đã có", chỉ lập thêm phiếu KHO-16 mới thêm, không trùng.
- **`--xoa-lo` đã thử thật** rồi nạp lại. Đối chiếu số dòng trước và sau dọn: lô cũ giữ nguyên (`THUUI-*` 10 mã, `THU825_*` + `NV*` + `ZZ-*` 170 mã); mọi bảng giảm đúng phần của lô này (mã -30, định mức -9, ĐMH -33, dòng tồn -51 về đúng 38 của trước lượt, phiếu kho -50, cặp mã -25, tên pháp lý -9, kho -24, ảnh -5, lô -4); nạp lại ra đúng số cũ. Phiên đăng nhập do script mở có `user_agent` riêng `nap-thu-ui-2` nên không lẫn với lô CR-825.
- Kiểm phiên admin (`--chi-kiem`): mọi tab kỳ vọng có dữ liệu, không 4xx/5xx; `/api/products?search=THUUI2-` tổng 30, trang 1 đủ 25, trang 2 còn 5; số mã theo từng loại khớp. Nhãn pháp lý máy tính phủ đủ 0 đến 8.
- Bài kiểm hẹp: 6 bài xanh (nhãn lô không trùng lô cũ, đủ nhánh mã, ĐMH và phiếu khớp bảng mã, mã NCC và pháp lý phủ đủ kết cục, bộ 8 và 32 dòng, ảnh PNG hợp lệ). Ruff sạch 12 tệp script và tệp bài kiểm.
- Không dùng trình duyệt để đo thẻ; nên anh mở tay `/production/products` ở khổ 390px.

## 5. Không tạo được, hoặc khác điều đã nhờ, và vì sao

- **Tình trạng hàng "thu hồi" chỉ ở kho con Chờ kiểm**: tình trạng của dòng tồn do LOẠI KHO CON quyết (Dùng được ra thường, Lỗi ra lỗi, Chờ kiểm ra chờ kiểm hoặc giữ thu hồi). Phiếu KHO-16 nhập S01, S02, N02 vào kho con Chờ kiểm với tình trạng 3 để có dòng thu hồi.
- **Nhãn pháp lý tay khi đã gắn tên pháp lý**: mã đã gắn tên (T01, T02, T04...) hiện nhãn tính từ giấy tờ, nhãn tay chỉ hiện ở mã không gắn tên (B02, N04). Thẻ danh sách vẫn hiện nhãn tay theo cột `legal_status` của từng mã.
- **Lô hàng**: không có đường API tạo lô, nên 4 lô thử chèn thẳng mô hình `StockLot` (ghi chú `[THU UI 2]`, dọn bằng `--xoa-lo`).
- **Dọn ĐMH và sổ kho bằng DELETE có điều kiện** (không có đường API xóa đơn đã nhận và phiếu đã xác nhận), khóa theo nhãn `[THU UI 2]`, tiền tố mã `THUUI2-`, kho `UIT2*`; đã đối chiếu số dòng như trên.
- **Cặp mã trạng thái "từ chối", bản định mức "chờ duyệt"**: hệ không có (xem báo cáo CR-825 mục 6).
- **Cảnh báo bản định mức**: T13 và T10 ghim bản ruột đang hiệu lực nên không có cảnh báo ghim hết hiệu lực; muốn thử cảnh báo đó phải cho S01 hết hiệu lực (chưa làm để khỏi phá dữ liệu để thử).
- **Chỉ dùng thành phần đang dùng** trong định mức (không dùng mã Tạm ngưng, Ngưng hẳn làm thành phần) để máy không cảnh báo; nên dòng định mức không có mã ngưng.
- **Giá trị tồn bằng 0 vì nhập đầu kỳ**: máy chủ không phân biệt "chưa có giá" với "giá 0".
- Mật khẩu: không đặt tài khoản mới; dùng `admin` của local.
