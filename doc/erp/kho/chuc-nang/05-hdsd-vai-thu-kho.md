# HƯỚNG DẪN SỬ DỤNG: GIAO VIỆC THỦ KHO VÀ NGƯỜI DUYỆT PHIẾU KHO (BẢN NHÁP)

| | |
|---|---|
| Bản | 0.1 |
| Ngày | 15/12/2026 |
| Người viết | Agent 4 (A1 Điều phối giao) |
| Trạng thái | Nháp, **chưa đưa lên Trung tâm trợ giúp**. Mục 6 (người duyệt) chờ phần duyệt phiếu kho của Agent 2 lên mới dùng được |
| Căn cứ | [phase-02 mục 7.3, 12.6, 18 (G18)](../plans/261212-mo-hinh-kho-va-man-chi-tiet/phase-02-chuyen-hai-buoc-va-mau-in.md); luật 21 ở [tệp 01 sổ kho](../tai-lieu-ky-thuat/01-co-so-du-lieu-so-kho.md); mã `seed.py` (`stock_keeper`), `stock/rules.py`, `setting/service.py`, `approval/flow_model.py` |

Bài dành cho **quản trị hệ thống** và **quản lý kho**: giao một người làm thủ kho, cấu hình ai được xác nhận phiếu, khai người duyệt
phiếu kho. Thủ kho không cần đọc bài này.

## 1. Thủ kho làm được gì

Vai **Kho sản xuất — Thủ kho** là vai mẫu cho người giữ một hay vài kho. Ví dụ: chị Lan giữ kho vật lý *AGRI*.

| Chị Lan làm được (chỉ ở kho được giao) | Chị Lan không làm được |
|---|---|
| Xem tồn của kho AGRI và các kho con của nó | Xem tiền: mọi ô giá, thành tiền để trống, kể cả trên bản in |
| Lập, sửa, xóa phiếu kho nháp | Hủy một phiếu đã xác nhận, kể cả phiếu nhận do chính mình ghi |
| Xác nhận phiếu xuất, phiếu chuyển đi từ AGRI | Xuất danh sách ra tệp Excel |
| Nhận hàng chuyển đến AGRI, ghi lần nhận hàng theo đơn mua hàng | Sửa tồn, chốt sổ tháng |
| In phiếu | Làm gì ở kho khác (thấy phiếu, tồn của kho BS chẳng hạn) |

Phiếu chị Lan tự lập thì luôn thấy, dù kho trên phiếu không phải của chị.

## 2. Giao một người làm thủ kho: hai bước, thiếu bước nào cũng không chạy

**Bước 1: gán vai.** Màn *Quản trị › Phân quyền tài khoản*, mở tài khoản chị Lan, thêm vai **Kho sản xuất — Thủ kho**. Vai đã khai sẵn
phạm vi *của mình*, không phải chỉnh gì thêm.

**Bước 2: gán kho.** Màn *Kho › Danh mục kho*, bấm dòng kho vật lý *AGRI* để mở *Chi tiết kho vật lý*. Ở ô **Thủ kho** bấm **Gán thủ
kho**, chọn tài khoản chị Lan, chọn công ty:

- Để trống công ty: chị Lan làm việc với hàng của **mọi công ty** trong kho AGRI.
- Chọn *Dego Organic*: chị chỉ thấy, chỉ ghi phiếu và đơn mua hàng của Dego Organic trong kho AGRI.

Gán ở kho vật lý là gồm **mọi kho con** của nó (Dùng được, Chờ kiểm, Lỗi, Giữ hộ, Hủy). Không gán ở từng kho con.

Bước 2 cần quyền phân quyền (`role.write`), thường là quản trị hệ thống.

**Kiểm lại:** nhờ chị Lan mở màn *Kho › Phiếu kho*. Thấy phiếu của kho AGRI là xong.

## 3. Lỗi hay gặp khi giao việc

| Thủ kho thấy | Vì sao | Sửa |
|---|---|---|
| Dòng *Chưa được giao kho nào. Liên hệ quản lý kho để được giao.*, danh sách trống | Đã gán vai nhưng **chưa làm bước 2** | Gán kho ở *Chi tiết kho vật lý* |
| Thấy kho AGRI nhưng không thấy đơn mua hàng của Dego Lab về AGRI | Bước 2 đã chọn công ty *Dego Organic* | Gán thêm một dòng cho Dego Lab, hoặc gỡ dòng cũ rồi gán lại với công ty để trống |
| Bấm *Xác nhận* phiếu chuyển từ BS về AGRI bị báo không thuộc kho được giao | Phiếu chuyển do thủ kho **kho giao hàng** (BS) xác nhận xuất; thủ kho AGRI chỉ **nhận hàng** | Báo thủ kho BS xác nhận xuất |
| Ghi nhận hàng sai số (gõ 890 thay 980) | Thủ kho không tự hủy phiếu nhận | Báo quản lý kho hủy phiếu nhận, rồi bấm *Nhận hàng* lại |
| Không thấy giá trên phiếu, trên bản in | Đúng thiết kế: vai thủ kho không xem tiền | Cần xem tiền thì gán thêm vai (mục 4) |

## 4. Một người kiêm thủ kho và quản lý kho

Hiện nhiều kho chỉ có một người vừa giữ kho vừa quản lý. Cách làm: **gán thêm** vai *Kho sản xuất — Quản lý sản xuất* cho người đó, giữ
nguyên vai thủ kho. **Không sửa** vai thủ kho để thêm quyền: vai thủ kho dùng chung cho mọi thủ kho, sửa một chỗ là mọi thủ kho cùng đổi.

