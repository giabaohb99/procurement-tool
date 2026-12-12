# RÀ SOÁT THIẾT KẾ KHO BA CẤP THEO VAI THỦ KHO VÀ KẾ TOÁN KHO

| | |
|---|---|
| Bản | 0.1 |
| Ngày | 12/12/2026 |
| Người phụ trách | agent rà độc lập |
| Trạng thái | Nháp |
| CR liên quan | bao-CR-810 |

Rà [plan.md bản 0.2](../plan.md) và [bản phác 8](../mockup-chi-tiet-kho.html) theo hai vai, đối chiếu mã trên cây làm việc ngày 12/12/2026
(`backend/app/modules/catalog/`, `backend/app/modules/stock/`, `backend/app/modules/goods_receipt/receiving_service.py`,
`backend/app/core/stock_codes.py`, `frontend-v2/src/modules/inventory/`) và tài liệu nền `doc/erp/kho/tai-lieu-ky-thuat/00`, `01`, `05`, `06`,
`doc/erp/kho/chuc-nang/03`, `04`. Không sửa mã, không chạy lệnh ghi dữ liệu.

Cách đọc: mỗi phát hiện có **mức** (chặn / nên sửa / gợi ý), vai phát hiện, mô tả kèm ví dụ số, dẫn chứng, đề xuất sửa. Số dòng của
bản phác là số dòng trong tệp HTML.

## Mục lục

