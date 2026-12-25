# 07. Dữ liệu ban đầu và cách đưa phần Kho vào dùng

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.4 | 15/12/2026 | NSU209 (A1 Điều phối) | Nháp. Bản 0.4 thêm loại `CHUYEN_HUY` (phase-02 bước 0) | bao-CR-810 |

Tệp này trả lời: hệ thống **nạp sẵn** dữ liệu gì; phòng phải **đưa** dữ liệu gì, theo mẫu nào; đưa lên dev rồi prod theo **thứ tự**
nào; hỏng thì **quay lui** ra sao. Đi cùng [01](01-co-so-du-lieu-so-kho.md), [06](06-thiet-ke-phan-mem.md) và
[kế hoạch đợt 1](../plans/261210-kho-san-xuat-dot-1-vat-tu-bao-bi/plan.md).

## Mục lục

1. [Dữ liệu hệ thống nạp sẵn: 38 loại nhập xuất](#1-dữ-liệu-hệ-thống-nạp-sẵn-38-loại-nhập-xuất)
2. [Dữ liệu phòng phải đưa và mẫu tệp](#2-dữ-liệu-phòng-phải-đưa-và-mẫu-tệp)
3. [Thứ tự đưa vào dùng](#3-thứ-tự-đưa-vào-dùng)
4. [Quay lui](#4-quay-lui)
5. [Việc vận hành định kỳ](#5-việc-vận-hành-định-kỳ)
6. [Hướng dẫn sử dụng](#6-hướng-dẫn-sử-dụng)
7. [Kết quả đối chiếu với dữ liệu thật ngày 11/12/2026](#7-kết-quả-đối-chiếu-với-dữ-liệu-thật-ngày-11122026)

## 1. Dữ liệu hệ thống nạp sẵn: 38 loại nhập xuất

Nạp bằng hàm `ensure_stock_reasons` mà hai bản seed gọi mỗi lần khởi động: **chỉ chèn loại chưa có**, loại phòng đã đổi tên hay
ngưng dùng trên màn không bị ghi đè. Đều là loại của hệ thống (không cho ngưng, không cho đổi loại phiếu); phòng thêm loại riêng
được. Cột *Cần chứng từ gốc*: thiếu thì không xác nhận được phiếu.

| Mã | Tên | Loại phiếu | Nhóm báo cáo | Hao hụt | Giá 0 | Cần chứng từ gốc | Mẫu in mặc định | Dùng từ |
|---|---|---|---|---|---|---|---|---|
| `NHAP_DAU` | Nhập tồn ban đầu | Nhập | Đầu kỳ | | | | Nhập kho | Đợt 1 |
| `NHAP_MUA` | Nhập mua | Nhập | Nhập | | | Có (đơn mua hàng) | Nhập kho | Đợt 1 |
| `NHAP_MUA_NB` | Nhập mua nội bộ | Nhập | Nhập | | | Có (phiếu xuất bán nội bộ) | Nhập kho | Đợt 1 |
| `NHAP_TANG` | Nhập cho tặng | Nhập | Nhập | | Có | | Nhập kho | Đợt 1 |
| `NHAP_DU` | Nhập dư sau sản xuất | Nhập | Nhập | | | | Nhập kho | Đợt 1 |
| `NHAP_DOI` | Nhập hàng đổi | Nhập | Nhập | | | Có (phiếu trả nhà cung cấp) | Nhập kho | Đợt 1 |
| `NHAP_KHAC` | Nhập khác | Nhập | Nhập | | | | Nhập kho | Đợt 1 |
| `NHAP_TP` | Nhập thành phẩm | Nhập | Nhập | | | Có (đơn) | Phiếu chung | Đợt 1 (lập tay) |
| `NHAP_TP_CT` | Nhập thành phẩm cấn trừ | Nhập | Nhập | | | Có (đơn) | Phiếu chung | Đợt 2 |
| `NHAP_TP_CK` | Nhập thành phẩm chiết khấu bằng hàng | Nhập | Nhập | | Có | Có (đơn) | Phiếu chung | Đợt 2 |
| `NHAP_MAU` | Nhập mẫu | Nhập | Nhập | | Có | | Phiếu chung | Đợt 2 |
| `NHAP_THU_HOI` | Nhập ruột thu hồi từ hàng lỗi | Nhập | Nhập | | | | Phiếu chung | Đợt 4 |
| `NHAP_PHOI` | Nhập sau phối | Nhập | Nhập | | | Có (lệnh phối) | Phiếu chung | Đợt 4 |
| `XUAT_SX` | Xuất sản xuất theo đơn | Xuất | Xuất | | | Có (số đơn) | Phiếu chung | Đợt 1 (lập tay) |
| `XUAT_TANG` | Xuất cho tặng | Xuất | Xuất | | | | Xuất kho | Đợt 1 |
| `XUAT_MAU` | Xuất mẫu thử | Xuất | Xuất | | | | Xuất kho | Đợt 1 |
| `XUAT_CP` | Xuất đưa vào chi phí | Xuất | Xuất | | | | Đưa vào chi phí | Đợt 1 |
| `XUAT_HAO` | Xuất hao hụt, đổ bỏ | Xuất | Xuất | Có | | | Đưa vào chi phí | Đợt 1 |
| `XUAT_HUY` | Xuất hủy | Xuất | Xuất | Có | | | Xuất kho | Đợt 1 |
| `XUAT_BAN_NB` | Xuất bán nội bộ | Xuất | Xuất | | | | Bán nội bộ | Đợt 1 |
| `XUAT_BAN_GC` | Xuất bán cho nơi gia công | Xuất | Xuất | | | | Bán nội bộ | Đợt 1 |
| `XUAT_TRA` | Xuất trả nhà cung cấp | Xuất | Xuất | | | Có (đơn mua hàng) | Xuất kho | Đợt 1 |
| `XUAT_XL_LOI` | Xuất xử lý hàng lỗi | Xuất | Xuất | | | | Xuất kho | Đợt 1 |
| `XUAT_KHAC` | Xuất khác | Xuất | Xuất | | | | Xuất kho | Đợt 1 |
| `XUAT_PHOI` | Xuất nguyên liệu đi phối | Xuất | Xuất | | | Có (lệnh phối) | Phiếu chung | Đợt 4 |
| `CHUYEN_KHO` | Chuyển kho | Chuyển | Chuyển kho | | | | Chuyển kho | Đợt 1 |
| `CHUYEN_TH` | Chuyển thương hiệu | Chuyển | Chuyển kho | | | | Chuyển kho | Đợt 1 |
| `KIEM_DAT` | Kiểm đạt | Chuyển | Chuyển kho | | | | Phiếu chung | Đợt 1 |
| `PHAT_HIEN_LOI` | Phát hiện lỗi | Chuyển | Chuyển kho | | | | Phiếu chung | Đợt 1 |
| `XU_LY_XONG` | Xử lý xong | Chuyển | Chuyển kho | | | | Phiếu chung | Đợt 1 |
| `DOI_LO` | Đổi lô, gộp lô | Chuyển | Chuyển kho | | | | Phiếu chung | Đợt 1 |
| `CHUYEN_THU_HOI` | Chuyển sang thu hồi | Chuyển | Chuyển kho | | | | Phiếu chung | Đợt 4 |
| `CHUYEN_HUY` | Chuyển chờ hủy (chọn nhiều dòng ở bảng tồn kho con, vào kho con Hủy; [phase-02](../plans/261212-mo-hinh-kho-va-man-chi-tiet/phase-02-chuyen-hai-buoc-va-mau-in.md) mục 11) | Chuyển | Chuyển kho | | | | Phiếu chuyển hủy | Đợt 1 (cụm c) |
| `DC_KIEM_KE` | Điều chỉnh theo kiểm kê | Điều chỉnh | Điều chỉnh | | | | Phiếu chung | Đợt 1 |
| `DC_GIA_TRI` | Điều chỉnh giá trị | Điều chỉnh | Điều chỉnh | | | | Phiếu chung | Đợt 1 |
| `DC_KHAC` | Điều chỉnh khác | Điều chỉnh | Điều chỉnh | | | | Phiếu chung | Đợt 1 |
| `DC_DOI_CHIEU` | Điều chỉnh theo đối chiếu | Điều chỉnh | Điều chỉnh | | | Có (đối chiếu) | Phiếu chung | Đợt 3 |
| `DC_THIEU` | Thiếu hụt khi đối chiếu | Điều chỉnh | Điều chỉnh | Có | | Có (đối chiếu) | Phiếu chung | Đợt 3 |

Loại của đợt sau vẫn nạp ngay nhưng để **ngưng dùng**, tới đợt đó mới bật. Cột *tài khoản gợi ý* để trống, kế toán điền sau.

Dữ liệu nạp sẵn khác: bộ đếm số phiếu bắt đầu từ 0; ô cấu hình *người xác nhận phải khác người lập* (bật), *tỷ lệ chi phí lưu kho
mỗi tháng* (0), *số ngày chờ kiểm tối đa* (14), hai ngưỡng tuổi tồn (90 và 180 ngày).

## 2. Dữ liệu phòng phải đưa và mẫu tệp

| # | Dữ liệu | Ai đưa | Cách đưa vào | Thiếu thì |
|---|---|---|---|---|
| 1 | Danh mục kho thật | Điều phối | Sửa trên màn danh mục kho, hoặc tệp Excel theo mẫu A | Chưa lập được phiếu cho kho đó |
| 2 | Tồn ban đầu của kho thử, rồi từng kho | Điều phối, Kế toán | Tệp Excel theo mẫu B; script tạo phiếu nháp; người phụ trách xem rồi xác nhận | Kho đó chưa chạy |
| 3 | Mức tồn tối thiểu | Điều phối vật tư bao bì | Tệp Excel theo mẫu C, nhập ở màn mức tồn tối thiểu | Không có cảnh báo, đề xuất đặt |
| 4 | Thương hiệu và công ty mặc định của từng thương hiệu | Kinh doanh, Kế toán | Sửa trên màn (bảng nhỏ, dưới 15 dòng) | Phiếu không điền sẵn công ty |
| 5 | Bản mới nhất của tệp sổ vật tư bao bì, lấy đúng ngày chốt | Chủ dự án | Làm tồn ban đầu, soát mẫu in, làm số so khi chạy song song | Không có tồn ban đầu: bản sao 26/11 gần như chưa có số (mục 7.2) |
| 6 | Đơn vị tính của mã (đang trống ở 94% mã) | A1 lấy từ sheet *KHAI BÁO VTBB* | Script điền đơn vị cho mã đang trống, chạy trước khi nạp tồn | Dòng tồn của mã đó bị loại |
| 7 | 22 mã có tồn nhưng chưa có trên ERP | Điều phối | Khai mã ở màn sản phẩm | Dòng tồn của mã đó bị loại |

**Mẫu A, danh mục kho** (một dòng một kho): mã kho · tên · loại kho (công ty, tại nơi gia công, thương mại, trung chuyển) · thuộc
kho tổng (mã) · là kho tổng (có, không) · công ty (mã) · nơi gia công (mã nhà cung cấp) · mã kho bên kế toán · người nhận hàng ·
điện thoại · địa chỉ.

**Mẫu B, tồn ban đầu** (một dòng một dòng tồn): mã kho · mã công ty (trống được) · mã thương hiệu (trống là dùng chung) · mã hàng ·
tình trạng (dùng được, lỗi, chờ kiểm) · số lô · ngày sản xuất · hạn dùng · số seri (nhiều số cách nhau bằng dấu phẩy, hoặc dải `SN-01..SN-20`; trống được) · **số lượng** (theo đơn vị của mã) · đơn giá chưa VAT
(trống được) · ngày hàng về kho (để tính tuổi tồn; trống thì lấy ngày chốt) · ghi chú. Đầu tệp ghi **ngày chốt** và **công ty mặc
định của tệp**.

| Luật của script nạp tồn ban đầu | |
|---|---|
| Chạy thử trước | Có chế độ chỉ in: bao nhiêu dòng hợp lệ, bao nhiêu dòng lỗi, lỗi gì; không ghi |
| Tìm kho | Theo mã kho, tên kho, hoặc mã kho bên kế toán, không phân biệt hoa thường. Dòng ghi kho hàng lỗi của một nơi thì nạp vào kho chính của nơi đó với tình trạng *lỗi* |
| Tìm thương hiệu | Theo mã hoặc tên, không phân biệt hoa thường. Dòng trống thương hiệu gán **DEGO** (tắt được bằng một tham số khi phòng muốn giữ là hàng dùng chung) |
| Công ty của dòng | Cột công ty của dòng; trống thì công ty mặc định của thương hiệu; vẫn trống thì công ty mặc định của tệp |
| Giá của dòng | Cột đơn giá; trống thì gợi ý giá mua gần nhất chưa VAT của mã đó trên đơn mua hàng; không có thì giá 0 kèm cảnh báo, bổ sung sau bằng phiếu *điều chỉnh giá trị*. Tệp kết quả ghi rõ giá mỗi dòng lấy từ đâu |
| Dòng không nạp | Mã không có trên ERP; mã chưa có đơn vị; không tìm ra kho hoặc kho chưa bật sổ mới; số lượng âm hoặc bằng 0; không xác định được công ty. Liệt kê ra tệp để phòng sửa |
| Kết quả | Mỗi kho + công ty một phiếu nháp loại *Nhập tồn ban đầu*; **không tự xác nhận** |
| Chạy lại | Đã có phiếu tồn ban đầu đã xác nhận của kho + công ty đó thì bỏ qua và báo; có phiếu nháp thì thay phiếu nháp |

**Mẫu C, mức tồn tối thiểu**: mã kho · mã hàng · mã thương hiệu (trống là chung) · mức tối thiểu · lượng đặt tối thiểu · mã nhà cung
cấp phụ trách.

## 3. Thứ tự đưa vào dùng

| Bước | Ở đâu | Việc | Ai | Điều kiện đi tiếp |
|---|---|---|---|---|
| 1 | Dev | Gộp mã từng bước L1 đến L11 (tệp 06 mục 6); migration chạy tự động khi dựng lại dev | Người lập trình | Bài kiểm của bước đó xanh |
| 2 | Dev | Khai danh mục kho, bật sổ mới cho **một kho thử**; nạp tồn ban đầu; gán vai trò cho người thử | A1, Điều phối | Tồn trên màn khớp tệp tồn ban đầu |
| 3 | Dev | Agent rà chấm 122 tình huống trên mã thật; Điều phối thử tay các dòng đánh dấu *(tay)* | Agent rà, Điều phối | Mọi tình huống đạt |
| 4 | Prod | Xin chủ dự án duyệt phát hành (một tin: thay đổi gì, có đổi dữ liệu không, cách quay lui). Chụp dữ liệu trước phát hành. Migration chỉ **thêm** bảng và cột, không sửa dữ liệu đang có | A1 | Chủ dự án gật |
| 5 | Prod | Tick quyền cho các vai trò (prod không tự nạp vai trò mẫu); khai kho thử; nạp tồn ban đầu | A1, Quản trị | |
| 6 | Prod | **Hai tuần chạy song song** ở kho thử: Điều phối nhập cả trên ERP và trên sheet; mỗi tuần so tồn một lần | Điều phối, A1 | Tồn khớp; chỗ lệch giải thích được |
| 7 | Prod | Mở lần lượt các kho còn lại, mỗi kho: chọn ngày chốt, nạp tồn ban đầu, xác nhận. Kho mở xong thì phòng thôi gõ sheet cho kho đó | Điều phối | |
| 8 | | Viết hướng dẫn sử dụng; chốt sổ tháng đầu tiên | A1, Quản lý sản xuất | |

Kho nào chưa bật sổ mới thì vẫn chạy như cũ; không có ngày *chuyển đổi một lần cho tất cả*.

## 4. Quay lui

| Tình huống | Cách quay lui | Mất gì |
|---|---|---|
| Lỗi phần mềm sau phát hành | Thu quyền `stock_doc`, `stock` của các vai trò: menu Kho sản xuất biến mất, phòng quay lại sheet. Sổ kho cũ của Thu mua không bị đụng nên không phải làm gì | Không mất dữ liệu |
| Tồn ban đầu của một kho nạp sai | Hủy phiếu tồn ban đầu (phiếu hủy), nạp lại | Không |
| Phiếu xác nhận nhầm | Hủy phiếu, lập lại | Không |
| Bảng tồn lệch với sổ kho (lỗi phần mềm) | Chạy script dựng lại bảng tồn từ sổ kho | Không |
| Phải gỡ hẳn | Migration lùi xóa các bảng mới và các cột mới của danh mục kho | Mất dữ liệu sổ kho mới; chỉ làm khi chủ dự án duyệt |

## 5. Việc vận hành định kỳ

| Việc | Khi nào | Ai |
|---|---|---|
| Xem báo cáo *So phiếu nhập kho với đơn mua hàng* | Hằng ngày trong hai tuần đầu, rồi hằng tuần | Điều phối |
| Xem hàng chờ kiểm quá hạn, hàng dưới mức tối thiểu | Hằng tuần | Điều phối |
| Chạy script so bảng tồn với sổ kho | Hằng đêm, tự động; lệch thì báo quản trị | Hệ thống |
| Chốt sổ tháng | Sau ngày 05 tháng sau | Quản lý sản xuất |
| Xuất bảng kê gửi kế toán | Cuối tháng | Kế toán |

## 6. Hướng dẫn sử dụng

Viết **sau khi màn chạy trên dev**, theo quy trình viết bài trợ giúp của repo. Dự kiến năm bài: lập phiếu nhập từ đơn mua hàng ·
lập phiếu xuất, phiếu chuyển · hủy phiếu và sửa sai · xem tồn và sổ giao dịch · chốt sổ tháng. Kèm cẩm nang cho trợ lý AI khi có
công cụ đọc sổ kho mới.

## 7. Kết quả đối chiếu với dữ liệu thật ngày 11/12/2026

Lần này không rà lại tài liệu mà **đem thiết kế ướm vào dữ liệu đang có**: danh mục trên cơ sở dữ liệu ERP (bản ở máy lập trình,
kiểm thêm hai mã trên bản đang chạy thật) và tệp sổ vật tư bao bì của phòng (bản sao ngày 26/11/2026; sheet *DATA MỚI*, *KHAI BÁO
VTBB*, *NHẬP KHO VTBB*, *TỒN KHO*). Chỉ đếm, không chép giá trị riêng tư.

### 7.1 Danh mục kho

| Nguồn | Có gì |
|---|---|
| ERP, bảng danh mục kho | 20 kho: 14 kho mang tên nơi gia công, 1 kho *Dego Cần Thơ*, 5 kho khác của công ty (Dr. Xanh, B18, C1-2, F49 Icare, Lab Dego) |
| Danh mục của phòng (sheet *DATA MỚI*) | 34 dòng: 5 kho nhà máy DEGO Cần Thơ chia theo loại hàng (vật tư bao bì, nguyên liệu, bán thành phẩm, thành phẩm, hàng lỗi) · 2 kho Dr. Xanh (chính, hàng lỗi) · 13 kho nơi gia công (một nơi khai hai dòng) · 13 kho hàng lỗi của nơi gia công, trong đó 9 dòng ghi *bổ sung kho sau* |
| Kho đang có dòng tồn (sheet *TỒN KHO*) | 13 kho thật, viết thành 19 tên vì bốn kho bị viết hai kiểu (tên viết tắt và mã kho bên kế toán) |

| Điểm lệch | Cách xử lý (tự quyết, không phải hỏi) |
|---|---|
| Phòng tách **kho hàng lỗi** riêng cho từng nơi; thiết kế dùng *tình trạng lỗi* trong cùng kho | Không tạo 15 kho hàng lỗi. Tệp tồn ban đầu ghi kho hàng lỗi thì script nạp vào **kho chính tương ứng, tình trạng lỗi**. Hiện không dòng tồn nào nằm ở kho hàng lỗi |
| ERP có một kho *Dego Cần Thơ* (Thu mua đang dùng); phòng chia bốn kho theo loại hàng | Kho *Dego Cần Thơ* thành **kho tổng**; thêm bốn kho con (vật tư bao bì, nguyên liệu, bán thành phẩm, thành phẩm), chỉ kho con bật sổ mới. Đơn mua hàng vẫn ghi *Dego Cần Thơ* như cũ; phiếu nhập chọn kho con. Luật 26 không cảnh báo khi kho của phiếu là kho con của kho ghi trên lần giao **Từ 25/12/2026 (đối chiếu vòng 2 mục C1, theo plan 261216 rút gọn kho con):** script KHÔNG tạo kho con theo loại hàng nữa; tên kho nhà máy chia theo loại hàng trên tệp (`VTBB_DEGO`, `NL_DEGO`, `XL_VTBB_DEGO`...) chưa có trên ERP thì trỏ về kho vật lý *Dego Cần Thơ* (`factory_aliases`): tồn dùng được vào ngăn Dùng được, `XL_...` vào ngăn Lỗi; tên cũ của ngăn đã gộp vẫn ra đúng kho vật lý. Chạy thử in mục *về kho nhà máy*. Mã kế toán của các tên này chỉ điền mã đầu tiên vào kho vật lý; mã khác báo ở mục *mã kế toán không điền* để phòng chọn |
| Một kho viết hai kiểu tên | Script nạp tìm kho theo **mã, tên, hoặc mã kho bên kế toán** (không phân biệt hoa thường). Danh mục kho điền sẵn mã kho bên kế toán từ sheet |
| Kho *C1-2 Long Thịnh*: 300 dòng tồn, có trên ERP, **không có trong danh mục của phòng** | Khai là kho công ty. Phòng xác nhận lại loại kho khi nhận mẫu A |
| ERP có 2 kho nơi gia công mà phòng không khai; phòng có 1 nơi gia công chưa có trên ERP | Để nguyên 2 kho cũ, không bật sổ mới; thêm kho còn thiếu khi nơi đó có hàng |
| 4 kho của công ty không thuộc Sản xuất (B18, F49 Icare, Lab Dego, Dr. Xanh) | Để nguyên, không bật sổ mới. Kho Dr. Xanh là *kho thương mại*, bật khi làm tới thành phẩm |

Mẫu A do A1 **điền sẵn** từ hai nguồn trên rồi gửi phòng soát, phòng không phải gõ từ đầu.

### 7.2 Các loại dữ liệu

| Dữ liệu | Thực tế | Kết luận |
|---|---|---|
| **Đơn vị tính của mã** | ERP: 6.424 trên 6.803 mã **để trống đơn vị** (bản đang chạy thật cũng trống ở hai mã kiểm thử). Trong 2.123 mã đang có dòng tồn, 2.082 mã có trên ERP nhưng trống đơn vị. Sheet *KHAI BÁO VTBB* có đơn vị cho đủ 6.061 mã, tất cả là *Cái* | **Chặn nạp tồn**, không chặn lập trình. Thêm bước *điền đơn vị cho mã* trước khi nạp tồn (mục 2 dòng 6): script đọc sheet, chỉ điền mã đang trống, có chế độ chỉ in. Còn 392 mã trống ở cả hai nơi (không phải vật tư bao bì), để lại |
| Danh mục đơn vị | Phòng dùng 18 đơn vị, ERP có 11; thiếu 9 (Can, Lon, Bao, Xô, Chai, Gói, Pallet, Lô, M2). Vật tư bao bì chỉ dùng *Cái* | Đợt 1 không vướng. Đơn vị còn thiếu do phần Sản phẩm nạp (bảng đơn vị chuẩn của duoc-CR-809); Kho không thêm |
| **Mã hàng** | 6.039 trên 6.061 mã vật tư đã có trên ERP. 22 mã đang có dòng tồn mà **chưa có trên ERP** | **Chủ dự án chốt 11/12: thiếu thì bù.** Script khai luôn mã còn thiếu (tên và đơn vị lấy từ sheet, nhóm hàng theo nhóm của các mã cùng đầu mã), in danh sách đã khai để phòng soát. Mã thành phẩm chưa nạp lên ERP: kho thành phẩm chờ phần Sản phẩm |
| **Thương hiệu** | Năm thương hiệu, viết hoa thường lẫn lộn. **36% dòng tồn để trống thương hiệu**, trống cả kho ở bảy kho | **Chủ dự án chốt 11/12: dòng trống thương hiệu đưa về DEGO.** Script nạp gán thương hiệu DEGO cho dòng trống; so tên thương hiệu không phân biệt hoa thường |
| **Công ty của hàng tồn** | Sheet tồn **không có cột công ty**. Cột đơn vị nhận hóa đơn chỉ có ở 51 dòng nhập mua | Dòng trống thương hiệu đã về DEGO nên dòng nào cũng có thương hiệu. Thứ tự lấy công ty của một dòng: cột công ty của dòng, rồi công ty mặc định của thương hiệu, rồi ô **công ty mặc định của tệp** ở đầu mẫu B. Phiếu sinh ra là nháp nên kế toán sửa được trước khi xác nhận |
| **Giá của tồn ban đầu** | Bản sao đang có: không dòng nhập nào có giá, cột giá trị tồn bằng 0 ở mọi dòng | Script **gợi ý giá** bằng giá mua gần nhất chưa VAT của mã đó trên đơn mua hàng của ERP; không có thì để giá 0 kèm cảnh báo, bổ sung sau bằng phiếu *điều chỉnh giá trị* (đúng luật 13). Cột *đơn giá chưa VAT* của mẫu B để trống được. **Từ 25/12/2026 (Việc C):** giá gợi ý chỉ lấy dòng đơn ghi đúng đơn vị tồn, không thì dòng đổi được theo hệ số chung (Kg ra Gram, chia hệ số); dòng ghi Thùng không dùng; còn lại *chưa có giá* |
| **Số lượng tồn** | Bản sao 26/11 mới dựng lại: 2.316 dòng tồn nhưng chỉ 71 dòng khác 0; 4 dòng âm; 1 dòng lỗi | **Chủ dự án chốt 11/12: dùng bản sao này chạy trước.** Trên dev nạp 71 dòng đang có số để thử đủ luồng; mở kho thật thì nạp lại theo số của ngày chốt. Dòng âm script không nạp, liệt kê để phòng sửa. **Từ 25/12/2026 (Việc C):** dòng âm ra danh sách riêng *số âm cần kiểm kê lại* kèm số trên tệp (`--recount`); dòng số 0 (cả tồn dùng được và tồn lỗi đều 0) bỏ qua, chỉ đếm *bỏ qua vì số 0*; cột *Đơn vị* tùy chọn, khác đơn vị tồn thì đổi theo hệ số chung hoặc quy cách đã có, không đổi được thì vào danh sách không nạp; chạy thử in bốn số cộng đúng tổng dòng tồn của tệp: nạp được, không nạp vì đơn vị, số âm cần kiểm kê lại, bỏ qua vì số 0 (thêm dòng không nạp vì lý do khác nếu có), kèm tổng. **Trước khi nạp thật phải chạy thử trên bản chép dữ liệu và đọc bốn con số** (A1 chốt 25/12) |
| Phân loại nhập xuất | Phòng có 10 loại nhập, 9 loại xuất ngoài sản xuất, 4 trạng thái xuất theo đơn, 3 loại tồn | **Đủ.** Cả 26 giá trị đều có chỗ: 38 loại nhập xuất nạp sẵn, tình trạng hàng (chờ kiểm, lỗi), giữ hàng cho đơn |
| Mức tồn tối thiểu | 278 dòng đã có mức tối thiểu ngay trên sheet *TỒN KHO* | Nạp thẳng từ sheet theo mẫu C, phòng không phải gõ lại |
| Khoản mục chi phí | Phòng có danh sách chọn 15 khoản mục; phiếu *đưa vào chi phí* của thiết kế là ô gõ chữ | Đợt 1 giữ ô gõ chữ, kèm gợi ý 15 khoản mục. Thành danh mục riêng khi kế toán cần lọc theo khoản mục |

### 7.3 Việc phải xong trước khi nạp tồn một kho

| # | Việc | Ai | Chặn gì |
|---|---|---|---|
| 1 | Điền đơn vị cho mã từ sheet *KHAI BÁO VTBB* bằng `scripts/fill_stock_item_master.py` (dev trước; bản đang chạy thật cần chủ dự án duyệt vì ghi vào bảng sản phẩm đang dùng chung với Thu mua). **Đã chạy ở máy lập trình 11/12/2026: điền 6.033 mã, khai 20 mã thiếu; còn 411 mã trống đơn vị, đều không phải vật tư bao bì** | A1 | Không có thì 98% dòng tồn bị loại |
| 2 | Khai mã còn thiếu bằng script, in danh sách để phòng soát | A1 | Chỉ các dòng của mã đó |
| 3 | Trên dev: nạp bằng bản sao đang có. Mở kho thật: bản của đúng ngày chốt. **Đã chạy ở máy lập trình 11/12/2026** bằng `scripts/import_stock_opening.py`: 71 dòng tồn có số, nạp 67 (4 dòng âm loại ra), 18 phiếu nháp kho × công ty, 7 dòng có giá mua gần nhất, 60 dòng giá 0; tạo 4 kho con của nhà máy DEGO, bật sổ kho sản xuất cho 10 kho, khai 5 thương hiệu | A1; Điều phối | Chỉ chặn việc mở kho thật |
| 4 | Công ty mặc định của từng thương hiệu (trước mắt DEGO về DEGO Holding) | Kế toán | Không chặn: để nháp, kế toán sửa trước khi xác nhận |
| 5 | Soát mẫu A đã điền sẵn (loại kho, kho C1-2) | Điều phối | Không chặn |
| 6 | **ĐMH đặt khác đơn vị tồn** (điều phối chốt 22/12/2026, chưa làm). Ví dụ: mã tính tồn bằng Cái, đơn đặt 10 Thùng thì *ĐMH đang về* đang ghi 10 như 10 cái, *Cần đặt thêm* đề xuất dư. Cách làm: có hệ số của lần nhận trước thì đổi ra đơn vị tồn; chưa có thì ghi số kèm đơn vị của ĐMH và không trừ vào *Cần đặt thêm*. Chỗ sửa: `_incoming` ở `stock/stock_matrix.py` và `_purchase_orders` ở `stock/item_detail.py` | Lập trình | Phải xong trước khi nạp dữ liệu thật; không chặn demo |
| 7 | **Dò mã lạ** (điều phối chốt 22/12/2026): mã hàng, mã kho trên ĐMH có tab, ký tự ẩn (như U+200B) hoặc khác dấu với danh mục. Gặp mã đó thì ô *ĐMH đang về* và cột *Còn về* ra hai số khác nhau, vì cơ sở dữ liệu và mã Python so chữ khác nhau. Trên dev 235 dòng ĐMH không dòng nào dính | Lập trình | Phải dò và sửa mã trước khi nạp dữ liệu thật; không chặn demo |

Không điểm nào chặn việc lập trình.