Sau này tách hai vị trí thì gỡ vai quản lý khỏi người đó, không phải sửa gì khác.

## 5. Người xác nhận phải khác người lập (luật 21)

Màn *Quản trị › Cấu hình hệ thống*, ô **Kho sản xuất: người xác nhận phải khác người lập**. Ô này **bật sẵn**.

Khi bật, những việc sau phải do người khác người lập phiếu làm:

- Xác nhận phiếu điều chỉnh và phiếu xuất hủy.
- Hủy một phiếu đã xác nhận (trừ lần nhận hàng ghi từ màn *Nhận hàng theo ĐMH*).
- Khi phần chuyển hủy lên (phase-02): xác nhận phiếu chuyển hàng vào kho con Hủy.

Ví dụ: anh Minh (Điều phối) lập phiếu xuất hủy 300 nhãn in sai. Anh Minh bấm *Xác nhận* bị chặn với câu *Phiếu điều chỉnh và phiếu
xuất hủy phải do người khác người lập xác nhận*. Chị Lan, thủ kho kho đó, bấm *Xác nhận* thì được.

Phiếu máy tự sinh (từ đơn mua hàng) không bị luật này chặn.

**Khi nào tắt:** kho chỉ có **một người** vừa lập vừa xác nhận. Tắt thì người lập tự xác nhận, tự hủy được; ô cấu hình áp cho **mọi
kho**, nên chỉ tắt khi không kho nào cần hai người.

## 6. Khai người duyệt phiếu kho (khi bật duyệt phiếu kho)

> Phần này dùng khi phần duyệt phiếu kho đã lên, và quản trị đã bật phiếu kho ở *Phê duyệt › Bật bộ máy duyệt* (mặc định tắt). Phiếu kho **xác nhận trước, duyệt sau**: duyệt không chặn hàng đi, kết quả duyệt chỉ
> ghi vào lịch sử và lên ô ký của bản in.

Luồng duyệt khai ở *Phê duyệt › Luồng duyệt*, loại chứng từ phiếu kho. Mỗi bước có ô **Cách chọn người duyệt**.

### 6.1. Người duyệt phải đọc được phiếu kho

Người được khai vào bước phải có quyền **đọc và in phiếu kho**, phạm vi **công ty**. Cách dễ nhất: gán vai **Kho sản xuất — Kế toán
kho** (vai này có sẵn hai quyền đó, kèm xem tiền).

Thiếu quyền thì người duyệt bấm chuông mở phiếu sẽ gặp màn *không có quyền*: việc chờ duyệt nằm đó mà không ai mở được phiếu. Màn khai
luồng **không chặn** khi khai người thiếu quyền, nên người khai phải tự kiểm.

### 6.2. Nên chọn và nên tránh

| Cách chọn người duyệt | Dùng cho phiếu kho? | Vì sao |
|---|---|---|
| **Người cụ thể** | **Nên dùng** | Biết đúng người, kiểm trước được người đó có quyền đọc phiếu kho. Mỗi công ty một luồng riêng, bước kế toán là kế toán của công ty đó |
| **Theo vai trò** | **Nên dùng** | Ví dụ vai *Kho sản xuất — Kế toán kho*: ai giữ vai cũng có quyền đọc phiếu. Lưu ý: cách này không lọc công ty; nhiều công ty dùng chung một vai thì khai luồng riêng từng công ty với *Người cụ thể* |
| Trưởng bộ phận người nộp | Nên tránh | Người nộp là người bấm xác nhận (thường là thủ kho). Trưởng bộ phận của thủ kho thường không có quyền đọc phiếu kho |
| Quản lý trực tiếp người nộp | Nên tránh | Như trên: quản lý trực tiếp của thủ kho thường không có quyền phiếu kho; hồ sơ chưa gán còn lùi về trưởng bộ phận |
| Lên N cấp quản lý | Nên tránh | Như trên, càng lên cao càng xa phiếu kho |
| Người có quyền duyệt (theo phân quyền) | Nên tránh | Trả về người có quyền xác nhận phiếu kho, tức chính thủ kho và quản lý kho, không phải kế toán |

Phiếu máy tự sinh không có người nộp hợp lệ: bước nào cần người nộp thì khai **người dự phòng** trên bước đó.

### 6.3. Ví dụ khai một luồng

Luồng *Phiếu kho Dego Organic*, điều kiện công ty Dego Organic, loại phiếu *Chuyển giữa hai kho* và *Xuất hao hụt*:

1. Bước 1, *Người cụ thể*: chị Hoa, đã gán vai *Kho sản xuất — Kế toán kho*.
2. Bước 2, *Theo vai trò*: *Giám đốc sản xuất* (vai này phải có thêm quyền đọc, in phiếu kho phạm vi công ty).

Bật thử ở một nhóm phiếu trước (gợi ý: chuyến giữa hai kho và phiếu hao hụt), chạy ổn mới mở rộng.

## 7. Ghi chú cho người soát bản nháp

- Mục 12.6 của phase-02 còn câu *Bước trưởng bộ phận: trưởng bộ phận của người nộp*; quyết định G18 (mục 18, lượt rà 3) đổi thành *nên
  tránh*. Bài này theo G18; mục 12.6 nên sửa cho khớp.
- Khi seed lên Trung tâm trợ giúp: chụp màn *Chi tiết kho vật lý* ô Thủ kho, hộp *Gán thủ kho*, ô cấu hình luật 21, ô *Cách chọn
  người duyệt*; đối chiếu chữ trên màn dev lúc đó (tên nút, câu báo) vì giao diện phase-02 còn đổi.
