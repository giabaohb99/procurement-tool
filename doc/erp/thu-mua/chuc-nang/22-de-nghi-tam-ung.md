# Đề nghị tạm ứng thu mua (PĐNTU) và cấn trừ vào đề nghị thanh toán

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.1 | 10/12/2026 | Phạm Lê Triết Giang | Nháp: bản xem thử đã chạy trên môi trường local (Env 2), chưa commit, chưa cấp mã CR | chưa cấp |

## Mục lục

1. [Bối cảnh và mục tiêu](#1-bối-cảnh-và-mục-tiêu)
2. [Từ ngữ](#2-từ-ngữ)
3. [User story](#3-user-story)
4. [Vai trò và quyền](#4-vai-trò-và-quyền)
5. [Vòng đời phiếu tạm ứng](#5-vòng-đời-phiếu-tạm-ứng)
6. [Chức năng chi tiết](#6-chức-năng-chi-tiết)
7. [Luật nghiệp vụ](#7-luật-nghiệp-vụ)
8. [Mô hình dữ liệu](#8-mô-hình-dữ-liệu)
9. [Đường API](#9-đường-api)
10. [Màn hình và mã nguồn](#10-màn-hình-và-mã-nguồn)
11. [Tiêu chí nghiệm thu](#11-tiêu-chí-nghiệm-thu)
12. [Phần chưa làm và câu hỏi chờ chốt](#12-phần-chưa-làm-và-câu-hỏi-chờ-chốt)

---

## 1. Bối cảnh và mục tiêu

Khi mua hàng, nhân sự thu mua thường phải chi tiền trước khi có hóa đơn: đặt cọc cho nhà cung cấp, trả phí vận chuyển, trả
một gói phần mềm bằng thẻ cá nhân. Hiện việc này làm bằng ba tệp Excel rời (mẫu 001/BM/PKT Đề nghị tạm ứng, mẫu 002/BM/PKT
Đề nghị thanh toán, mẫu 003/BM/PKT Phiếu đề xuất), mỗi mẫu lại có hai bản Nội bộ và Thuế. Người lập phải tự gõ lại số tiền đã
tạm ứng vào phiếu đề nghị thanh toán và tự trừ ra số còn phải chi hoặc phải hoàn lại.

Ví dụ thật trong bộ tệp mẫu: ngày 17/09/2026 tạm ứng 6.000.000 đồng cho gói phần mềm; ngày 30/09/2026 hóa đơn về là
5.912.516 đồng; phiếu đề nghị thanh toán ghi *Phải hoàn lại cho Công ty* 87.484 đồng.

Mục tiêu của chức năng:

- Ghi nhận khoản tạm ứng ngay trên công cụ thu mua, gắn với đúng đơn mua hàng và dòng hàng của đơn.
- Có luồng duyệt và in được hai mẫu phiếu Nội bộ và Thuế.
- Khi lập phiếu đề nghị thanh toán cho đơn, hệ thống tự tổng hợp tiền đã tạm ứng, trừ vào phiếu và tính ra số còn phải thanh
  toán hoặc số phải hoàn lại cho công ty.

## 2. Từ ngữ

| Từ | Nghĩa |
|---|---|
| PĐNTU | Phiếu đề nghị tạm ứng, mẫu 001/BM/PKT. Mã phiếu trên hệ thống: `PDNTU00001`. |
| PĐNTT | Phiếu đề nghị thanh toán, mẫu 002/BM/PKT. Trên hệ thống là Yêu cầu thanh toán (YCTT), mã `YCTT00001`. |
| ĐMH | Đơn mua hàng. |
| NSTM | Nhân sự thu mua, vai trò *Nhân viên thu mua*. |
| QLTM | Quản lý thu mua. |
| Cấn trừ | Lấy tiền đã tạm ứng trừ vào phiếu đề nghị thanh toán của cùng đơn. |
| Còn cấn trừ được | Tổng tạm ứng của phiếu trừ phần đã cấn trừ trên các PĐNTT còn hiệu lực. |

## 3. User story

### US-01. Lập phiếu đề nghị tạm ứng cho đơn mua hàng

Là **nhân sự thu mua** (hoặc Admin thu mua, Quản lý thu mua), tôi muốn **lập phiếu đề nghị tạm ứng ngay từ đơn mua hàng và khai
từng khoản chi theo dòng hàng của đơn**, để **công ty biết tôi cần ứng bao nhiêu, cho việc gì, và khoản đó gắn với đơn nào**.

Điều kiện chấp nhận:

- Trên chi tiết đơn mua hàng có nút *Tạo đề nghị tạm ứng*; bấm vào thì mở trang lập phiếu với đơn đã điền sẵn.
- Mỗi khoản chi chọn một dòng hàng của đơn hoặc *Cả đơn hàng*, có diễn giải và số tiền; tổng phiếu tự cộng.
- Chọn được hình thức Tiền mặt hoặc Chuyển khoản; chuyển khoản thì nhập tên, số tài khoản và ngân hàng thụ hưởng.
- Phiếu lưu ở trạng thái Nháp; còn Nháp thì sửa và xóa được.
- Không lập được phiếu cho đơn đã hủy hoặc đơn ngoài phạm vi tôi được xem.

### US-02. Gửi duyệt và duyệt phiếu tạm ứng

Là **người lập phiếu**, tôi muốn **gửi phiếu cho người có quyền duyệt**; là **Quản lý thu mua hoặc Admin thu mua**, tôi muốn
**duyệt hoặc từ chối kèm lý do**, để **khoản tạm ứng được kiểm soát trước khi chi tiền**.

Điều kiện chấp nhận:

- Phiếu đi đúng thứ tự Nháp, Chờ duyệt, Đã duyệt, Đã thanh toán; không nhảy cóc kể cả khi gọi thẳng API.
- **Người lập không tự duyệt, không tự từ chối phiếu của mình** (người chủ chốt 10/12/2026): máy chủ trả 403, giao diện ẩn
  hai nút và báo phiếu đang chờ người khác duyệt. Phiếu do Quản lý thu mua lập thì Admin thu mua hoặc một Quản lý thu mua
  khác duyệt. Ngoại lệ duy nhất: Quản trị hệ thống, để chạy trọn luồng khi kiểm thử.
- Từ chối bắt buộc ghi lý do; phiếu trở về Nháp, người lập thấy lý do ngay đầu trang, sửa rồi gửi lại.
- Chuyển khoản mà thiếu số tài khoản hoặc ngân hàng thì không gửi duyệt được.
- Mọi bước ghi vào *Lịch sử thao tác* của phiếu: ai, lúc nào, làm gì.

### US-03. Ghi nhận đã chi tạm ứng

Là **Quản lý thu mua hoặc Admin thu mua**, tôi muốn **ghi nhận phiếu đã được chi tiền**, để **từ lúc đó khoản tạm ứng mới được
tính là tiền nhân sự đang giữ của công ty và mới cấn trừ được**.

Điều kiện chấp nhận:

- Chỉ phiếu Đã duyệt mới ghi nhận chi được; sau khi ghi nhận, phiếu sang *Đã thanh toán* và khóa, không sửa, không xóa.
- Phiếu chưa ở trạng thái Đã thanh toán thì không xuất hiện trong phần cấn trừ của PĐNTT.

### US-04. In phiếu theo mẫu Nội bộ và mẫu Thuế

Là **người lập phiếu**, tôi muốn **in phiếu đề nghị tạm ứng theo mẫu 001/BM/PKT ở hai bản Nội bộ và Thuế**, để **trình ký và nộp
kế toán mà không phải gõ lại vào Excel**.

Điều kiện chấp nhận:

- Nút *In phiếu* có hai lựa chọn; trang in có công tắc đổi qua lại giữa hai mẫu.
- Mẫu Nội bộ in đủ người đề nghị, chức vụ, bộ phận, trưởng bộ phận và tên dưới ô ký.
- Mẫu Thuế để trống người đề nghị, chức vụ, bộ phận, trưởng bộ phận và tên dưới ô ký (đúng khác biệt giữa hai tệp Excel mẫu).
- Số tiền bằng chữ tự sinh; có bảng liệt kê từng khoản chi.

### US-05. Xem tình hình tạm ứng của một đơn

Là **nhân sự thu mua phụ trách đơn**, tôi muốn **nhìn thấy ngay trên đơn mua hàng các phiếu tạm ứng của đơn, đã cấn trừ bao nhiêu,
còn bao nhiêu**, để **biết mình còn giữ bao nhiêu tiền tạm ứng của đơn đó**.

Điều kiện chấp nhận:

- Chi tiết đơn có khối *Đề nghị tạm ứng của đơn này*: mã phiếu, ngày, người đề nghị, tạm ứng, đã cấn trừ, còn cấn trừ được,
  trạng thái; bấm mã phiếu thì mở phiếu.
- Đơn chưa có phiếu tạm ứng nào, hoặc người xem thiếu quyền đọc, thì khối tự ẩn.

### US-06. Cấn trừ tạm ứng khi lập phiếu đề nghị thanh toán

Là **nhân sự thu mua**, khi **lập phiếu đề nghị thanh toán cho đơn**, tôi muốn **hệ thống tự tổng hợp các khoản đã tạm ứng của
đơn (cho một, nhiều hoặc tất cả dòng hàng) và trừ vào phiếu**, để **phiếu ra đúng số còn phải thanh toán thêm hoặc số tôi phải hoàn
lại cho công ty**.

Điều kiện chấp nhận:

- Hộp *Tạo yêu cầu thanh toán* trên đơn có khối *Chi phí đã tạm ứng cho đơn*: liệt kê từng phiếu tạm ứng còn cấn trừ được,
  kèm chi tiết từng khoản chi theo dòng hàng; mặc định tick hết, bỏ tick được từng phiếu.
- Khối hiện ba dòng: Đề nghị thanh toán, Đã tạm ứng (cấn trừ), và kết quả. Kết quả là *Còn lại phải thanh toán* khi tiền thanh
  toán lớn hơn tạm ứng, là *Phải hoàn lại cho công ty* khi nhỏ hơn.
- Phiếu đề nghị thanh toán tạo ra có khối *Đã tạm ứng* trên trang chi tiết và trên bản in (bảng *Đã tạm ứng/thanh toán* của
  mẫu 002/BM/PKT được điền sẵn, ô tick và số tiền bằng chữ theo đúng kết quả).
- Xóa nháp hoặc từ chối phiếu đề nghị thanh toán thì tiền tạm ứng tự quay lại, cấn trừ được cho phiếu sau.

## 4. Vai trò và quyền

Khóa quyền mới: **`advance_request`** (nhãn *Đề nghị tạm ứng*, nhóm *Tài chính* trên màn Phân quyền). Phạm vi dữ liệu theo công
ty của đơn, phòng của người lập và người lập.

| Vai trò | Hành động | Phạm vi |
|---|---|---|
| Nhân viên thu mua (`pur_staff`), Nhân viên thu mua phòng (`pur_dept_staff`) | xem, tạo, sửa, xóa nháp, in, xuất | công ty |
| Admin thu mua (`pur_admin`) | như trên, thêm **duyệt** (gồm từ chối và ghi nhận đã chi) | tất cả |
| Admin thu mua phòng (`pur_dept_admin`), Quản lý thu mua phòng (`pur_dept_manager`) | như trên, thêm **duyệt** | công ty |
| Quản lý thu mua (`pur_manager`) | toàn quyền | tất cả |

- Lập phiếu còn đòi người lập **xem được đơn mua hàng** đó (phạm vi `purchase_order.read`).
- Cấn trừ vào phiếu đề nghị thanh toán đòi quyền tạo / sửa `payment_request` và quyền xem `advance_request` trên đúng phiếu tạm ứng.
- DB đang chạy không tự nhận khóa mới (seed không ghi đè phân quyền): chạy `backend/scripts/nap_quyen_de_nghi_tam_ung.py` một
  lần, script chỉ thêm dòng quyền còn thiếu.

## 5. Vòng đời phiếu tạm ứng

Cột `status` là số (luật R2), bộ mã `advance_status` ở `backend/app/core/advance_codes.py`.

| Mã | Trạng thái | Ý nghĩa | Thao tác tiếp theo |
|---|---|---|---|
| 1 | Nháp | Vừa lập, hoặc vừa bị từ chối trả về | Lưu, Gửi duyệt, Xóa |
| 2 | Chờ duyệt | Đã gửi, chờ QLTM hoặc Admin thu mua | Duyệt, Từ chối (bắt buộc lý do, trả về Nháp) |
| 3 | Đã duyệt | Được duyệt, chờ chi tiền | Ghi nhận đã chi tạm ứng |
| 4 | Đã thanh toán | Tiền tạm ứng đã tới tay người đề nghị | Chỉ xem và in; cấn trừ được trên PĐNTT |

Từ chối không có trạng thái riêng: phiếu về Nháp và giữ lý do của lần từ chối gần nhất; gửi lại thì lý do được xóa.

## 6. Chức năng chi tiết

| Mã | Chức năng | Mô tả | Trạng thái |
|---|---|---|---|
| CN-TM-TU-01 | Danh sách đề nghị tạm ứng | Menu *Tài chính > Đề nghị tạm ứng* (cũng có trong menu Thu mua). Lọc theo mã phiếu, mã đơn, trạng thái; xếp và phân trang tại máy chủ. Cột: mã phiếu, ngày, đơn, NCC, người đề nghị, số tiền, đã cấn trừ, còn cấn trừ được, hình thức, trạng thái. | có (bản xem thử) |
| CN-TM-TU-02 | Lập phiếu từ đơn mua hàng | Nút *Tạo đề nghị tạm ứng* trên chi tiết đơn; hoặc nút trên danh sách rồi tự chọn đơn (ô chọn có tìm kiếm). | có |
| CN-TM-TU-03 | Khai chi phí tạm ứng | Bảng khoản chi: dòng hàng của đơn hoặc *Cả đơn hàng*, diễn giải, số tiền, ghi chú; thêm, xóa dòng; tổng tự cộng. | có |
| CN-TM-TU-04 | Luồng duyệt | Gửi duyệt, Duyệt, Từ chối kèm lý do, Ghi nhận đã chi tạm ứng. Lịch sử thao tác ở cột phải. | có |
| CN-TM-TU-05 | Bản in hai mẫu | Mẫu 001/BM/PKT, Nội bộ và Thuế, in A4 dọc. | có |
| CN-TM-TU-06 | Khối tạm ứng trên đơn mua hàng | *Đề nghị tạm ứng của đơn này* trên chi tiết đơn. | có |
| CN-TM-TU-07 | Cấn trừ khi tạo PĐNTT | Khối *Chi phí đã tạm ứng cho đơn* trong hộp tạo yêu cầu thanh toán. | có |
| CN-TM-TU-08 | Khối *Đã tạm ứng* trên PĐNTT | Trang chi tiết và bản in phiếu đề nghị thanh toán. | có |
| CN-TM-TU-09 | Sửa phần cấn trừ trên PĐNTT nháp | Đã có đường API; chưa có nút trên giao diện (hiện muốn đổi thì xóa nháp, tạo lại). | đang làm |
| CN-TM-TU-10 | Thông báo chuông cho người duyệt và người lập | Chưa làm. | chưa |
| CN-TM-TU-11 | Đính kèm chứng từ, Trao đổi trên phiếu | Chưa làm. | chưa |
| CN-TM-TU-12 | Xuất Excel danh sách | Chưa làm (quyền `export` đã khai sẵn). | chưa |

## 7. Luật nghiệp vụ

1. **Một phiếu tạm ứng thuộc đúng một đơn mua hàng.** Nhà cung cấp, công ty của phiếu chụp từ đơn lúc lập.
2. **Tổng phiếu bằng tổng các khoản chi.** Khoản 0 đồng bị bỏ; phiếu phải có ít nhất một khoản lớn hơn 0; khoản chi trỏ sang
   dòng hàng của đơn khác bị từ chối.
3. **Chỉ phiếu Nháp sửa và xóa được.** Xóa là xóa mềm; mã phiếu không tái dùng.
   **Người lập không tự duyệt / tự từ chối phiếu của mình**, trừ Quản trị hệ thống; bước *Ghi nhận đã chi tạm ứng* không chặn
   người lập (người chủ chốt 10/12/2026: không cần, vì phiếu đã qua một người khác duyệt).
4. **Chỉ phiếu Đã thanh toán mới cấn trừ được**, và chỉ vào phiếu đề nghị thanh toán có dòng thuộc đúng đơn của phiếu tạm ứng.
5. **Không cấn trừ quá số còn lại.** Còn cấn trừ được = tổng phiếu trừ tổng đã cấn trừ trên các PĐNTT chưa xóa và chưa bị từ
   chối. Số này tính lúc đọc, không lưu, nên xóa nháp hoặc từ chối PĐNTT là tiền tự quay lại. Một phiếu tạm ứng cấn trừ được
   qua nhiều PĐNTT cho tới khi hết.
6. **Cấn trừ không đổi tổng đề nghị thanh toán.** PĐNTT vẫn mang đủ số hóa đơn (công nợ nhà cung cấp được trừ đủ khi ghi nhận
   đã chi). Phần tạm ứng chỉ quyết định dòng kết quả:
   - `Tổng đề nghị thanh toán - Tổng cấn trừ > 0`: *Còn lại phải thanh toán*, công ty chi thêm số này.
   - `< 0`: *Phải hoàn lại cho Công ty*, người tạm ứng nộp lại số này.
7. **Phần cấn trừ chỉ sửa được khi PĐNTT còn Nháp.**
8. **Một lần tạo PĐNTT có thể tách nhiều phiếu** (mỗi nhà cung cấp một phiếu): mỗi phiếu tạm ứng gắn vào phiếu đầu tiên có
   dòng thuộc đơn của nó; không tìm ra thì báo lỗi, không lặng lẽ bỏ qua.
9. **Tiền tạm ứng khác tiền treo trả trước (CR-268).** Trả trước là công ty chuyển thẳng cho nhà cung cấp trước khi có công nợ;
   tạm ứng là công ty đưa tiền cho nhân sự để nhân sự đi chi. Hai khối hiện riêng trong hộp tạo PĐNTT và cùng trừ vào số phải chi.

## 8. Mô hình dữ liệu

Ba bảng mới, không đổi bảng cũ. Migration `pdntu261210a_phieu_de_nghi_tam_ung.py`.

**`tab_advance_request`** (đầu phiếu, xóa mềm)

| Cột | Kiểu | Ghi chú |
|---|---|---|
| `code` | String(50) | `PDNTU` + id 5 chữ số |
| `po_id`, `po_code` | BigInt, String(50) | đơn mua hàng của phiếu |
| `supplier_code`, `supplier_name` | String | chụp từ đơn, là *Đối tượng* trên bản in |
| `company_id`, `department_id` | BigInt | công ty của đơn, phòng của người lập (dùng cho phạm vi) |
| `request_date` | String(10) | ngày đề nghị |
| `content` | Text | *Nội dung*; để trống thì tự ghi "Tạm ứng chi phí cho đơn mua hàng ..." |
| `payment_method` | SmallInt | 1 Tiền mặt, 2 Chuyển khoản |
| `bank_account_name`, `bank_account_no`, `bank_name` | String | thông tin chuyển khoản |
| `total` | Decimal(18,2) | tổng các khoản chi |
| `note`, `reject_reason` | Text | |
| `status` | SmallInt | 1 Nháp, 2 Chờ duyệt, 3 Đã duyệt, 4 Đã thanh toán |
| `approved_by`, `approved_at`, `paid_by`, `paid_at` | BigInt, DateTime | người và lúc duyệt, ghi nhận chi |

**`tab_advance_request_line`** (khoản chi): `request_id`, `po_item_id` (0 = cả đơn), `product_code`, `product_name` (chụp từ dòng
hàng), `description`, `amount`, `note`.

**`tab_payment_request_advance`** (cấn trừ): `payment_request_id`, `advance_id`, `amount`.

## 9. Đường API

Nhóm `advance_request` trên `/api/docs`. Mọi đường trả phong bì `{success, message, data}`.

| Phương thức | Đường | Mục đích | Quyền |
|---|---|---|---|
| GET | `/api/advance-requests` | Danh sách, có lọc, xếp, phân trang | `advance_request.read` |
| GET | `/api/advance-requests/by-order?po_code=` | Tổng hợp tạm ứng của một đơn | `advance_request.read` |
| GET | `/api/advance-requests/order-lines?po_id=` | Đầu đơn và dòng hàng để chọn khi lập phiếu | `advance_request.read` + xem được đơn |
| GET | `/api/advance-requests/{id}` | Chi tiết phiếu kèm khoản chi | `advance_request.read` |
| GET | `/api/advance-requests/{id}/print` | Dữ liệu in | `advance_request.print` |
| POST | `/api/advance-requests` | Lập phiếu Nháp | `advance_request.create` + xem được đơn |
| PATCH | `/api/advance-requests/{id}` | Sửa phiếu Nháp | `advance_request.write` |
| DELETE | `/api/advance-requests/{id}` | Xóa mềm phiếu Nháp | `advance_request.delete` |
| POST | `/api/advance-requests/{id}/submit` | Gửi duyệt | `advance_request.write` |
| POST | `/api/advance-requests/{id}/approve` | Duyệt | `advance_request.approve` |
| POST | `/api/advance-requests/{id}/reject` | Từ chối, body `{reason}` | `advance_request.approve` |
| POST | `/api/advance-requests/{id}/pay` | Ghi nhận đã chi tạm ứng | `advance_request.approve` |
| GET | `/api/advance-requests/settlement/{payment_request_id}` | Khối *Đã tạm ứng* của một PĐNTT | `payment_request.read` |
| PUT | `/api/advance-requests/settlement/{payment_request_id}` | Ghi lại phần cấn trừ của PĐNTT nháp | `payment_request.write` |

Đường cũ có thêm trường:

- `POST /api/payment-requests` nhận thêm `advance_offsets: [{advance_id, amount}]`.
- `GET /api/payment-requests/{id}` và `/print` trả thêm `advance_settlement: {items, advance_total, net_amount, remaining_to_pay, refund_to_company}`.

## 10. Màn hình và mã nguồn

| Màn | Đường dẫn | Tệp |
|---|---|---|
| Danh sách | `/finance/advance-requests` | `frontend-v2/src/modules/finance/pages/advance-request-list-page.tsx` |
| Lập và chi tiết | `/finance/advance-requests/new?po_id=`, `/finance/advance-requests/:id` | `pages/advance-request-detail-page.tsx`, `components/advance-request-lines-editor.tsx` |
| Bản in | `/print/advance-request/:id` (`?mau=thue` vào thẳng mẫu Thuế) | `pages/advance-request-print-page.tsx` |
| Khối trên đơn mua hàng | chi tiết ĐMH | `modules/procurement/components/purchase-order-advances-card.tsx` |
| Khối trong hộp tạo PĐNTT | chi tiết ĐMH, nút *Tạo yêu cầu thanh toán* | `modules/procurement/components/purchase-order-payment-dialog.tsx` |
| Khối *Đã tạm ứng* trên PĐNTT | chi tiết và bản in YCTT | `modules/finance/components/payment-request-advance-card.tsx`, `pages/payment-request-print-page.tsx` |

Mã nguồn backend: `backend/app/modules/advance_request/` (model, schema, service, controller), bộ mã
`backend/app/core/advance_codes.py`, phần nối ở `backend/app/modules/payment_request/` (schema, controller). Bài kiểm:
`test/backend/test_de_nghi_tam_ung_thu_mua.py` (16 bài).

## 11. Tiêu chí nghiệm thu

Kịch bản đã chạy tay trên local ngày 10/12/2026 với đơn PO00350 (công nợ còn 7.128.000 đồng):

| Bước | Thao tác | Kết quả mong đợi |
|---|---|---|
| 1 | Mở đơn, bấm *Tạo đề nghị tạm ứng* | Trang lập phiếu mở, đơn điền sẵn |
| 2 | Khai 2 khoản: đặt cọc 5.000.000 cho một dòng hàng, phí vận chuyển 3.000.000 cho cả đơn; bấm *Tạo phiếu* | Phiếu `PDNTU00001`, Nháp, tổng 8.000.000 |
| 3 | *Gửi duyệt*; một người khác có quyền duyệt bấm *Duyệt*, *Ghi nhận đã chi tạm ứng* | Trạng thái lần lượt Chờ duyệt, Đã duyệt, Đã thanh toán; lịch sử ghi đủ 4 bước; còn cấn trừ được 8.000.000 |
| 4 | Quay lại đơn | Khối *Đề nghị tạm ứng của đơn này* hiện phiếu, còn cấn trừ được 8.000.000 |
| 5 | Bấm *Tạo yêu cầu thanh toán* | Khối *Chi phí đã tạm ứng* liệt kê phiếu và 2 khoản chi; kết quả *Phải hoàn lại cho công ty* 872.000 |
| 6 | Tạo phiếu | YCTT có khối *Đã tạm ứng*: cấn trừ 8.000.000, phải hoàn lại 872.000; bản in tick *Phải hoàn lại cho Công ty*, bằng chữ "Tám trăm bảy mươi hai nghìn đồng chẵn" |
| 7 | In phiếu tạm ứng, đổi mẫu Thuế | Bốn dòng thông tin người và tên dưới ô ký để trống |

Ca ngược cần kiểm thêm: tạm ứng nhỏ hơn tiền thanh toán (ra *Còn lại phải thanh toán*); bỏ tick phiếu tạm ứng; xóa nháp YCTT
rồi tạo lại (tiền tạm ứng quay lại); từ chối phiếu tạm ứng không có lý do (bị chặn); nhân viên thu mua không thấy nút Duyệt.

## 12. Phần chưa làm và câu hỏi chờ chốt

Phần chưa làm (ngoài các dòng *chưa* / *đang làm* ở mục 6):

- Chưa cấp mã CR, chưa ghi sổ change-log và nhật ký task, chưa commit.
- Chưa có bài hướng dẫn sử dụng trên Trung tâm trợ giúp; chưa cập nhật bảng mục 1 của `tai-lieu-ky-thuat/api.md` (dựng bằng máy).
- Chưa có bài kiểm giao diện (vitest) cho các màn mới.
- Giao diện cũ (`frontend/`, đã đóng băng) không có chức năng này.

Câu hỏi chờ người chủ chốt:

1. **Đã chốt 10/12/2026:** người lập không được tự duyệt, tự từ chối phiếu của mình; bước *Ghi nhận đã chi tạm ứng* thì
   **không cần chặn** người lập (phiếu đã qua một người khác duyệt).
2. **Ai ghi nhận đã chi tạm ứng?** Đang gộp vào quyền duyệt (QLTM, Admin thu mua). Nếu kế toán mới là người chi thì cần vai trò riêng.
3. **Có hạn mức tạm ứng không?** Quy định chung trong tệp mẫu nhắc mức tối đa theo bộ phận và hạn quyết toán 30 ngày; bản này
   chưa kiểm hạn mức, chưa cảnh báo quá hạn.
4. **Tạm ứng không gắn đơn mua hàng** (ví dụ chi phí phần mềm không có ĐMH) có cần không? Bản này bắt buộc có đơn.
5. **Số tiền phải hoàn lại** có cần theo dõi tới khi nhân sự nộp lại không (thêm bước ghi nhận đã hoàn), hay chỉ in trên phiếu?
6. **Mẫu Thuế** ngoài việc bỏ tên người còn khác gì nữa không (tên pháp nhân, số phiếu)? Hai tệp Excel mẫu chỉ khác ở tên người.
7. **Số phiếu** trên bản in đang là `PDNTU00001`; mẫu giấy ghi dạng "mã phòng ban + số quy ước". Có cần đổi không?
