# 07. Dữ liệu ban đầu và cách đưa phần Kho vào dùng

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.1 | 11/12/2026 | NSU209 (A1 Điều phối) | Nháp | Cấp số CR khi bắt đầu làm |

Tệp này trả lời: hệ thống **nạp sẵn** dữ liệu gì; phòng phải **đưa** dữ liệu gì, theo mẫu nào; đưa lên dev rồi prod theo **thứ tự**
nào; hỏng thì **quay lui** ra sao. Đi cùng [01](01-co-so-du-lieu-so-kho.md), [06](06-thiet-ke-phan-mem.md) và
[kế hoạch đợt 1](../plans/261210-kho-san-xuat-dot-1-vat-tu-bao-bi/plan.md).

## Mục lục

1. [Dữ liệu hệ thống nạp sẵn: 37 loại nhập xuất](#1-dữ-liệu-hệ-thống-nạp-sẵn-37-loại-nhập-xuất)
2. [Dữ liệu phòng phải đưa và mẫu tệp](#2-dữ-liệu-phòng-phải-đưa-và-mẫu-tệp)
3. [Thứ tự đưa vào dùng](#3-thứ-tự-đưa-vào-dùng)
4. [Quay lui](#4-quay-lui)
5. [Việc vận hành định kỳ](#5-việc-vận-hành-định-kỳ)
6. [Hướng dẫn sử dụng](#6-hướng-dẫn-sử-dụng)

## 1. Dữ liệu hệ thống nạp sẵn: 37 loại nhập xuất

Nạp trong migration bằng mã Python. Đều là loại của hệ thống (không cho ngưng, không cho đổi loại phiếu); phòng thêm loại riêng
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
| 5 | Bản mới nhất của tệp sổ vật tư bao bì | Chủ dự án | Để soát mẫu in và làm số so khi chạy song song | Dùng bản sao cũ |

**Mẫu A, danh mục kho** (một dòng một kho): mã kho · tên · loại kho (công ty, tại nơi gia công, thương mại, trung chuyển) · thuộc
kho tổng (mã) · là kho tổng (có, không) · công ty (mã) · nơi gia công (mã nhà cung cấp) · mã kho bên kế toán · người nhận hàng ·
điện thoại · địa chỉ.

**Mẫu B, tồn ban đầu** (một dòng một dòng tồn): mã kho · mã công ty · mã thương hiệu (trống là dùng chung) · mã hàng · tình trạng
(dùng được, lỗi, chờ kiểm) · số lô · ngày sản xuất · hạn dùng · **số lượng** (theo đơn vị của mã) · **đơn giá chưa VAT** · ngày
hàng về kho (để tính tuổi tồn; trống thì lấy ngày chốt) · ghi chú. Đầu tệp ghi **ngày chốt**.

| Luật của script nạp tồn ban đầu | |
|---|---|
| Chạy thử trước | Có chế độ chỉ in: bao nhiêu dòng hợp lệ, bao nhiêu dòng lỗi, lỗi gì; không ghi |
| Dòng không nạp | Mã không có trên ERP; mã chưa có đơn vị; kho chưa bật sổ mới; số lượng âm hoặc bằng 0; thiếu công ty. Liệt kê ra tệp để phòng sửa |
| Kết quả | Mỗi kho + công ty một phiếu nháp loại *Nhập tồn ban đầu*; **không tự xác nhận** |
| Chạy lại | Đã có phiếu tồn ban đầu đã xác nhận của kho + công ty đó thì bỏ qua và báo; có phiếu nháp thì thay phiếu nháp |

**Mẫu C, mức tồn tối thiểu**: mã kho · mã hàng · mã thương hiệu (trống là chung) · mức tối thiểu · lượng đặt tối thiểu · mã nhà cung
cấp phụ trách.

## 3. Thứ tự đưa vào dùng

| Bước | Ở đâu | Việc | Ai | Điều kiện đi tiếp |
|---|---|---|---|---|
| 1 | Dev | Gộp mã từng bước L1 đến L11 (tệp 06 mục 6); migration chạy tự động khi dựng lại dev | Người lập trình | Bài kiểm của bước đó xanh |
| 2 | Dev | Khai danh mục kho, bật sổ mới cho **một kho thử**; nạp tồn ban đầu; gán vai trò cho người thử | A1, Điều phối | Tồn trên màn khớp tệp tồn ban đầu |
| 3 | Dev | Agent rà chấm 112 tình huống trên mã thật; Điều phối thử tay các dòng đánh dấu *(tay)* | Agent rà, Điều phối | Mọi tình huống đạt |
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