1. [Tóm tắt](#1-tóm-tắt)
2. [Đối chiếu số trên bản phác](#2-đối-chiếu-số-trên-bản-phác)
3. [Phát hiện mức chặn](#3-phát-hiện-mức-chặn)
4. [Phát hiện mức nên sửa](#4-phát-hiện-mức-nên-sửa)
5. [Phát hiện mức gợi ý](#5-phát-hiện-mức-gợi-ý)
6. [Việc hằng ngày của hai vai: làm được không, mấy bước](#6-việc-hằng-ngày-của-hai-vai-làm-được-không-mấy-bước)
7. [Danh sách chỗ phải đổi mà mục 6 chưa ghi](#7-danh-sách-chỗ-phải-đổi-mà-mục-6-chưa-ghi)
8. [Kết luận](#8-kết-luận)

## 1. Tóm tắt

Hướng mô hình (một kho tổng, kho vật lý, kho con có loại) dễ hiểu hơn bốn ô cờ cũ và hợp với cách thủ kho nghĩ. Nhưng bản 0.2 coi
nhiều phần là *đã có* hoặc *giữ nguyên* trong khi mã chưa làm hoặc làm theo cách khác:

- Phiếu kho chỉ có **một kho ở đầu phiếu**; thiết kế lại cần một phiếu đưa hàng vào nhiều kho con (Kiểm xong, nhận hàng có phần lỗi).
- **Chuyển hai bước chưa có trong mã**, và bản phác (một phiếu bốn bước) khác thiết kế 01 (hai phiếu, không có trạng thái vận chuyển).
- Dữ liệu cũ có **tình trạng hàng ngược với loại kho con** (kho lỗi ghi *thường*, hàng `XL_` ghi *lỗi* trong kho thường), nên số sẽ
  đếm hai lần hoặc mất nếu giữ nguyên.
- **ĐMH chọn kho vật lý hay kho con** chưa chốt, mà đồng bộ ĐMH sang sổ kho chỉ chạy được khi mã kho trên ĐMH là kho có sổ.
- **Luật tính số mục 3 thiếu luật ở cấp kho vật lý** và chính bản phác đã lệch với nó.

Kết luận: **phải sửa thiết kế trước** (5 chặn, 15 nên sửa, 10 gợi ý; chi tiết ở mục 8).

## 2. Đối chiếu số trên bản phác

Đã cộng lại tay mọi số của CHA0012, NAP0144, NHG4680, NL0031, NL0052, NL0060, TP1103, BTP0207, KH0007 trên màn 2, 3, 6, 7, 8, 9, 11.

| Số | Kết quả |
|---|---|
| CHA0012 tại DEGOCT: 8.400 + 150 = 8.550; 8.550 × 2.950 = 25.222.500 | Khớp ở màn 2, 7, 11 |
| CHA0012 sổ của màn 7: 4.580 + 2.000 − 1.200 + 5.000 − 30 − 1.000 − 800 = 8.550; tiền 13.511.000 + 20.650.000 − 8.938.500 = 25.222.500 | Khớp |
| CHA0012 kho tổng: 8.550 + 2.000 + 1.000 = 11.550; 24.780.000 + 442.500 + 5.900.000 + 2.950.000 = 34.072.500; thiếu 12.000 − (10.400 + 1.000) = 600 | Khớp ở màn 3, 7, 8 |
| Báo cáo xuất nhập tồn màn 11: tổng 64.573.500 + 23.900.000 − 16.830.500 = 71.643.000 | Khớp |
| TP1103 kho tổng: 3.600 + 1.200 + 850 + 240 = 5.890; màn 8: 5.638 + 12 + 240 = 5.890 | Khớp ở màn 3, 8 |
| **TP1103 ở màn 2**: số 3.600 nằm ở cột **Chờ kiểm** (cột thứ năm, dòng 316) | **Lệch**: màn 8 coi 3.600 là dùng được (5.638 = 3.600 + 1.200 + 850 − 12) |
| **NAP0144 ở màn 2**: 22.000 nằm ở cột **Bán thành phẩm** (dòng 311) | **Lệch**: màn 8 (dòng 701) ghi kho con Bao bì |
| Ô số màn 2 *Mã có hàng lỗi / chờ kiểm 3 / 1* (dòng 265) | **Lệch**: bảng có 2 mã ở cột Chờ kiểm (NL0052, TP1103) |
| **CHA0012 màn 2 cột Đang chuyển tới 1.000** (dòng 310) | **Sai chiều**: PCK00041 đi từ DEGOCT sang AGRI (dòng 474, 573). Thiếu 1.600 = 10.000 − 8.400 đúng với *không tính* 1.000 này, nhưng mục 3 viết *đang vận chuyển* không nói chiều |
| **PNK00221** | **Ba nghĩa**: màn 5 là phiếu nháp 12/12 của DMH00530 vào DEGOCT › Nguyên liệu 18.500.000 (dòng 471); màn 8 là phiếu đã nhận NL0060 vào Kho cảng ngày 09/12 (dòng 710); màn 7 cho biết DMH00530 là CHA0012 (bao bì) 30.500.000 (dòng 596) |
| PCK00041 *Kho đi: trước 9.400, sau 8.400* (dòng 516) | **Lệch**: theo sổ màn 7, ngày 10/12 Bao bì có 10.200 trước, 9.200 sau; 9.400 / 8.400 là số hôm nay |
| Hộp Nhận hàng: *Kho tổng luôn khớp với số đã xuất* (dòng 526) | **Sai** khi chọn *Hao hụt*: kho tổng giảm 20 |
| PXK00388 xuất tiêu hủy, cột Giá trị *-* (dòng 475) | Lệch với mục 2.3 (Hủy *có giá trị để biết giá trị mất*) |
| Giá bình quân dự kiến 3.004 (dòng 600) | Đúng cả hai cách tính (theo kho con 55.280.000 / 18.400 = 3.004,3; theo kho vật lý 55.722.500 / 18.550 = 3.003,9), nhưng che mất câu hỏi giá bình quân tính ở cấp nào (N9) |

Không thấy số nào bị đếm hai lần **trên bản phác**; ca đếm hai lần, mất số nằm ở luật (C2, C3, C5).

## 3. Phát hiện mức chặn

### C1. Một phiếu chỉ có một kho, thiết kế cần một phiếu vào nhiều kho con

- **Vai:** thủ kho.
- **Mô tả:** Mục 4.3 viết *Kiểm xong* là **một phiếu chuyển, hai dòng**: phần đạt sang kho con Dùng được, phần không đạt sang Lỗi.
  Hộp Nhận hàng (màn 6) cho phần thiếu là *Hàng lỗi* vào kho con Lỗi của kho đến, trong khi phần còn lại vào Hàng DEGO. Màn 9 ghi
  *Kho con: Bao bì (theo từng dòng)*. Mã hiện tại để kho ở **đầu phiếu**: một phiếu chuyển chỉ có một kho đi và một kho đến, dòng tồn
  dựng từ kho của đầu phiếu.
  Ví dụ: NL0052 có 200 kg ở Chờ kiểm, kiểm xong 180 đạt, 20 lỗi. Cần 180 vào NLDEGO và 20 vào DEGOCTL; một phiếu chuyển của mã hiện
  tại chỉ đưa được cả 200 vào **một** kho.
- **Dẫn chứng:** `backend/app/modules/stock/model.py:91-92` (`warehouse_id`, `to_warehouse_id` ở `StockDoc`);
  `backend/app/modules/stock/posting_service.py:108-113` (`_line_key` lấy kho từ đầu phiếu); plan mục 4.3; bản phác dòng 526, 734.
- **Đề xuất:** chốt một trong hai và ghi vào mục 6:
  (a) **máy tách phiếu**: *Kiểm xong* sinh hai phiếu chuyển (đạt, không đạt) trỏ chung chứng từ gốc là phiếu nhập; nhận hàng có phần
  lỗi sinh phiếu nhận rồi phiếu chuyển nội bộ sang Lỗi. Không đổi bảng; đề xuất cách này.
  (b) thêm kho con ở từng dòng phiếu: đổi khóa dòng tồn, hàm xác nhận, khóa dòng, chốt sổ, báo cáo. Việc lớn, không nên làm trong đợt này.

### C2. Chuyển hai bước chưa có trong mã; bản phác khác thiết kế 01; hàng đang đi mất loại

- **Vai:** thủ kho, kế toán.
- **Mô tả:**
  1. Mục 4.2 và màn 6 coi chuyển hai bước là luồng màn hình. Trong mã, phiếu chuyển ghi **cùng lúc** bên ra và bên vào. Hàm lập phiếu
     nhận hàng đi đường (`build_transit_receipt`, `POST /api/stock/docs/{id}/transit-receipt`) và luật 23 (nhận không vượt số đã gửi)
     **chưa có** (tìm trong `backend/app` và `frontend-v2/src` không thấy). Mục 6 không ghi việc này.
  2. Bản phác vẽ **một** phiếu PCK00041 bốn bước (Nháp, Đã xuất, Đang vận chuyển, Đã nhận) và thẻ trạng thái *Đang vận chuyển* ở màn
     5. Thiết kế 01 mục 4.1 chọn **hai** phiếu (phiếu gửi vào kho đi đường, phiếu nhận trỏ phiếu gửi) và ghi *không cần cột trạng thái
     vận chuyển*. Bộ mã trạng thái phiếu chỉ có Nháp, Đã xác nhận, Đã hủy.
  3. Đang vận chuyển và Kho cảng mỗi kho chỉ có **một** kho con (mục 2.2) và tính vào kho tổng. Hàng lỗi, hàng chờ hủy, hàng giữ hộ
     chuyển đi xa cũng đi qua kho con đó.
     Ví dụ: chuyển 30 chai CHA0012 ở Hủy đi nơi tiêu hủy: lúc đang đi, kho tổng thành 11.580 thay vì 11.550 và giá trị cộng thêm
     88.500. Chuyển 5.000 KH0007 (giữ hộ) từ AGRI về DEGOCT: kho tổng tăng 5.000 cho một mã không phải của mình. Chuyển 150 chai lỗi
     về nhà máy: *Thiếu* ở kho tổng giảm 150 vì công thức cộng *đang vận chuyển* mà không xét tình trạng.
- **Dẫn chứng:** `posting_service.py:139-141`; `backend/app/core/stock_codes.py:31-34`; `doc/erp/kho/tai-lieu-ky-thuat/01-co-so-du-lieu-so-kho.md:239-243`;
  `doc/erp/kho/tai-lieu-ky-thuat/06-thiet-ke-phan-mem.md:68, 95`; bản phác dòng 456, 498-503; plan mục 2.2, 4.2.
- **Đề xuất:** ghi vào mục 6 là việc **mới**: dựng phiếu gửi, phiếu nhận theo 01 (hai phiếu), trạng thái *Đang vận chuyển* của
  danh sách là trạng thái **tính ra** (phiếu gửi đã xác nhận, nhận chưa đủ), không thêm mã trạng thái lưu. Ba lựa chọn khi nhận thiếu
  (còn đi, hao hụt, lỗi) ghi rõ mỗi lựa chọn sinh phiếu nào. Hàng ở hai kho hệ thống tính vào kho tổng và vào *Thiếu* theo
  **tình trạng và chủ hàng của dòng tồn** (giữ hộ không tính, lỗi không bù thiếu), còn hàng chờ hủy thì cấm chuyển qua Đang vận
  chuyển hoặc tách thêm kho con theo loại cho kho hệ thống.

### C3. Tình trạng hàng của dữ liệu cũ ngược với loại kho con: số đếm hai lần hoặc mất

- **Vai:** kế toán, thủ kho.
- **Mô tả:** Mục 6 nói *máy suy* `condition` từ loại kho con và *cột và khóa sổ giữ nguyên, không đổi dữ liệu cũ*; mục 7.3 nói dòng
  tồn cũ không đổi. Nhưng dữ liệu đang được ghi theo hai luật khác:
  - Thiết kế 03 mục 3 chốt *hàng lỗi nhập vào kho lỗi; tình trạng dòng tồn luôn là thường*. Mã làm đúng vậy: màn thủ kho và phiếu
    tự sinh từ ĐMH luôn ghi tình trạng 1.
  - Nạp tồn ban đầu đưa dòng `XL_...` vào **kho chính** với tình trạng *lỗi*.

  Sau migration, kho con Lỗi có dòng tình trạng *thường*, kho con Dùng được có dòng tình trạng *lỗi*. Hàm nào lọc theo tình trạng
  (đề xuất đặt hàng, tồn tại nơi gia công) và hàm nào lọc theo loại kho con sẽ ra hai số khác nhau.
  Ví dụ: kho lỗi NLDEGOL có 150 CHA0012 tình trạng *thường*. Báo cáo đề xuất đặt lọc `condition == NORMAL` nên tính 150 là dùng
  được: thiếu 1.450, trong khi màn 2 (theo loại kho con) ghi 1.600. Ngược lại, 40 NHG4680 nạp từ `XL_` nằm trong VTBBDEGO với
  tình trạng *lỗi*: cột Bao bì (theo loại) ghi 1.940 dùng được, cột Lỗi ghi 0.
- **Dẫn chứng:** `doc/erp/kho/chuc-nang/03-thu-kho-nhan-hang-theo-dmh.md:112-113`; `backend/app/modules/goods_receipt/receiving_service.py:525`;
  `backend/app/modules/stock/po_receipt_sync.py:440-441`; `backend/app/modules/stock/opening_import.py:8, 166, 243`;
  `backend/app/modules/stock/report_service.py:404` (đề xuất đặt), khoảng dòng 520-531 (tồn tại nơi gia công chia cột theo tình trạng); plan mục 6, 7.3.
- **Đề xuất:** ghi một luật duy nhất: **loại kho con quyết định dùng được hay không**; tình trạng chỉ còn phân biệt lỗi và thu hồi
  trong cùng kho con. Migration (hoặc script chạy sau) lập **phiếu chuyển nội bộ** để đổi tình trạng hoặc dời dòng tồn về đúng kho con
  (không sửa sổ, đúng luật một sổ). Viết lại mọi chỗ lọc theo tình trạng (mục 7 của báo cáo này). Sửa `opening_import`: dòng `XL_`
  nạp vào kho con Lỗi.

### C4. ĐMH chọn kho vật lý hay kho con chưa chốt, mà đồng bộ ĐMH sang sổ kho cần kho có sổ

- **Vai:** thủ kho, kế toán.
- **Mô tả:** Mục 10 để câu này *đưa vào lượt rà*, đề xuất ĐMH chọn kho vật lý. Mã hiện tại dựa vào mã kho trên lần giao ĐMH
  (`warehouse_code`) ở ít nhất sáu chỗ: bắt phần chênh, phiếu tự sinh từ ĐMH, danh sách kho nhận của màn thủ kho, lưu ĐMH, đang đặt
  chưa về, so phiếu nhập với ĐMH. Phiếu tự sinh chỉ lập được ở kho có sổ, không phải kho tổng.
  Ví dụ: ĐMH DMH00530 ghi kho DEGOCT (kho vật lý). Thu mua sửa số nhận 0 thành 10.000: phần chênh nằm chờ mãi với lỗi *Kho đã tắt
  sổ*, tồn Bao bì không tăng, màn 2 vẫn ghi *ĐMH đang về 10.000*. Ngược lại, nếu ĐMH ghi kho con mà người lập kế hoạch đặt mức tối
  thiểu ở kho vật lý, *đang đặt chưa về* không khớp mức (so chuỗi mã kho).
- **Dẫn chứng:** `po_receipt_sync.py:424-427`; `backend/app/modules/stock/receipt_delta.py:84-85`;
  `backend/app/modules/purchase_order/delivery_service.py:66-73`; `receiving_service.py:225-232`; `report_service.py:379-392, 567`;
  `backend/app/modules/purchase_request/warehouse_ref.py`; plan mục 10.
- **Đề xuất:** chốt trước khi lập trình. Đề xuất: ĐMH và YCMH **giữ mã kho con nhận mặc định** (Nguyên liệu về NLDEGO, bao bì về
  VTBBDEGO), thủ kho đổi được sang kho con khác cùng kho vật lý lúc nhận (Chờ kiểm, Lỗi). Ô chọn kho của YCMH, ĐMH, trợ lý AI và màn
  v1 chỉ hiện kho cấp 2 loại Dùng được; tên hiện dạng *Nhà máy Dego Cần Thơ › Nguyên liệu*. Mọi phép *đang đặt chưa về* cộng lên kho
  vật lý qua `parent_id`.

### C5. Luật tính số mục 3 thiếu luật cho cấp kho vật lý và lệch với bản phác

- **Vai:** thủ kho, kế toán.
- **Mô tả:**
  1. *Thiếu* = mức tối thiểu − (dùng được + đang vận chuyển + Kho cảng) không nói **ở cấp nào**. Ở kho vật lý, đang vận chuyển chiều
     đi hay chiều tới? Kho cảng có tính cho DEGOCT không? Bản phác màn 2 tính *không cộng gì* (CHA0012: 10.000 − 8.400 = 1.600),
     trong khi công thức chữ cho 10.000 − (8.400 + 1.000) = 600.
  2. *Kho tổng = tồn tại kho của mọi kho vật lý + Kho cảng + Đang vận chuyển*, mà mục 2.2 xếp hai kho hệ thống **là kho vật lý cấp 1**:
     đọc theo chữ thì cộng hai lần.
  3. Giá bình quân ở cấp kho vật lý và kho tổng (một số trên màn 2, 3, 7, 8) là bình quân gia quyền của các dòng tồn; mục 3 chưa ghi.
  4. Báo cáo *đề xuất đặt* đang có trừ cả *đang đặt chưa về* của ĐMH; *Thiếu* trên màn thì không. Cùng mã CHA0012 ở kho tổng: màn ghi
     *Thiếu 600* màu đỏ; báo cáo ghi 12.000 − 10.400 − 10.000 < 0, không cần đặt. Người lập kế hoạch dễ đặt lần hai.
- **Dẫn chứng:** plan mục 3 (dòng 79-94), mục 2.2; bản phác dòng 310, 367, 713; `report_service.py:395-440`.
- **Đề xuất:** viết bảng công thức **theo từng cấp**:

  | Số | Kho con | Kho vật lý | Kho tổng |
  |---|---|---|---|
  | Tồn | số dòng tồn | Dùng được + Chờ kiểm + Lỗi của kho con thuộc nó | tồn của kho vật lý thường + tồn hai kho hệ thống (theo tình trạng, chủ hàng ở C2) |
  | Dùng được | loại Dùng được | cộng kho con Dùng được | cộng kho con Dùng được của kho vật lý thường |
  | Đang tới | | phiếu gửi đã xác nhận có kho đích là kho này, chưa nhận; hàng ở Kho cảng có kho đích là kho này | toàn bộ Đang vận chuyển + Kho cảng |
  | Thiếu | | mức − (dùng được + đang tới) | mức − (dùng được + đang vận chuyển + Kho cảng) |
  | Giá bình quân | giá trị ÷ tồn của dòng tồn | tổng giá trị ÷ tổng tồn (không gồm Hủy, Giữ hộ) | như trên |

  Đổi tên số trên màn để khỏi lẫn với báo cáo: *Thiếu so với mức* (không trừ ĐMH) và *Cần đặt thêm* (trừ ĐMH đang về). Sửa cột
  *Đang chuyển tới* của CHA0012 ở màn 2 thành 0 và thêm một dòng ví dụ có hàng tới thật.

## 4. Phát hiện mức nên sửa

### N1. Mục 6 chỉ nhắc `warehouse_rules.py`, mà cờ cũ được đọc ở khoảng 30 chỗ

- **Vai:** kế toán (báo cáo), thủ kho (màn nhận hàng).
- **Mô tả:** `is_group`, `is_defect`, `uses_stock_ledger`, `warehouse_type` được đọc ở 12 tệp máy chủ, khoảng 20 tệp giao diện và
  17 tệp bài kiểm máy chủ. Nhiều hàm phải viết lại chứ không chỉ đổi tên cờ (gom kho tổng, phạm vi thủ kho, phiếu tự sinh, báo cáo).
  Danh sách đủ ở mục 7.
- **Đề xuất:** thêm danh sách đó vào mục 6, chia phần lập trình theo cụm (danh mục kho; màn thủ kho và đồng bộ ĐMH; báo cáo; màn mới).

### N2. `warehouse_type` chỉ ở cấp 1, nhưng mã đọc loại kho ở kho của phiếu (kho con)

- **Vai:** kế toán.
- **Mô tả:** Kho không chọn được ở YCMH, ĐMH là kho có loại trung chuyển, đọc ngay trên kho đó; báo cáo sổ tổng nhận ra hàng đi đường
  bằng loại của kho con. Khi loại chỉ còn ở cấp 1, kho con của Đang vận chuyển có loại 0 và hiện ra ở ô chọn kho của ĐMH; báo cáo
  không còn thấy hàng đi đường. Kho cảng là loại mới: phải nhận được hàng mua (phiếu nhập theo ĐMH) nhưng không hiện ở ô chọn của YCMH.
- **Dẫn chứng:** `backend/app/modules/catalog/warehouse_rules.py:125-127`; `stock_codes.py:12-19, 220`; `report_service.py:662`.
- **Đề xuất:** hàm chung *loại địa điểm của một kho* đọc theo cha; ghi luật của Kho cảng với ô chọn kho và với màn thủ kho.

### N3. Công ty ghi ở kho vật lý, mã đọc công ty ở kho con

- **Vai:** kế toán.
- **Mô tả:** Màn thủ kho lọc kho nhận theo `company_id` của kho con; phiếu tự sinh lấy công ty từ kho khi ĐMH không có; nạp tồn ban
  đầu cũng vậy. Kho con mới tạo theo mẫu sẽ có công ty trống nên **mọi** công ty nhận được hàng vào đó.
- **Dẫn chứng:** `receiving_service.py:229-231`; `po_receipt_sync.py:447`; `doc/erp/kho/chuc-nang/04-gop-ton-thu-mua-vao-so-kho.md` mục 4 (ca `company_id = 0`).
- **Đề xuất:** kho con chép công ty của kho vật lý lúc tạo và lúc sửa kho vật lý; khóa đổi công ty của kho vật lý khi kho con đã có phiếu.

### N4. Đổi loại kho con khi đã có tồn

- **Vai:** kế toán.
- **Mô tả:** Màn 4 cho chọn lại loại (*Dùng được ▾*) ở kho con đang có 64 mã. Đổi Nguyên liệu sang Lỗi thì giá trị dùng được, số
  thiếu, kho tổng của **cả các tháng trước** đổi theo, và tình trạng các dòng tồn không còn khớp loại (C3). Đổi sang Giữ hộ thì hàng có
  giá trị thành hàng không giá trị.
- **Dẫn chứng:** bản phác dòng 423-429; plan mục 2.3.
- **Đề xuất:** loại khóa sau khi kho con có phiếu, như mã kho con. Muốn đổi thì tạo kho con mới và chuyển hàng bằng phiếu.

### N5. Mức tối thiểu hai cấp chưa khớp bảng mức và báo cáo đề xuất đặt

- **Vai:** thủ kho (mức ở kho vật lý), kế toán / kế hoạch (mức ở kho tổng).
- **Mô tả:** Bảng mức tồn gắn `warehouse_id`; báo cáo đề xuất đặt cộng tồn có **cùng** `warehouse_id` với mức. Đặt mức ở DEGOCT (kho
  vật lý, không có dòng tồn) thì tồn đọc ra 0, mọi mã đều thiếu. Mức đang có (nạp từ tệp tồn ban đầu) nằm ở kho cũ, sau migration là
  kho con; mục 7 không nói dời mức lên kho vật lý.
  Ví dụ: mức CHA0012 = 10.000 ở DEGOCT, báo cáo ghi tồn 0, đề xuất đặt 10.000 trong khi kho có 8.400 dùng được.
- **Dẫn chứng:** `model.py:256-270`; `report_service.py:395-440`; `opening_import.py:316`; plan mục 3, 7.
- **Đề xuất:** mức chỉ đặt ở cấp 1 và cấp 0; báo cáo cộng tồn của kho con theo cha; migration dời mức cũ lên kho vật lý (cộng khi nhiều
  kho con cùng mã, in danh sách để duyệt).

### N6. Chốt sổ tháng gắn từng kho, mà kho con và kho hệ thống làm nó vỡ

- **Vai:** kế toán.
- **Mô tả:** Chốt sổ lưu theo `warehouse_id`; phiếu bị chặn khi tháng của kho đi hoặc kho nhận đã chốt. Với 7 kho con một nhà máy,
  chốt tháng 11 của DEGOCT là 7 lần chốt; quên một kho con thì vẫn ghi lùi được vào đó. Đang vận chuyển dùng chung cho mọi nơi: chốt
  nó tháng 11 thì chặn phiếu chuyển của **mọi** kho, không chốt thì hàng đi đường tháng 11 vẫn sửa được sau khi kế toán đã đối chiếu
  Misa. Kế toán chốt theo **công ty**, không theo ngăn kho.
- **Dẫn chứng:** `model.py:240-253`; `backend/app/modules/stock/rules.py:134-145`; plan mục 5 (menu Chốt sổ tháng), mục 10.
- **Đề xuất:** ghi luật ngay trong bản này dù màn để sau: chốt ở kho vật lý áp cho mọi kho con; hai kho hệ thống chốt theo công ty của
  dòng tồn; hoặc chốt theo công ty cho cả hệ. Chọn một, ghi *nếu đổi thì sửa gì*.

### N7. Hàng chờ hủy bị bỏ khỏi giá trị tồn, sẽ lệch Misa

- **Vai:** kế toán.
- **Mô tả:** Mục 2.3 và màn 11 coi *đưa sang kho con Hủy* là **xuất** và giá trị tồn *không gồm Hủy*. Trên sổ sách, hàng chờ hủy vẫn là
  hàng tồn của công ty cho tới khi có biên bản tiêu hủy và phiếu xuất. Đối chiếu cuối tháng với Misa sẽ lệch đúng phần chờ hủy.
  Ví dụ: tháng 12 DEGOCT có 88.500 (CHA0012) + 1.020.000 (NL0031) chờ hủy; ERP ghi giá trị cuối kỳ thấp hơn Misa 1.108.500 mà
  không có chứng từ nào giải thích.
- **Dẫn chứng:** plan mục 2.3, 4.6, 8; bản phác dòng 575, 664-665, 853.
- **Đề xuất:** hai số tách bạch: *Giá trị tồn sổ sách* (gồm Hủy, khớp Misa; báo cáo kế toán dùng số này) và *Giá trị tồn dùng
  được* (bỏ Hủy; màn kế hoạch dùng). Xuất nhập tồn cho kế toán không tính chuyển sang Hủy là xuất. Thêm dòng vào bảng mục 8 để kế
  toán xác nhận.

### N8. Chuyển giữa hai kho khác công ty và tiền của kho tổng khi chỉ được xem một công ty

- **Vai:** kế toán.
- **Mô tả:**
  1. Bản phác có PCK00038 AGRI (Dego Organic) sang MEKONG (Dego Holding) giá trị 120.000.000 là một phiếu chuyển thường. Mã ghi bên
     nhận bằng công ty **của phiếu**, nên hàng nằm ở MEKONG vẫn là của Dego Organic; kho MEKONG ghi công ty Dego Holding. Về thuế, hàng
     đổi pháp nhân là bán hàng nội bộ cần hóa đơn (luật 22, cặp phiếu nội bộ, đợt L5, chưa làm).
  2. Quyền xem tiền đi theo công ty. Kho tổng, Tồn kho, Chi tiết mã cộng giá trị của nhiều công ty trên một dòng (màn 3 *Công ty:
     Tất cả*). Người chỉ được xem tiền Dego Organic nhìn dòng CHA0012 thì thấy gì: tổng hai công ty, chỉ phần mình, hay trống?
- **Dẫn chứng:** `posting_service.py:108-111`; `report_service.py:106-118` (tiền theo phạm vi công ty);
  `backend/app/modules/stock/controller.py:33-35`; bản phác dòng 188, 479; plan mục 3 (cột tiền).
- **Đề xuất:** (1) phiếu chuyển giữa hai kho vật lý khác công ty: cảnh báo và yêu cầu chứng từ bán nội bộ, hoặc chặn cho tới L5; ghi
  vào mục 4. (2) Thêm ô lọc *Công ty* ở màn 3, 7, 8; ô tiền của dòng gộp nhiều công ty chỉ hiện khi người xem được xem tiền **mọi**
  công ty có trong dòng, không thì để trống kèm ghi chú; ghi luật này vào mục 3.

### N9. Giá bình quân tính ở cấp nào và mã kho Misa

- **Vai:** kế toán.
- **Mô tả:** Dòng tồn tách theo kho con, nên giá bình quân thật là **theo kho con**. Kho con Lỗi giữ giá lúc chuyển vào, có thể khác
  Bao bì. Misa tính giá xuất kho theo **mã kho Misa**; bản 0.2 đặt mã kho kế toán ở kho vật lý (mục 2.1), nghĩa là Misa bình quân
  cả bảy ngăn. Giá xuất của hai bên sẽ lệch dần. Bảng kê gửi kế toán hiện xuất **tên** kho của phiếu, không xuất mã Misa.
  Ví dụ: Bao bì CHA0012 giá 3.004 sau khi nhận DMH00530; Lỗi vẫn 2.950. Misa (một kho) ra một giá chung khoảng 3.003,9; phiếu xuất
  800 chai lệch khoảng 80 đồng mỗi lần, cộng dồn theo tháng.
- **Dẫn chứng:** `model.py:214-215, 233`; `report_service.py:717-760` (bảng kê); plan mục 2.1, 3; bản phác dòng 229, 600.
- **Đề xuất:** ghi rõ giá bình quân tính ở kho con (giữ như mã); mã kho Misa đặt được ở **kho con** (trống thì lấy của kho vật lý);
  bảng kê xuất mã Misa; phiếu chuyển giữa hai kho con cùng mã Misa thì không đưa vào bảng kê. Kế toán xác nhận cách đối chiếu giá.

### N10. Hàng giữ hộ: của ai, ở đâu, mã gì

- **Vai:** thủ kho, kế toán.
- **Mô tả:** Mục 6 nói phiếu vào Giữ hộ *máy ghi chủ hàng là khách*, nhưng dòng tồn tách theo **chủ hàng cụ thể** (`owner_id`).
  Không có ô chọn khách thì hàng của mọi khách gộp một dòng (`owner_id = 0`); trả hàng cho khách A không biết đã trả nhầm của khách B.
  Bộ mã chủ hàng còn loại *của nơi gia công* mà thiết kế bỏ. Mẫu kho con của **Nhà máy** không có Giữ hộ, trong khi nhận gia công cho
  khách là ở nhà máy. Hàng của khách phải có mã trong danh mục sản phẩm và thương hiệu (bản phác dùng thương hiệu *KHACH*).
  Ví dụ: AGRI giữ 5.000 KH0007; khách X gửi 3.000, khách Y gửi 2.000; khách X lấy lại 3.000, máy không biết còn 2.000 là của Y.
- **Dẫn chứng:** `model.py:142-143, 229-230`; `stock_codes.py:37-42`; plan mục 2.4, 4.5, 6; bản phác dòng 711.
- **Đề xuất:** phiếu vào, ra kho con Giữ hộ bắt buộc chọn chủ hàng (khách hoặc nơi gia công, chọn đúng người); thêm Giữ hộ vào mẫu Nhà
  máy (hoặc ghi lý do không có); ghi luật mã hàng của khách.

### N11. Phạm vi của thủ kho sau khi đổi mô hình

- **Vai:** thủ kho.
- **Mô tả:** *Kho mình* hiện cộng thêm kho lỗi cùng kho tổng bằng cờ `is_defect`; cờ bỏ thì luật này phải viết lại. Thủ kho AGRI
  phải bấm *Nhận hàng* trên phiếu gửi nằm ở kho Đang vận chuyển (không thuộc AGRI); bản 0.2 không nói ai được nhận. Kho cảng do ai
  giữ chưa ghi. Bản phác màn 10 viết *thủ kho chỉ thấy nhật ký của kho mình được giao*, nhưng phạm vi của phiếu kho và tồn chỉ lọc
  theo **công ty**, chưa có lọc theo kho.
- **Dẫn chứng:** `warehouse_rules.py:197-233`; `backend/app/core/scoping.py:391`; `backend/app/modules/stock/scope_guard.py`;
  bản phác dòng 804; plan mục 6 (thủ kho).
- **Đề xuất:** *kho mình* = kho vật lý được gán và mọi kho con; thủ kho kho đến được nhận phiếu gửi có kho đích là kho mình; ghi người
  giữ Kho cảng (thu mua nhập khẩu hay điều phối). Bỏ câu trên màn 10 hoặc ghi rõ là việc mới (lọc theo kho được gán).

### N12. Mã liên kết đặt ở kho vật lý sẽ đưa mã cũ về kho không có tồn

- **Vai:** thủ kho.
- **Mô tả:** Màn 2 và 4 ghi mã liên kết của DEGOCT là *NL_DEGO, VTBB_DEGO*. Thiết kế 04 mục 3.1 dùng mã liên kết để tra kho khi nhập
  liệu ĐMH, nạp tồn ban đầu, lưu lần giao. Tệp ĐMH cũ ghi *NL_DEGO* sẽ ra DEGOCT (kho vật lý) chứ không ra NLDEGO, và lần nhận không
  vào sổ được (C4).
- **Dẫn chứng:** bản phác dòng 230, 403; `doc/erp/kho/chuc-nang/04-gop-ton-thu-mua-vao-so-kho.md` mục 3.1.
- **Đề xuất:** mã cũ của từng ngăn đặt ở **kho con**; hàm tra kho theo mã liên kết chỉ trả kho cấp 2. Sửa số liệu bản phác.

### N13. Migration mục 7 còn sót ca và đụng thiết kế 04

- **Vai:** kế toán.
- **Mô tả:**
  1. *Kho có `is_group` thành kho vật lý*: thiết kế 01 cho phép kho tổng gom theo nghĩa xem (ví dụ *Tất cả kho tại nơi gia công*) và
     xếp nhiều tầng. Kho tổng kiểu đó không phải một địa điểm.
  2. *Kho có phiếu hoặc có tồn thành kho con*: kho chỉ có trong ĐMH, YCMH, `tab_inventory` (chưa bật sổ) không được nói tới.
  3. Nhiều kho trung chuyển cũ dồn vào hai kho hệ thống, mà mục 2.2 nói mỗi kho hệ thống **một** kho con.
  4. Thiết kế 04 mục 3 (đã duyệt hướng) dựng mỗi nơi một kho tổng với kho thường và kho lỗi, mã kho lỗi = mã kho thường + `L`
     (NLDEGOL, VTBBDEGOL). Bản 0.2 dùng mã kho vật lý + `L` (DEGOCTL) và *tạo thêm theo mẫu, không đụng kho con đã có*: nếu 04 chạy
     trước, DEGOCT sẽ có ba kho con Lỗi (NLDEGOL, VTBBDEGOL, DEGOCTL).
  5. Mức tối thiểu, chốt sổ, gán thủ kho đang trỏ kho cũ (N5, N6, N11).
  6. Ba mã KHOTONG, VANCHUYEN, KHOCANG có thể trùng mã đã có (`code` duy nhất).
  7. Màn v1 trên prod và ô chọn kho của YCMH, ĐMH sẽ thấy các dòng mới (kho tổng, kho vật lý, kho hệ thống) nếu không lọc (C4).
  8. Kho con chưa bật sổ (chưa qua đợt 04) hiện tồn 0 trên các màn mới; người dùng tưởng hết hàng.
  9. Tài liệu nền nói ngược bản 0.2 mà chưa ghi *thay bằng*: 00 (kho tổng là tên gom nhiều kho con), 01 mục 4.1 (lỗi là tình trạng trong
     cùng kho), 03 mục 3 và 4.1, 04 mục 3.
- **Dẫn chứng:** plan mục 7; `01-co-so-du-lieu-so-kho.md:215-243`; `04-gop-ton-thu-mua-vao-so-kho.md:38-55`;
  `03-thu-kho-nhan-hang-theo-dmh.md:112-113, 137`; `00-giai-thich-tu-ngu.md:100`; `warehouse_rules.py:54-72`.
- **Đề xuất:** viết bảng phân loại **mọi** dòng `tab_warehouse` (cấp, cha, loại, công ty, cách xử lý) để script in ra cho chủ dự án
  duyệt; ghép theo **loại** chứ không theo tên khi đối chiếu mẫu; chốt thứ tự với đợt 04 (đề xuất: đợt này trước, 04 sửa theo mô hình
  mới); kiểm trùng mã; hiện nhãn *Chưa bật sổ* ở kho con chưa bật; sửa 00, 01, 03, 04 trong cùng CR.

### N14. Kho cảng: hàng bị giữ kiểm, chi phí về sau, ĐMH khác kho

- **Vai:** kế toán, thủ kho.
- **Mô tả:** Hàng nhập khẩu thường bị giữ ở cảng để kiểm (kiểm dịch, kiểm tra chuyên ngành) hàng tuần, nhưng Kho cảng chỉ có một kho
  con và tính bù cho *Thiếu*. Thuế nhập khẩu, phí cảng, cước nội địa thường về sau phiếu nhập; giá trị 150.000.000 của NL0060 sẽ
  phải tăng sau. Hàng nhận vào Kho cảng trong khi ĐMH ghi kho DEGOCT: báo cáo so phiếu nhập với ĐMH, *ĐMH đang về* của DEGOCT cần
  luật.
- **Dẫn chứng:** plan mục 2.2, 3, 4.4; bản phác dòng 374, 710; `posting_service.py:357-383` (điều chỉnh chỉ đổi giá trị đã có).
- **Đề xuất:** ghi luật: hàng ở Kho cảng chưa thông quan không bù thiếu (hoặc thêm kho con Chờ kiểm cho Kho cảng); chi phí về sau ghi
  bằng phiếu điều chỉnh chỉ đổi giá trị (đã có trong mã) trỏ phiếu nhập gốc; phiếu nhập vào Kho cảng mang *kho đích* là kho trên ĐMH
  để màn kho đích thấy *đang tới*.

### N15. Bản phác lệch số, phải sửa trước khi dùng làm mẫu nghiệm thu

- **Vai:** thủ kho, kế toán.
- **Mô tả:** mục *Xong khi* 2 và 4 yêu cầu số trên màn khớp nhau và người lập trình đối chiếu với bản phác. Các chỗ lệch ở mục 2 của
  báo cáo này (TP1103, NAP0144, ô số 3 / 1, Đang chuyển tới, PNK00221, trước / sau của PCK00041, câu *kho tổng luôn khớp*, giá trị
  phiếu xuất hủy) sẽ thành bài kiểm sai.
- **Dẫn chứng:** bản phác dòng 265, 310, 311, 316, 471, 475, 516, 526, 710.
- **Đề xuất:** sửa tám chỗ đó trong bản phác 9.

## 5. Phát hiện mức gợi ý

| # | Vai | Mô tả | Dẫn chứng | Đề xuất |
|---|---|---|---|---|
| G1 | Kế toán | Màn 3 cột *trong đó lỗi* đứng ngay sau *Giá trị* nhưng hiện **số lượng** (150, 40, 12); ô số phía trên *Trong đó hàng lỗi 0,18 tỷ* lại là tiền. Dễ đọc 150 là 150 đồng | bản phác dòng 337, 362 | Đặt cột lỗi cạnh cột số lượng, đổi tên *Lỗi (số lượng)* |
| G2 | Thủ kho | Cột *Tính vào kho tổng* ở màn 4 trông như ô sửa được | bản phác dòng 422-429 | Ghi *máy suy từ loại*, hiện chữ xám |
| G3 | Thủ kho | *Tra cứu mã hàng* mở thẳng màn 7 của CHA0012, không có ô tìm mã | bản phác dòng 138, 545 | Thêm ô tìm mã ở đầu màn 7 |
| G4 | Thủ kho | *Kiểm xong* chỉ mở từ màn 2 khi chọn kho con Chờ kiểm; lần giao ĐMH đã có ô kết quả kiểm (`qc_result`) | plan mục 4.3, 5; `frontend-v2/src/modules/inventory/components/delivery-qc-dialog.tsx` | Mở được *Kiểm xong* từ phiếu nhập và từ lần giao; vẽ hộp Kiểm xong (ô đạt, ô không đạt, mặc định đạt hết) |
| G5 | Kế toán | Khối ĐMH ở màn 7 hiện đề nghị thanh toán và *đã trả 50%*; chỉ ghi *người có quyền xem giá* | bản phác dòng 593-598 | Ghi khóa quyền (đơn mua hàng, thanh toán) và phạm vi |
| G6 | Kế toán | Màn 9 *Thuế GTGT trên hóa đơn 3.296.000* tính từ thuế suất dòng (8% × 41.200.000), có thể lệch hóa đơn thật vài đồng; VAT không được khấu trừ, VAT nhập khẩu chưa có luật | `model.py:162`; bản phác dòng 740 | Đổi chữ thành *theo thuế suất dòng*; ghi luật VAT không khấu trừ vào giá vốn hay không |
| G7 | Kế toán | *ĐMH đang về* mục 3 lấy từ lần giao chưa nhận; hàm đang đặt chưa về lấy từ dòng ĐMH (`qty_remaining`). ĐMH chưa lập lần giao thì một bên có, một bên không | `report_service.py:379-392`; plan mục 3 | Chọn một nguồn, ghi vào mục 3 |
| G8 | Thủ kho | Nút *Lập phiếu* ở màn 2 nằm trên kho vật lý, mà kho vật lý không nhận phiếu | bản phác dòng 218 | Ghi: mở form với kho con đầu tiên loại Dùng được, đổi được |
| G9 | Thủ kho | Kiểm kê bản nhẹ là một phiếu cho một kho (kho con); kiểm cả DEGOCT là bảy phiếu; kiểm hàng giữ hộ, hàng ở nơi gia công chưa có luật | `posting_service.py:151-173`; plan mục 10 | Khi vẽ màn Kiểm kê: một lượt kiểm theo kho vật lý, máy tách phiếu theo kho con (cùng cách C1) |
| G10 | Kế toán | Hai kho hệ thống không có công ty (*Tất cả*) nhưng dòng tồn có công ty; báo cáo theo công ty cần ghi rõ lấy công ty của dòng tồn | bản phác dòng 201-202; `model.py:222` | Ghi vào mục 3: số theo công ty luôn lấy công ty của dòng tồn, không lấy của kho |

## 6. Việc hằng ngày của hai vai: làm được không, mấy bước

Đếm bước theo luật *mở đơn, bấm nút, xác nhận* (tối đa ba bước).

| Việc | Vai | Làm được với thiết kế 0.2? | Số bước | Ghi chú |
|---|---|---|---|---|
| Nhận hàng theo ĐMH, đủ hàng | Thủ kho | Được nếu chốt C4 | 3 | Màn đã có; thêm ô kho con |
| Nhận một phần vào Chờ kiểm, một phần dùng ngay | Thủ kho | Được, hai lần ghi | 6 | Mỗi lần ghi một kho; gợi ý cho ô *số vào Chờ kiểm* trên cùng hộp |
| Kiểm xong: đạt sang Dùng được, lỗi sang Lỗi | Thủ kho | **Không** (C1) | 4-5 | Mở kho, chọn kho con, Kiểm xong, gõ số, xác nhận |
| Nhận thiếu so với ĐMH | Thủ kho | Được | 3 | Như màn 9 |
| Chuyển giữa hai kho con | Thủ kho | Được | 3 | Mã đã có |
| Chuyển sang kho khác hai bước | Thủ kho | **Không** (C2) | 3 + 3 | Chưa có phiếu gửi, phiếu nhận |
| Nhận hàng chuyển tới, có hao hụt hoặc lỗi | Thủ kho | **Không** (C1, C2, N11) | 4 | Chưa rõ thủ kho kho đến có quyền trên phiếu ở kho Đang vận chuyển |
| Phát hiện hàng lỗi trong kho | Thủ kho | Được | 3 | Phiếu chuyển nội bộ sang Lỗi |
| Hàng hủy: đưa sang Hủy rồi xuất hủy | Thủ kho, kế toán | Được | 6 | Hai phiếu; giá trị xuất hủy phải hiện (N7) |
| Nhận và trả hàng giữ hộ của khách | Thủ kho | **Không đúng** (N10) | 3 | Không có ô chọn khách |
| Kiểm kê một kho vật lý | Thủ kho | Được nhưng bảy phiếu | nhiều | G9 |
| Tra tồn một mã | Thủ kho | Được | 2-3 | Thiếu ô tìm (G3) |
| Xem giá trị tồn, giá bình quân | Kế toán | Được, chưa rõ cấp tính giá | 1-2 | N9, C5 |
| Xuất nhập tồn theo kỳ | Kế toán | Được | 2 | Cần quyết Hủy có là xuất (N7) |
| Hàng ở cảng, hàng đang vận chuyển | Kế toán | Một phần (C2, N14) | 2 | Chi phí về sau chưa có luật |
| Đối chiếu với Misa | Kế toán | **Khó** (N7, N9) | | Lệch phần chờ hủy và giá bình quân |
| Chốt sổ tháng | Kế toán | **Không** (N6) | | Màn chưa vẽ, luật chốt theo kho con vỡ |
| Ai xem được tiền | Kế toán | Một phần (N8) | | Dòng gộp nhiều công ty chưa có luật |

## 7. Danh sách chỗ phải đổi mà mục 6 chưa ghi

Đọc cờ cũ hoặc giả định một kho là một ngăn (tìm ngày 12/12/2026):

| Tệp | Chỗ | Phải đổi |
|---|---|---|
| `backend/app/modules/catalog/warehouse_rules.py` | `check_parent`, `validate_warehouse`, `is_purchasing_warehouse`, `get_descendant_ids`, `_expand`, `get_keeper_warehouse_ids`, `guard_warehouse_deactivation` | Luật cấp, loại kho con, kho mình của thủ kho, gom theo cấp có lọc loại |
| `backend/app/modules/catalog/controller.py`, `schema.py` | Bộ lọc danh mục, ô `is_group`, `is_defect`, `uses_stock_ledger` | Cột cấp, loại kho con, ô địa chỉ mới |
| `backend/app/core/stock_codes.py` | `WarehouseType`, `NON_PURCHASING_WAREHOUSE_TYPES` | Thêm Kho cảng, bộ mã loại kho con, bộ mã cấp; chạy `gen_status_ts.py` |
| `backend/app/modules/stock/rules.py` | `_check_warehouses` (luật 3), `_check_period` (luật 8) | Chặn phiếu vào cấp 0, 1; chốt sổ theo N6 |
| `backend/app/modules/stock/posting_service.py` | Phiếu chuyển một bước | Hai bước (C2); tình trạng suy từ loại kho con (C3) |
| `backend/app/modules/stock/doc_service.py` | Lập phiếu, `dest_warehouse_id` | Phiếu gửi, phiếu nhận; Kiểm xong (C1) |
| `backend/app/modules/stock/po_receipt_sync.py` | `normal_warehouse_of`, `_load_group_context`, `_create_auto_doc` (tình trạng 1) | Kho con nhận theo C4, tình trạng theo loại |
| `backend/app/modules/stock/receipt_delta.py` | Mã kho có sổ | Theo C4 |
| `backend/app/modules/stock/report_service.py` | `build_reorder`, `_on_order`, `build_processor_stock`, `build_po_gap`, `build_group_book`, `build_accounting`, `_warehouse_ids` | Lọc theo loại kho con, gom theo cấp, mã Misa (N9), mức hai cấp (N5) |
| `backend/app/modules/stock/opening_import.py` | Dòng `XL_` vào kho chính với tình trạng lỗi; tạo kho tổng `is_group`; mức tối thiểu | Vào kho con Lỗi; mô hình mới |
| `backend/app/modules/goods_receipt/receiving_service.py`, `receiving_serializer.py`, `receiving_controller.py` | Kho nhận chọn được, `is_defect`, tình trạng 1 | Kho con theo kho vật lý, loại |
| `backend/app/modules/purchase_order/delivery_service.py`, `query_service.py` | `_ledger_codes` | Theo C4 |
| `backend/app/modules/purchase_request/warehouse_ref.py`, `backend/app/modules/assistant/tools/po_update.py`, `draft_tool.py` | Ô chọn kho của YCMH, ĐMH, trợ lý AI | Chỉ kho cấp 2 loại Dùng được (C4) |
| `backend/app/modules/export_log/registry.py` | Cột *Kho tổng*, *Sổ kho sản xuất* của tệp xuất danh mục kho | Cột cấp, loại |
| `frontend-v2/src/modules/inventory/` | `warehouse-crud.tsx`, `warehouse-columns.tsx`, `warehouse-detail-page.tsx` và bốn tab, `receipt-record-dialog.tsx`, `receipt-form.ts` (`findDefectSibling`), `stock-doc-line-fields.tsx` (ô tình trạng), `stock-balance-table.tsx`, `stock-report-filter-bar.tsx`, `stock-doc-table.tsx`, `receiving-list-page.tsx` | Màn mới 1-11, bỏ ô tình trạng chọn tay, kho con thay kho lỗi cùng kho tổng |
| `frontend-v2/src/modules/procurement/` | `purchase-order-detail.ts`, bảng lần giao ĐMH | Kho có sổ theo C4 |
| Bài kiểm máy chủ | 17 tệp: `test/backend/kho_factory.py`, `test_kho_*.py` (12 tệp), `test_nhan_hang_*_cr810.py` (3 tệp), `test_tro_ly_ghi_lan_nhan_kho_bat_so_cr810.py` | Sửa theo mô hình mới; thêm bài kiểm C2, C3, C5 |
| Bài kiểm giao diện | Khoảng 10 tệp `*.test.ts(x)` của `inventory` và 2 tệp của `procurement` | Như trên |
| Tài liệu | `00`, `01` mục 4.1, `05`, `06` của `tai-lieu-ky-thuat`; `chuc-nang/03` mục 3, 4.1; `chuc-nang/04` mục 3; `api.md` | Ghi *thay bằng* bản này (N13) |

## 8. Kết luận

**Phải sửa thiết kế trước** rồi mới lập trình.

| Mức | Số phát hiện | Mã |
|---|---|---|
| Chặn | 5 | C1 phiếu một kho; C2 chuyển hai bước chưa có và hàng đang đi mất loại; C3 tình trạng cũ ngược loại kho con; C4 ĐMH chọn kho nào; C5 luật tính số theo cấp |
| Nên sửa | 15 | N1 đến N15 |
| Gợi ý | 10 | G1 đến G10 |

Thứ tự sửa đề xuất: chốt C4 và C1 (hai quyết định của chủ dự án), viết lại mục 3 theo bảng ở C5, thêm vào mục 6 phần chuyển hai bước
(C2) và danh sách mục 7, viết lại mục 7 migration theo C3, N13; sửa bản phác (N15). Các mục N6, N7, N9 cần kế toán xác nhận, đưa vào
bảng mục 8 của plan. Sau đó cho một lượt rà ngắn chỉ trên phần đã sửa.
