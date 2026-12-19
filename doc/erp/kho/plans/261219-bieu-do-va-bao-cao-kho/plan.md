# BIỂU ĐỒ NHẬP XUẤT Ở CHI TIẾT MÃ VÀ LÀM LẠI MÀN BÁO CÁO KHO

| | |
|---|---|
| Bản | 0.1 (bản phác chờ duyệt) |
| Ngày | 19/12/2026 |
| Người phụ trách | Agent 5 (A1 Điều phối giao) |
| Trạng thái | Nháp: chờ chủ dự án duyệt bản phác, duyệt xong mới lập trình |
| Trạng thái kế hoạch | chờ duyệt |
| CR liên quan | bao-CR-810 (Kho), việc Kho số 6 và số 8 |
| Bản phác | [mockup-bieu-do-va-bao-cao.html](mockup-bieu-do-va-bao-cao.html) (số liệu giả) |
| Nguồn | Chủ dự án soát dev, A1 giao ngày 19/12/2026 |

## Mục lục

1. [Mục đích](#1-mục-đích)
2. [Đã làm trước (phần A)](#2-đã-làm-trước-phần-a)
3. [Biểu đồ nhập xuất ở chi tiết một mã](#3-biểu-đồ-nhập-xuất-ở-chi-tiết-một-mã)
4. [Màn danh sách báo cáo](#4-màn-danh-sách-báo-cáo)
5. [Biểu đồ tóm tắt trên từng báo cáo](#5-biểu-đồ-tóm-tắt-trên-từng-báo-cáo)
6. [Màu và cách vẽ](#6-màu-và-cách-vẽ)
7. [Ngoài phạm vi](#7-ngoài-phạm-vi)
8. [Câu chờ chủ dự án chốt](#8-câu-chờ-chủ-dự-án-chốt)
9. [Chia việc và thứ tự](#9-chia-việc-và-thứ-tự)
10. [Tiêu chí xong](#10-tiêu-chí-xong)

## 1. Mục đích

Chủ dự án soát dev và chê ba chỗ:

- **Chi tiết một mã** (`/inventory/items/<mã>`) chưa cho thấy hàng ra vào ra sao. Cần một biểu đồ hàng vào, hàng ra của mã đó, lọc được
  quý gần nhất hoặc khoảng ngày tự chọn.
- **Báo cáo kho** (`/inventory/reports/<mã báo cáo>`) chưa xong. Ví dụ báo cáo *Tuổi tồn và chi phí lưu kho*: dòng không bấm đi đâu
  được, không có hình nào để nhìn nhanh.
- **Danh sách báo cáo** (`/inventory/reports`) đang là lưới thẻ. Hiện có 10 báo cáo. Sau này 200 đến 300 mẫu thì lưới thẻ không tìm,
  không lọc được.

Người dùng cần nhìn một lần là biết: mã này dạo này vào nhiều hay ra nhiều, tồn đang lên hay xuống; báo cáo nào ở đâu; báo cáo đang
mở nói điều gì chính trước khi đọc bảng.

## 2. Đã làm trước (phần A)

Đã đẩy erp-v2 ngày 19/12/2026, commit `9513692e2`:

- Mọi báo cáo kho: bấm **mã hàng** mở `/inventory/items/<mã>`.
- Bấm **tên kho** mở màn kho đó (`/inventory/warehouses/<id>`), với người có quyền xem kho.

Phần tên kho bấm được nhờ id kho trong dòng báo cáo. A1 chốt ngày 19/12/2026 cho Agent 5 thêm ở `report_service.py`:

- Mỗi dòng có thêm các khóa id kho (`warehouse_id`, `to_warehouse_id`, `site_id`, `to_site_id`, `group_id`). Chỉ thêm khóa,
  không thêm cột, nên xuất Excel giữ nguyên.
- Bấm tên kho mở **kho vật lý** (`site_id`), kể cả ngăn Dùng được ẩn, Lỗi, Chờ hủy, Giữ hộ.
- Dòng gom theo mã Misa, dòng Kho tổng và kho cũ chưa xếp ba cấp không có `site_id`: tên in chữ thường.
- Giao diện không đoán id theo tên, vì kho con trùng tên giữa các kho vật lý (kho nào cũng có *Bao bì*).
- Ghi ở `doc/erp/kho/tai-lieu-ky-thuat/api.md` mục 5, dòng 19/12/2026.

## 3. Biểu đồ nhập xuất ở chi tiết một mã

### 3.1. Người dùng thấy gì

Màn chi tiết mã thêm một khối **Hàng vào ra** ngay dưới các ô số tồn, trên bảng chi tiết theo kho con. Xem bản phác, mục 1.

- **Ô chọn khoảng**:
  - các nút *Quý gần nhất* (mặc định), *6 tháng*, *Năm nay*, *Tự chọn*;
  - *Tự chọn* mở hai ô ngày;
  - khoảng đang chọn nằm trên đường dẫn (`?tu=...&den=...`), gửi đường dẫn cho người khác là họ thấy đúng khoảng đó.
- **Kho**: theo kho đang xem ở màn chi tiết mã (kho vật lý hoặc Kho tổng), không thêm ô chọn kho thứ hai.
- **Hai khung chung trục ngày**:
  - khung trên vẽ **đường tồn cuối mỗi tuần (hoặc tháng)**;
  - khung dưới vẽ **cột nhập hướng lên, cột xuất hướng xuống** quanh vạch 0.
  - Không vẽ chung một khung: tồn thường lớn gấp chục lần lượng vào ra một tuần, vẽ chung thì cột nhập xuất bẹp xuống đáy. Không dùng
    hai trục dọc vì người đọc dễ so nhầm hai thang số.
- **Một cột là một tuần** khi khoảng ngắn hơn hoặc bằng 92 ngày, **một tháng** khi dài hơn. Ví dụ: Quý gần nhất ra 13 cột tuần; Năm nay
  vào tháng 12 ra 12 cột tháng.
- **Rê chuột** lên một cột hiện hộp nhỏ:
  - khoảng ngày của cột (*Tuần 02/12 đến 08/12*);
  - nhập, xuất, tồn cuối;
  - số phiếu trong tuần.
- **Bấm một cột** mở *Sổ giao dịch* (KB02), lọc sẵn mã này, kho này và đúng khoảng ngày của cột. Người dùng đi từ hình xuống từng phiếu.
- **Dòng tóm tắt** dưới biểu đồ ghi tổng nhập, tổng xuất, tồn đầu và tồn cuối trong khoảng. Ví dụ: *Nhập 1.200, xuất 1.450, tồn đầu
  800, tồn cuối 550 (Cái).*
- **Không có dòng sổ nào trong khoảng**: không vẽ khung trống. Hiện một câu: *Mã này không vào ra trong khoảng đã chọn; tồn giữ ở 550
  Cái.*
- **Điện thoại**: hai khung xếp dọc như máy tính, bề ngang cuộn được nếu quá 13 cột. Rê chuột thay bằng chạm.

### 3.2. Cách tính (máy chủ)

Đường mới: `GET /api/stock/items/{product_code}/flow?site_id=&date_from=&date_to=&bucket=auto|week|month`. Quyền giống
`GET /items/{product_code}` (`stock.read`, cùng phạm vi).

Kết quả:

```json
{
  "unit_name": "Cái",
  "bucket": "week",
  "opening_qty": "800",
  "points": [
    { "start": "2026-09-22", "end": "2026-09-28", "in_qty": "120", "out_qty": "200", "end_qty": "720", "doc_count": 4 }
  ],
  "total_in": "1200",
  "total_out": "1450",
  "closing_qty": "550"
}
```

- Đọc thẳng `tab_stock_ledger`. Chỉ mục `ix_tab_stock_ledger_product_date` đã có sẵn, không cần thêm bảng.
- **Chuyển kho nội bộ không tính** là nhập xuất khi cả hai chân đều nằm trong kho đang xem:
  - xem một kho vật lý: chuyển giữa hai kho con của nó không tính;
  - xem Kho tổng: chuyển giữa các kho dưới nó không tính;
  - chuyển sang kho khác thì vẫn tính.
  - Lý do: chuyển nội bộ không làm tồn đổi, vẽ vào chỉ làm cột cao giả.
- **Phiếu hủy trừ vào đúng chiều của phiếu gốc**, không đổi chiều:
  - hủy một phiếu nhập 50 thì cột nhập của tuần đó giảm 50, không thành xuất 50;
  - tương tự với phiếu xuất.
  - Công thức: nhập = tổng dòng dương không phải hủy cộng tổng dòng âm là hủy; xuất = tổng trị tuyệt đối dòng âm không phải hủy trừ
    tổng dòng dương là hủy.
- **Tồn cuối mỗi cột** = tồn đầu cộng dồn số có dấu tới hết cột. Tồn đầu = tổng sổ trước ngày đầu.
- Chỉ đếm **hàng của mình và mọi tình trạng**, như số tồn đang hiện ở đầu màn chi tiết mã. Số trên hình phải khớp số đầu màn.

### 3.3. Thư viện

`recharts` (đã có trong `package.json`, đang dùng ở phân hệ Báo cáo và Thu mua). Không thêm thư viện mới.

## 4. Màn danh sách báo cáo

Xem bản phác, mục 2.

### 4.1. Người dùng thấy gì

- **Ô tìm** ở đầu màn: gõ tên, mã (*KB07*) hay chữ trong mô tả. Gõ *hạn dùng* ra KB05; gõ *kế toán* ra KB14. Tìm không phân biệt hoa
  thường, không phân biệt dấu (*ton kho* ra *tồn kho*).
- **Nhóm theo mục đích**, mỗi nhóm một tiêu đề và số báo cáo trong nhóm. Các nút nhóm đặt ngay dưới ô tìm, bấm để chỉ xem một nhóm.
- **Ghim**: mỗi dòng có nút ghim. Báo cáo đã ghim lên khối *Hay dùng* ở đầu màn.
- **Dạng danh sách gọn** thay lưới thẻ. Mỗi dòng một báo cáo: mã, tên, mô tả một dòng (dài thì cắt, rê chuột xem đủ), nút ghim. Bấm cả
  dòng mở báo cáo, không có cột Thao tác.
- **Không khớp gì**: *Không có báo cáo nào khớp chữ "abc".* kèm nút *Xóa chữ tìm*.

Bảng nhóm:

| Nhóm | Ý nghĩa | Báo cáo hiện có |
|---|---|---|
| Tồn | Đang còn gì, ở đâu, nằm bao lâu | KB05 Tồn theo lô và hạn dùng, KB07 Tuổi tồn và chi phí lưu kho, KB08 Tồn tại nơi gia công |
| Nhập xuất | Vào ra trong một khoảng | KB02 Sổ giao dịch, KB03 Xuất nhập tồn theo kỳ |
| Tiền | Giá trị hàng | KB16 Giá trị tồn theo kho |
| Kiểm soát | Chỗ cần xử lý: thiếu hàng, lệch số, hàng lỗi | KB06 Cần đặt thêm, KB12 So phiếu nhập kho với đơn mua hàng, KB13 Sổ tổng theo kho tổng, KB15 Hàng lỗi và chờ tiêu hủy |
| Gửi kế toán | Bảng gửi đi | KB14 Bảng kê gửi kế toán |

### 4.2. Dữ liệu

- Máy chủ thêm hai trường vào mỗi báo cáo trong `GET /api/stock/reports`:
  - `group`: một trong `stock`, `movement`, `value`, `control`, `accounting`;
  - `keywords`: chữ thêm để tìm, ví dụ KB05 có *hết hạn, date, lô*.
- Khai ở `ReportDef` của `report_service.py`.
- Máy chủ cũ chưa gửi `group` thì giao diện xếp theo bảng nhóm ở mục 4.1 (bảng cố định trong mã giao diện). Không có trong bảng thì vào
  nhóm *Khác*.
- **Ghim lưu trên máy** (`localStorage`, khóa theo người dùng). Đổi máy là mất ghim; xem câu Q2.
- Lọc và tìm chạy trên giao diện. 300 báo cáo vẫn nhẹ (mỗi báo cáo chỉ có tên, mô tả, nhóm), không cần phân trang máy chủ.

## 5. Biểu đồ tóm tắt trên từng báo cáo

Xem bản phác, mục 3 và 4.

### 5.1. Nguyên tắc

- Mỗi báo cáo có **một khối tóm tắt** phía trên bảng: vài ô số lớn, cộng **tối đa một biểu đồ**. Khối gập được; trạng thái gập nhớ theo
  từng báo cáo.
- **Số trên hình tính trên toàn bộ kết quả lọc**, không chỉ trang đang xem.
  - Vì vậy máy chủ trả sẵn khối `chart` trong kết quả báo cáo, cùng cách đang làm với `columns` và `summary`.
  - Giao diện chỉ vẽ theo bốn dạng dùng chung:
    - `tiles`: ô số;
    - `bar_h`: thanh ngang;
    - `stack_100`: một thanh chia phần;
    - `waterfall`: thác từ đầu kỳ tới cuối kỳ.
  - Báo cáo mới chỉ cần khai khối `chart` ở máy chủ, không viết thêm giao diện.
- **Bấm vào hình là lọc bảng**. Ví dụ: bấm phần *Không động* của thanh tuổi tồn thì ô lọc *Nhóm* chuyển sang *Không động*, bảng chỉ còn
  dòng đó.
- Báo cáo nào hình không nói thêm gì thì **chỉ có ô số**, không vẽ cho có.

### 5.2. Từng báo cáo

| Báo cáo | Ô số | Biểu đồ | Bấm vào hình |
|---|---|---|---|
| KB07 Tuổi tồn và chi phí lưu kho | Tổng giá trị tồn; chi phí lưu kho ước tính; số mã không động | Một thanh chia ba phần theo **giá trị**: Đang luân chuyển, Chậm, Không động; ghi số tiền và phần trăm từng phần | Lọc *Nhóm* |
| KB16 Giá trị tồn theo kho | Tổng giá trị sổ sách; phần đang chờ hủy | Thanh ngang mỗi kho vật lý, chia theo loại kho con (Nguyên liệu, Bao bì, Bán thành phẩm, Thành phẩm, Lỗi và chờ hủy) | Mở màn kho đó |
| KB03 Xuất nhập tồn theo kỳ | Đầu kỳ, nhập, xuất, cuối kỳ (giá trị) | Thác: đầu kỳ, cộng nhập, trừ xuất, cộng trừ chuyển và điều chỉnh, ra cuối kỳ | Không |
| KB05 Tồn theo lô và hạn dùng | Số lô đã hết hạn; số lô hết hạn trong 30 ngày | Thanh ngang theo nhóm hạn: Đã hết hạn, Trong 30 ngày, 31 đến 90 ngày, Trên 90 ngày, Không có hạn (giá trị) | Lọc *Hết hạn trong số ngày tới* |
| KB06 Cần đặt thêm | Số mã cần đặt; số mã đã hết sạch | Thanh ngang 10 mã thiếu nhiều nhất so với mức tối thiểu (phần trăm thiếu) | Mở chi tiết mã |
| KB08 Tồn tại nơi gia công | Tổng giá trị đang ở nơi gia công; số nơi | Thanh ngang theo nơi gia công, 8 nơi lớn nhất, còn lại gộp *Khác* | Lọc nơi đó |
| KB15 Hàng lỗi và chờ tiêu hủy | Giá trị Lỗi; giá trị Chờ hủy; số ngày nằm lâu nhất | Thanh ngang mỗi kho, chia Lỗi và Chờ hủy | Lọc *Loại* |
| KB13 Sổ tổng theo kho tổng | Tồn các kho con; đang đi đường; số dòng chuyển kho lệch | Chỉ ô số; ô lệch khác 0 thì có dấu cảnh báo và chữ *Lệch* | Lọc *Chỉ hàng đang đi đường* |
| KB12 So phiếu nhập kho với đơn mua hàng | Số dòng theo từng loại lệch | Chỉ ô số | Lọc *Loại lệch* |
| KB14 Bảng kê gửi kế toán | Số phiếu; tổng tiền | Chỉ ô số | Không |
| KB02 Sổ giao dịch | Tổng nhập, tổng xuất trong kỳ (đã có ở dòng *Cộng trong kỳ*) | Khi đã lọc đúng một mã: đường tồn sau từng giao dịch. Chưa lọc mã: không vẽ | Không |

### 5.3. Dạng khối `chart` máy chủ trả

```json
{
  "chart": {
    "kind": "stack_100",
    "title": "Giá trị tồn theo tuổi",
    "unit": "money",
    "filter_key": "age_group",
    "parts": [
      { "key": "moving", "label": "Đang luân chuyển", "value": "812000000" },
      { "key": "slow", "label": "Chậm", "value": "236000000" },
      { "key": "dead", "label": "Không động", "value": "94000000" }
    ]
  },
  "tiles": [
    { "label": "Tổng giá trị tồn", "value": "1142000000", "kind": "money" },
    { "label": "Chi phí lưu kho ước tính", "value": "11420000", "kind": "money", "hint": "1% một tháng" }
  ]
}
```

`filter_key` có giá trị thì bấm một phần sẽ đặt ô lọc đó bằng `key` của phần. Báo cáo chưa có khối `chart` thì không hiện gì thêm
(máy chủ cũ vẫn chạy).

## 6. Màu và cách vẽ

Theo skill `dataviz` và màu biểu đồ có sẵn của giao diện (`--chart-1` đến `--chart-4` trong `frontend-v2/src/index.css`, đã có cả bản
nền tối). Không đặt màu mới.

| Vai | Màu | Dùng ở |
|---|---|---|
| Nhập | `--chart-1` (xanh dương) | Cột nhập, phần nhập của thác |
| Xuất | `--chart-2` (cam) | Cột xuất, phần xuất của thác |
| Tồn | Màu chữ chính, đường 2 px | Đường tồn |
| Nhóm có thứ tự (tuổi tồn, nhóm hạn) | Một tông xanh dương, nhạt tới đậm | KB07, KB05 |
| Loại kho con | `--chart-1` đến `--chart-4` theo thứ tự cố định, *Lỗi và chờ hủy* màu xám `--chart-neutral` | KB16 |
| Cảnh báo (đã hết hạn, lệch) | Màu cảnh báo của hệ thống, **luôn kèm biểu tượng và chữ** | KB05, KB13 |

Đã chạy bộ kiểm màu của skill (`validate_palette.js`, nền sáng) trên bốn màu `--chart-1` đến `--chart-4` ngày 19/12/2026:

- Đạt mọi bước bắt buộc. Cặp gần nhau kém nhất với người mù màu là vàng và xanh lá, ΔE 9,1 (ngưỡng 8).
- Cảnh báo: xanh lá (2,82) và vàng (2,17) dưới mức tương phản 3:1 trên nền trắng.
- Vì vậy hình nào dùng hai màu này phải có nhãn số hiện sẵn hoặc nút *Xem dạng bảng*.

Luật vẽ:

- Một trục dọc cho mỗi khung, không vẽ hai trục.
- Màu đi theo loại, không theo thứ hạng: lọc bớt kho thì kho còn lại giữ màu cũ.
- Cột và thanh mảnh, đầu bo 4 px. Các phần cạnh nhau cách 2 px. Lưới nhạt.
- Có chú thích khi có từ hai dãy trở lên. Chỉ ghi số ở chỗ cần (đầu thanh, tồn cuối), không ghi số trên mọi điểm.
- Chữ dùng màu chữ, không dùng màu của dãy.
- Mọi hình có hộp rê chuột. Thêm nút *Xem dạng bảng* cho người không đọc được màu.

## 7. Ngoài phạm vi

- Người dùng **tự dựng báo cáo mới** (kéo thả cột, đổi biểu đồ). Màn danh sách chỉ chuẩn bị cho nhiều báo cáo; báo cáo mới vẫn do lập
  trình viên khai ở `ReportDef`.
- Biểu đồ **giá trị tiền** ở chi tiết mã. Bản này chỉ vẽ số lượng; tiền đã có ở các ô trên màn.
- Ghim dùng chung cả phòng.
- Gửi báo cáo định kỳ qua thư.

## 8. Câu chờ chủ dự án chốt

| Số | Câu | Em đề xuất |
|---|---|---|
| Q1 | *Quý gần nhất* là 90 ngày tính tới hôm nay, hay quý lịch (ví dụ quý 4: 01/10 đến hôm nay)? | 90 ngày tới hôm nay: luôn đủ 13 tuần, đầu quý không bị chỉ còn vài ngày |
| Q2 | Ghim báo cáo lưu trên máy (đổi máy là mất) hay lưu theo tài khoản? | Lưu trên máy trước; khi có hơn 30 báo cáo thì chuyển sang lưu theo tài khoản |
| Q3 | Khối tóm tắt trên báo cáo mặc định mở hay gập? | Mở; người dùng gập thì nhớ theo từng báo cáo |
| Q4 | Bảng nhóm ở mục 4.1 có đúng cách chủ dự án nghĩ không (KB15 ở *Kiểm soát* hay *Tồn*)? | Như bảng: KB15 ở *Kiểm soát* vì là hàng cần xử lý |

## 9. Chia việc và thứ tự

Lập trình chỉ bắt đầu khi bản phác được duyệt.

| Bước | Việc | Ai | Tệp | Chờ gì |
|---|---|---|---|---|
| 1 | Thêm id kho vào dòng báo cáo (mục 2) | Agent 5 (đã xong 19/12) | `backend/app/modules/stock/report_service.py` | Không |
| 2 | Màn danh sách báo cáo: tìm, nhóm, ghim, danh sách gọn | Agent 5 | `stock-report-list-page.tsx` và tệp mới `stock-report-*` | Duyệt bản phác |
| 3 | Máy chủ: `group`, `keywords` trong `ReportDef` | Chủ `report_service.py` | `report_service.py` | Duyệt bản phác |
| 4 | Đường `items/{mã}/flow` và bài kiểm (chuyển nội bộ, phiếu hủy, tồn khớp đầu màn) | Chủ phần máy chủ Kho | `item_detail.py` hoặc tệp mới cạnh nó, `warehouse_controller.py` | Duyệt bản phác |
| 5 | Khối *Hàng vào ra* ở chi tiết mã | Agent 5 | `stock-item-page.tsx` và tệp mới `stock-item-flow-*` | Bước 4, và Agent 2 đẩy xong cột Công ty |
| 6 | Khối `chart` và `tiles` cho KB07, KB16, KB03 trước; các báo cáo khác sau | Chủ `report_service.py` | `report_service.py` | Duyệt bản phác |
| 7 | Bốn dạng hình dùng chung và khối tóm tắt trên báo cáo | Agent 5 | `stock-report-summary-*` mới, `stock-report-table.tsx` | Bước 6 (giao diện làm trước được với dữ liệu giả trong bài kiểm) |

## 10. Tiêu chí xong

- Chi tiết mã có khối *Hàng vào ra*:
  - bốn nút khoảng; đổi khoảng thì đường dẫn đổi;
  - bấm cột mở KB02 đúng mã, kho, ngày;
  - tồn cuối khoảng bằng tồn đầu màn khi khoảng tới hôm nay.
- Bài kiểm máy chủ cho đường `flow` có đủ các ca:
  - chuyển kho con trong cùng kho vật lý không tính;
  - hủy phiếu nhập làm giảm cột nhập;
  - khoảng không có dòng sổ;
  - mã không có trong kho.
- Danh sách báo cáo:
  - tìm không dấu ra đúng;
  - lọc theo nhóm;
  - ghim lên đầu và giữ sau khi tải lại;
  - bấm dòng mở báo cáo.
- KB07, KB16, KB03 có khối tóm tắt; bấm hình KB07 lọc đúng nhóm.
- Cổng kiểm:
  - typecheck và lint cả cây 0 lỗi;
  - `vitest src/modules/inventory`;
  - pytest các bài báo cáo kho;
  - `python backend/scripts/kiem_tai_lieu.py` không thêm lỗi.
- Mở thử trên trình duyệt ở 1440 px và màn điện thoại, chụp ảnh gửi A1.
