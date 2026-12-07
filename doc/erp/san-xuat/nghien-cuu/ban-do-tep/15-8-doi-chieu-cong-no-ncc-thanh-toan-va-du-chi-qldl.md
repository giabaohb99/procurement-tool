# 8. Đối chiếu công nợ NCC, thanh toán và dự chi (QLDL)

Nhóm: Drive QLDL (mới). Nguồn: `moi2/Drive QLDL (mới)/8. Đối chiếu công nợ NCC, thanh toán và dự chi (QLDL).xlsx`. [Về cây danh mục](README.md)

Cả tệp: nhận từ [1. ĐẦU VÀO NCC GC](08-1-dau-vao-ncc-gc.md) *(theo tệp hướng dẫn)*; nhận từ [6. Ghi nhận Công Nợ, Chi Phí và Hoá Đơn](13-6-ghi-nhan-cong-no-chi-phi-va-hoa-don.md) *(theo tệp hướng dẫn)*; nhận từ [1. ĐẦU VÀO NCC GC › CÔNG NỢ NCC GC GỬI](08-1-dau-vao-ncc-gc.md#f08-s1) *(theo chữ chú trong sheet)*

## Mục lục

- [Mục Lục](#f15-s0)
- [Phí lưu kho và hao hụt nội bộ](#f15-s1)
- [Phí lưu kho và hao hụt NCC GC](#f15-s2)
- [Đối chiếu phí lưu kho và hao hụ](#f15-s3)
- [TỔNG HỢP CÔNG NỢ NCC (NỘI BỘ)](#f15-s4)
- [CÔNG NỢ MISA](#f15-s5)
- [ĐỐI CHIẾU CÔNG NỢ DRIVEAPP VÀ M](#f15-s6)
- [CÔNG NỢ NCC GC GỬI](#f15-s7)
- [ĐỐI CHIẾU CÔNG NỢ NCC GC VÀ MIS](#f15-s8)
- [So sánh các lần đồi chiếu](#f15-s9)
- [Lịch sử đối chiếu](#f15-s10)
- [Dự chi NCC](#f15-s11)
- [Chi tiết thanh toán](#f15-s12)
- [Tổng hợp thanh toán](#f15-s13)
- [BC DỰ CHI THEO THÁNG](#f15-s14)
- [Lịch kỳ đối chiếu & nhắc việc](#f15-s15)

<a id="f15-s0"></a>

## Mục Lục

- **Mục đích (theo hướng dẫn):** Danh sách sheet, bấm để mở
- **Bước · loại nghiệp vụ:** Tra cứu
- **Dòng đầu sheet:** *STT · TÊN QUY TRÌNH · GẮN LINK · Loại Nghiệp vụ · NỘI DUNG THỰC HIỆN · Ghi chú · Nguồn lấy thông tin*
- **Quy mô:** 16 dòng có chữ; dòng tiêu đề cột: 2.
- **Tài liệu chức năng có nhắc:** [11-san-pham.md](../../chuc-nang/11-san-pham.md), [12-kho.md](../../chuc-nang/12-kho.md), [13-gia-von.md](../../chuc-nang/13-gia-von.md)

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | STT | nhập |  |  |
| B | TÊN QUY TRÌNH | nhập |  |  |
| C | GẮN LINK | nhập |  |  |
| D | Loại Nghiệp vụ | nhập |  |  |
| E | NỘI DUNG THỰC HIỆN | nhập |  |  |
| F | Ghi chú | nhập |  |  |
| G | Nguồn lấy thông tin | nhập |  |  |

<a id="f15-s1"></a>

## Phí lưu kho và hao hụt nội bộ

- **Mục đích (theo hướng dẫn):** Nhận thông tin và lưu trữ (theo Mục lục)
- **Dòng đầu sheet:** *STT · LOẠI CÔNG NỢ · SỐ CHỨNG TỪ MISA · MÃ NCC · TÊN NCC · NGÀY GHI NHẬN · Diễn giải chi phí · SỐ TIỀN · SỐ NGÀY CÔNG NỢ (tính từ ngày ghi nhận) · HÌNH THỨC TT · SỐ HOÁ ĐƠN · CHÍNH SÁCH THANH TOÁN*
- **Quy mô:** 27 dòng có chữ; dòng tiêu đề cột: 2.

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | STT | nhập |  |  |
| B | LOẠI CÔNG NỢ | nhập |  |  |
| C | SỐ CHỨNG TỪ MISA | nhập |  |  |
| D | MÃ NCC | nhập |  |  |
| E | TÊN NCC | nhập |  |  |
| F | NGÀY GHI NHẬN | nhập |  |  |
| G | Diễn giải chi phí | nhập |  |  |
| H | SỐ TIỀN | nhập |  |  |
| I | SỐ NGÀY CÔNG NỢ (tính từ ngày ghi nhận) | nhập |  |  |
| J | HÌNH THỨC TT | nhập |  |  |
| K | SỐ HOÁ ĐƠN | nhập |  |  |
| L | CHÍNH SÁCH THANH TOÁN | nhập |  |  |

<a id="f15-s2"></a>

## Phí lưu kho và hao hụt NCC GC

- **Mục đích (theo hướng dẫn):** Nhận thông tin và lưu trữ (theo Mục lục)
- **Dòng đầu sheet:** *STT · LOẠI CÔNG NỢ · SỐ CHỨNG TỪ MISA · MÃ NCC · TÊN NCC · NGÀY GHI NHẬN · Diễn giải chi phí · SỐ TIỀN · SỐ NGÀY CÔNG NỢ (tính từ ngày ghi nhận) · HÌNH THỨC TT · SỐ HOÁ ĐƠN · CHÍNH SÁCH THANH TOÁN*
- **Quy mô:** 27 dòng có chữ; dòng tiêu đề cột: 2.
- **Cấp dữ liệu cho:**
  - [ĐÁNH GIÁ NGƯNG HỢP TÁC NCC › 1.5 QLDL](29-danh-gia-ngung-hop-tac-ncc.md#f29-s6) *(theo chữ chú trong sheet)* — Nguồn: 1. ĐẦU VÀO NCC GC › Chi phí hao hụt – lưu kho – CP khác NCC; 4. BDM thành phẩm › CP khác từ NCC GC; 7. Đối chiếu tồn kho › Phí lưu kh

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | STT | nhập |  |  |
| B | LOẠI CÔNG NỢ | nhập |  |  |
| C | SỐ CHỨNG TỪ MISA | nhập |  |  |
| D | MÃ NCC | nhập |  |  |
| E | TÊN NCC | nhập |  |  |
| F | NGÀY GHI NHẬN | nhập |  |  |
| G | Diễn giải chi phí | nhập |  |  |
| H | SỐ TIỀN | nhập |  |  |
| I | SỐ NGÀY CÔNG NỢ (tính từ ngày ghi nhận) | nhập |  |  |
| J | HÌNH THỨC TT | nhập |  |  |
| K | SỐ HOÁ ĐƠN | nhập |  |  |
| L | CHÍNH SÁCH THANH TOÁN | nhập |  |  |

<a id="f15-s3"></a>

## Đối chiếu phí lưu kho và hao hụ

- **Dòng đầu sheet:** *1. DỮ LIỆU GHI NHẬN NỘI BỘ · 2. DỮ LIỆU ĐỐI CHIẾU TỪ NHÀ CUNG CẤP · 3. KẾT QUẢ ĐỐI CHIẾU & THEO DÕI THANH TOÁN*
- **Quy mô:** 5 dòng có chữ; dòng tiêu đề cột: 4.

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | 1. DỮ LIỆU GHI NHẬN NỘI BỘ > STT | nhập |  |  |
| B | 1. DỮ LIỆU GHI NHẬN NỘI BỘ > LOẠI CÔNG NỢ | nhập |  |  |
| C | 1. DỮ LIỆU GHI NHẬN NỘI BỘ > SỐ CHỨNG TỪ MISA | nhập |  |  |
| D | 1. DỮ LIỆU GHI NHẬN NỘI BỘ > MÃ NCC | nhập |  |  |
| E | 1. DỮ LIỆU GHI NHẬN NỘI BỘ > TÊN NCC | nhập |  |  |
| F | 1. DỮ LIỆU GHI NHẬN NỘI BỘ > NGÀY GHI NHẬN (NỘI BỘ) | nhập |  |  |
| G | 1. DỮ LIỆU GHI NHẬN NỘI BỘ > DIỄN GIẢI CHI PHÍ (NỘI BỘ) | nhập |  |  |
| H | 1. DỮ LIỆU GHI NHẬN NỘI BỘ > SỐ TIỀN NỘI BỘ (VNĐ) | nhập |  |  |
| I | 1. DỮ LIỆU GHI NHẬN NỘI BỘ > SỐ NGÀY CÔNG NỢ (Tính từ ngày GN) | nhập |  |  |
| J | 1. DỮ LIỆU GHI NHẬN NỘI BỘ > NGÀY ĐẾN HẠN TT (Tự động) | nhập |  |  |
| K | 1. DỮ LIỆU GHI NHẬN NỘI BỘ > HÌNH THỨC TT | nhập |  |  |
| L | 1. DỮ LIỆU GHI NHẬN NỘI BỘ > SỐ HÓA ĐƠN (NỘI BỘ) | nhập |  |  |
| M | 1. DỮ LIỆU GHI NHẬN NỘI BỘ > CHÍNH SÁCH THANH TOÁN | nhập |  |  |
| N | 2. DỮ LIỆU ĐỐI CHIẾU TỪ NHÀ CUNG CẤP > NGÀY CHỨNG TỪ (NCC) | nhập |  |  |
| O | 2. DỮ LIỆU ĐỐI CHIẾU TỪ NHÀ CUNG CẤP > SỐ HÓA ĐƠN (NCC) | nhập |  |  |
| P | 2. DỮ LIỆU ĐỐI CHIẾU TỪ NHÀ CUNG CẤP > SỐ TIỀN NCC BÁO (VNĐ) | nhập |  |  |
| Q | 2. DỮ LIỆU ĐỐI CHIẾU TỪ NHÀ CUNG CẤP > DIỄN GIẢI / GHI CHÚ CỦA NCC | nhập |  |  |
| R | 3. KẾT QUẢ ĐỐI CHIẾU & THEO DÕI THANH TOÁN > CHÊNH LỆCH TIỀN (NB - NCC) | nhập |  |  |
| S | 3. KẾT QUẢ ĐỐI CHIẾU & THEO DÕI THANH TOÁN > ĐỐI CHIẾU SỐ HÓA ĐƠN | nhập |  |  |
| T | 3. KẾT QUẢ ĐỐI CHIẾU & THEO DÕI THANH TOÁN > TÌNH TRẠNG HẠN THANH TOÁN | nhập |  |  |
| U | 3. KẾT QUẢ ĐỐI CHIẾU & THEO DÕI THANH TOÁN > TRẠNG THÁI ĐỐI CHIẾU | nhập |  |  |
| V | 3. KẾT QUẢ ĐỐI CHIẾU & THEO DÕI THANH TOÁN > NGUYÊN NHÂN LỆCH / HƯỚNG XỬ LÝ | nhập |  |  |

<a id="f15-s4"></a>

## TỔNG HỢP CÔNG NỢ NCC (NỘI BỘ)

- **Mục đích (theo hướng dẫn):** Tổng hợp toàn bộ khoản công nợ phát sinh từ NCCbao gồm: - Đơn hàng, - Phí lưu kho, - Hao hụt, - Mua NL, VTBB và gia công,.. · Nguồn: 6. Công Nợ và Hoá Đơn
- **Bước · loại nghiệp vụ:** B8 · Nhận thông tin 100%
- **Dòng đầu sheet:** *chạy từ 6. Ghi nhận Công Nợ, Chi Phí và Hoá Đơn sheet " TỔNG HỢP CÔNG NỢ NCC"*
- **Quy mô:** 20 dòng có chữ; dòng tiêu đề cột: 3.
- **Nhận dữ liệu từ:**
  - ngoài: 6. Công Nợ và Hoá Đơn *(theo tệp hướng dẫn)* — Tổng hợp toàn bộ khoản công nợ phát sinh từ NCCbao gồm: - Đơn hàng, - Phí lưu kho, - Hao hụt, - Mua NL, VTBB và gia công,.. · Nguồn: 6. Công
  - [6. Ghi nhận Công Nợ, Chi Phí và Hoá Đơn › TỔNG HỢP CÔNG NỢ NCC](13-6-ghi-nhan-cong-no-chi-phi-va-hoa-don.md#f13-s6) *(theo chữ chú trong sheet)* — chạy từ 6. Ghi nhận Công Nợ, Chi Phí và Hoá Đơn sheet " TỔNG HỢP CÔNG NỢ NCC"

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | STT | nhập |  |  |
| B | Loại công nợ | nhập |  |  |
| C | Số chứng từ misa | nhập |  |  |
| D | Mã ncc | nhập |  |  |
| E | Tên ncc | nhập |  |  |
| F | Ngày ghi nhận | nhập |  |  |
| G | Dương: trả NCC Âm: thu NCC > Số tiền | nhập |  |  |
| H | Dương: trả NCC Âm: thu NCC > Số ngày công nợ (tính từ ngày ghi nhận) | nhập |  |  |
| I | Dương: trả NCC Âm: thu NCC > Hình thức TT | nhập |  |  |
| J | Dương: trả NCC Âm: thu NCC > Số hoá đơn | nhập |  |  |
| K | Dương: trả NCC Âm: thu NCC > Chính sách thanh toán | nhập |  |  |

<a id="f15-s5"></a>

## CÔNG NỢ MISA

- **Mục đích (theo hướng dẫn):** Xuất số liệu nợ: số chứng từ, hóa đơn, ngày ghi nhận, số tiền. · Nguồn: Xuất file từ phần mềm Misa
- **Bước · loại nghiệp vụ:** B8 · Nhận thông tin 100%
- **Dòng đầu sheet:** *Xuất từ phần mềm Misa*
- **Quy mô:** 6 dòng có chữ; dòng tiêu đề cột: 4.
- **Nhận dữ liệu từ:**
  - ngoài: Xuất file từ phần mềm Misa *(theo tệp hướng dẫn)* — Xuất số liệu nợ: số chứng từ, hóa đơn, ngày ghi nhận, số tiền. · Nguồn: Xuất file từ phần mềm Misa

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | Tài khoản: 331; Loại tiền: Tổng hợp; Từ ngày 01/7/ > Ngày hạch toán | nhập |  |  |
| B | Tài khoản: 331; Loại tiền: Tổng hợp; Từ ngày 01/7/ > Số chứng từ | nhập |  |  |
| C | Tài khoản: 331; Loại tiền: Tổng hợp; Từ ngày 01/7/ > Mã nhà cung cấp | nhập |  |  |
| D | Tài khoản: 331; Loại tiền: Tổng hợp; Từ ngày 01/7/ > Tên nhà cung cấp | nhập |  |  |
| E | Tài khoản: 331; Loại tiền: Tổng hợp; Từ ngày 01/7/ > Diễn giải | nhập |  |  |
| F | Tài khoản: 331; Loại tiền: Tổng hợp; Từ ngày 01/7/ > Diễn giải chung | nhập |  |  |
| G | Tài khoản: 331; Loại tiền: Tổng hợp; Từ ngày 01/7/ > Mã hàng | nhập |  |  |
| H | Tài khoản: 331; Loại tiền: Tổng hợp; Từ ngày 01/7/ > Tên hàng | nhập |  |  |
| I | Tài khoản: 331; Loại tiền: Tổng hợp; Từ ngày 01/7/ > TK công nợ | nhập |  |  |
| J | Tài khoản: 331; Loại tiền: Tổng hợp; Từ ngày 01/7/ > TK đối ứng | nhập |  |  |
| K | Tài khoản: 331; Loại tiền: Tổng hợp; Từ ngày 01/7/ > Đơn vị chính (ĐVC) | nhập |  |  |
| L | Tài khoản: 331; Loại tiền: Tổng hợp; Từ ngày 01/7/ > Số lượng | nhập |  |  |
| M | Tài khoản: 331; Loại tiền: Tổng hợp; Từ ngày 01/7/ > Đơn giá | nhập |  |  |
| N | Tài khoản: 331; Loại tiền: Tổng hợp; Từ ngày 01/7/ > Phát sinh / Nợ | nhập |  |  |
| O | Tài khoản: 331; Loại tiền: Tổng hợp; Từ ngày 01/7/ > Có | nhập |  |  |
| P | Tài khoản: 331; Loại tiền: Tổng hợp; Từ ngày 01/7/ > Số dư / Nợ | nhập |  |  |
| Q | Tài khoản: 331; Loại tiền: Tổng hợp; Từ ngày 01/7/ > Có | nhập |  |  |
| R | Tài khoản: 331; Loại tiền: Tổng hợp; Từ ngày 01/7/ > Diễn giải chi tiết | nhập |  |  |
| S | Tài khoản: 331; Loại tiền: Tổng hợp; Từ ngày 01/7/ > Số hóa đơn | nhập |  |  |
| T | Tài khoản: 331; Loại tiền: Tổng hợp; Từ ngày 01/7/ > Ngày hóa đơn | nhập |  |  |

<a id="f15-s6"></a>

## ĐỐI CHIẾU CÔNG NỢ DRIVEAPP VÀ M

- **Dòng đầu sheet:** *sheet công nợ ncc · sheet công nợ ncc · sheet công nợ ncc · sheet công nợ ncc · sheet công nợ ncc · sheet công nợ ncc · sheet công nợ ncc · sheet công nợ misa · công thức · công thức · công thức · nhập tay · nhập tay · nhập tay · nhập tay ·*
- **Quy mô:** 17 dòng có chữ; dòng tiêu đề cột: 3.

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | STT | nhập |  |  |
| B | sheet công nợ ncc > Số chứng từ misa | nhập |  |  |
| C | sheet công nợ ncc > Loại công nợ | nhập |  |  |
| D | sheet công nợ ncc > Ngày ghi nhận | nhập |  |  |
| E | sheet công nợ ncc > Mã ncc | nhập |  |  |
| F | sheet công nợ ncc > Tên ncc | nhập |  |  |
| G | sheet công nợ ncc > TỔNG HỢP CÔNG NỢ DRIVE/APP / Số hoá đơn | nhập |  |  |
| H | sheet công nợ ncc > Số tiền | nhập |  |  |
| I | sheet công nợ ncc > Ngày thanh toán | nhập |  |  |
| J | sheet công nợ misa > CÔNG NỢ MISA / Số hoá đơn | nhập |  |  |
| K | công thức > Số tiền | nhập |  |  |
| L | công thức > Ngày thanh toán | nhập |  |  |
| M | công thức > Số hoá đơn | nhập |  |  |
| N | công thức > Chênh lệch số tiền | nhập |  |  |
| O | công thức > Ngày thanh toán | nhập |  |  |
| P | công thức > Tình trạng chung | nhập |  |  |
| Q | nhập tay > Nguyên nhân chênh lệch | nhập |  |  |
| R | nhập tay > Hướng xử lý | nhập |  |  |
| S | nhập tay > Người xử lý | nhập |  |  |
| T | nhập tay > Deadline | nhập |  |  |
| U | nhập tay > Ghi chú | nhập |  |  |
| V | sheet công nợ ncc > Số ngày công nợ (tính từ ngày ghi nhận) | nhập |  |  |
| W | sheet công nợ ncc > Hình thức TT | nhập |  |  |
| X | sheet công nợ ncc > Chính sách thanh toán | nhập |  |  |

<a id="f15-s7"></a>

## CÔNG NỢ NCC GC GỬI

- **Mục đích (theo hướng dẫn):** NCC gửi số liệu nợ: số chứng từ, hóa đơn, ngày ghi nhận, số tiền. · Nguồn: 1. ĐẦU VÀO NCC GC
- **Bước · loại nghiệp vụ:** B8 · Nhận thông tin 100%
- **Dòng đầu sheet:** *CÔNG TY CỔ PHẦN HÓA CHẤT NÔNG NGHIỆP HÀ LONG Lô A 204, Khu công nghiệp Thái Hòa , Xã Đức Lập Hạ, Huyện Đức Hoà, Tỉnh Long An, Việt Nam*
- **Quy mô:** 28 dòng có chữ; dòng tiêu đề cột: 5.
- **Nhận dữ liệu từ:**
  - [1. ĐẦU VÀO NCC GC](08-1-dau-vao-ncc-gc.md) *(theo tệp hướng dẫn)* — NCC gửi số liệu nợ: số chứng từ, hóa đơn, ngày ghi nhận, số tiền. · Nguồn: 1. ĐẦU VÀO NCC GC

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | Số dư nợ đầu kỳ: 692.649.542 > Chứng từ / Ngày | nhập |  |  |
| B | Số dư nợ đầu kỳ: 692.649.542 > Số | nhập |  |  |
| E | Số dư nợ đầu kỳ: 692.649.542 > Diễn giải | nhập |  |  |
| G | Số dư nợ đầu kỳ: 692.649.542 > Tk đối ứng | nhập |  |  |
| H | Số dư nợ đầu kỳ: 692.649.542 > Số phát sinh / Nợ | nhập |  |  |
| J | Số dư nợ đầu kỳ: 692.649.542 > Có | nhập |  |  |
| K | Số dư nợ đầu kỳ: 692.649.542 > Số lượng | nhập |  |  |
| M | Số dư nợ đầu kỳ: 692.649.542 > Giá | nhập |  |  |
| N | Số dư nợ đầu kỳ: 692.649.542 > Tiền | nhập |  |  |

<a id="f15-s8"></a>

## ĐỐI CHIẾU CÔNG NỢ NCC GC VÀ MIS

- **Mục đích (theo hướng dẫn):** Đối chiếu số liệu giữa tổng hợp công nợ NCC và MISA: - xác định chênh lệch, - nguyên nhân và hướng xử lý. · Nguồn: Đối chiều từ sheet "CÔNG NỢ NCC GC GỬI" và "ĐỐI CHIẾU CÔNG NỢ NCC GC VÀ NỘI BỘ"
- **Bước · loại nghiệp vụ:** B8 · Xử lý
- **Dòng đầu sheet:** *sheet công nợ ncc · sheet công nợ ncc · sheet công nợ ncc · sheet công nợ ncc · sheet công nợ ncc · sheet công nợ ncc · sheet công nợ ncc · sheet công nợ misa · công thức · công thức · công thức · nhập tay · nhập tay · nhập tay · nhập tay ·*
- **Quy mô:** 18 dòng có chữ; dòng tiêu đề cột: 3.
- **Nhận dữ liệu từ:**
  - [1. ĐẦU VÀO NCC GC › CÔNG NỢ NCC GC GỬI](08-1-dau-vao-ncc-gc.md#f08-s1) *(theo tệp hướng dẫn)* — Đối chiếu số liệu giữa tổng hợp công nợ NCC và MISA: - xác định chênh lệch, - nguyên nhân và hướng xử lý. · Nguồn: Đối chiều từ sheet "CÔNG 

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | STT | nhập |  |  |
| B | sheet công nợ ncc > Số chứng từ misa | nhập |  |  |
| C | sheet công nợ ncc > Loại công nợ | nhập |  |  |
| D | sheet công nợ ncc > Ngày ghi nhận | nhập |  |  |
| E | sheet công nợ ncc > Mã ncc | nhập |  |  |
| F | sheet công nợ ncc > Tên ncc | nhập |  |  |
| G | sheet công nợ ncc > CÔNG NỢ NCC GC GỬI / Số hoá đơn | nhập |  |  |
| H | sheet công nợ ncc > Số tiền | nhập |  |  |
| I | sheet công nợ ncc > Ngày thanh toán | nhập |  |  |
| J | sheet công nợ misa > CÔNG NỢ MISA / Số hoá đơn | nhập |  |  |
| K | công thức > Số tiền | nhập |  |  |
| L | công thức > Ngày thanh toán | nhập |  |  |
| M | công thức > Số hoá đơn | nhập |  |  |
| N | công thức > Chênh lệch số tiền | nhập |  |  |
| O | công thức > Ngày thanh toán | nhập |  |  |
| P | công thức > Tình trạng chung | nhập |  |  |
| Q | nhập tay > Nguyên nhân chênh lệch | nhập |  |  |
| R | nhập tay > Hướng xử lý | nhập |  |  |
| S | nhập tay > Người xử lý | nhập |  |  |
| T | nhập tay > Deadline | nhập |  |  |
| U | nhập tay > Ghi chú | nhập |  |  |
| V | sheet công nợ ncc > Số ngày công nợ (tính từ ngày ghi nhận) | nhập |  |  |
| W | sheet công nợ ncc > Hình thức TT | nhập |  |  |
| X | sheet công nợ ncc > Chính sách thanh toán | nhập |  |  |

<a id="f15-s9"></a>

## So sánh các lần đồi chiếu

- **Mục đích (theo hướng dẫn):** Tổng hợp và so sánh kết quả đối chiếu công nợ NCC GC giữa các kỳ đối chiếu.
- **Bước · loại nghiệp vụ:** B8 · Xử lý
- **Dòng đầu sheet:** *LẦN GẦN NHẤT · LẦN TRƯỚC ĐÓ · Chênh lệch*
- **Quy mô:** 3 dòng có chữ; dòng tiêu đề cột: 3.
- **Cấp dữ liệu cho:**
  - [ĐÁNH GIÁ NGƯNG HỢP TÁC NCC › 1.5 QLDL](29-danh-gia-ngung-hop-tac-ncc.md#f29-s6) *(theo chữ chú trong sheet)* — Nguồn: 7. Đối chiếu tồn kho › Tổng hợp kết quả, So sánh các lần đối chiếu, Lịch sử đối chiếu

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | STT | ghi là tính, chưa có công thức |  |  |
| B | Mã vật tư | nhập |  |  |
| C | Tên vật tư | nhập |  |  |
| D | ĐVT | nhập |  |  |
| E | LẦN GẦN NHẤT > Tồn cuối | nhập |  |  |
| F | LẦN GẦN NHẤT > Dư cuối | nhập |  |  |
| G | LẦN GẦN NHẤT > Ngày kiểm tồn tại NCC | nhập |  |  |
| H | LẦN GẦN NHẤT > Số lần gửi | nhập |  |  |
| I | LẦN GẦN NHẤT > Tháng/ năm | nhập |  |  |
| J | LẦN TRƯỚC ĐÓ > Tồn cuối | nhập |  |  |
| K | LẦN TRƯỚC ĐÓ > Dư cuối | nhập |  |  |
| L | LẦN TRƯỚC ĐÓ > Ngày kiểm tồn tại NCC | nhập |  |  |
| M | LẦN TRƯỚC ĐÓ > Số lần gửi | nhập |  |  |
| N | Chênh lệch > Tồn cuối | nhập |  |  |
| O | Chênh lệch > Dư cuối | nhập |  |  |

<a id="f15-s10"></a>

## Lịch sử đối chiếu

- **Mục đích (theo hướng dẫn):** Lưu trữ thông tin và kết quả đối chiếu công nợ theo từng kỳ.
- **Bước · loại nghiệp vụ:** B8 · Xử lý
- **Dòng đầu sheet:** *Kết quả sau đối chiếu cần theo dõi*
- **Quy mô:** 6 dòng có chữ; dòng tiêu đề cột: 2.
- **Cấp dữ liệu cho:**
  - [ĐÁNH GIÁ NGƯNG HỢP TÁC NCC › 1.2 ĐP VTBB](29-danh-gia-ngung-hop-tac-ncc.md#f29-s3) *(theo chữ chú trong sheet)* — Nguồn: 1. ĐẦU VÀO NCC GC; 7. Đối chiếu tồn kho › Lịch sử đối chiếu
  - [ĐÁNH GIÁ NGƯNG HỢP TÁC NCC › 1.3 ĐP NL-BTP](29-danh-gia-ngung-hop-tac-ncc.md#f29-s4) *(theo chữ chú trong sheet)* — Nguồn: 1. ĐẦU VÀO NCC GC; 7. Đối chiếu tồn kho › Lịch sử đối chiếu
- **Tài liệu chức năng có nhắc:** [12-kho.md](../../chuc-nang/12-kho.md)

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | Ngày giao dịch | nhập |  |  |
| B | Tên NCC GC | nhập |  |  |
| C | Kho | nhập |  |  |
| D | Mã VTBB | nhập |  |  |
| E | Tên VTBB | nhập |  |  |
| F | ĐVT | nhập |  |  |
| G | Giao dịch trong kỳ NCC GC (G) | nhập |  |  |
| H | Giao dịch trong kỳ theo hệ thống (H) | nhập |  |  |
| I | Lệch SL (H-G) | nhập |  |  |
| J | Tồn theo NCC báo (J) | nhập |  |  |
| K | Tồn theo hệ thống (K) | nhập |  |  |
| L | Lệch Tồn (K-J) | nhập |  |  |
| M | Kết luận | nhập |  |  |
| N | Kết quả sau đối chiếu cần theo dõi > Hướng điều chỉnh NCC GC | nhập |  |  |
| O | Kết quả sau đối chiếu cần theo dõi > Nguyên nhân, ghi chú | nhập |  |  |
| P | Kết quả sau đối chiếu cần theo dõi > Trạng thái xử lý chênh lệnh | nhập |  |  |

<a id="f15-s11"></a>

## Dự chi NCC

- **Mục đích (theo hướng dẫn):** Tổng hợp nhu cầu thanh toán theo Số chứng từ misa, giá trị đơn hàng và thời gian dự kiến chi. · Nguồn: Dư chi đơn hàng, chính sách NCC theo đơn hàng
- **Bước · loại nghiệp vụ:** B8 · Xử lý
- **Bước làm việc:** B8 Đối chiếu công nợ, dự chi, thanh toán
- **Dòng đầu sheet:** *Từ cột C-> L lấy thông tin từ "ĐỐI CHIẾU CÔNG NỢ NCC VÀ MISA" · THÔNG TIN CẦN NHẬP KHI KT THANH TOÁN KO ĐÚNG HẠN · Chạy từ chi tiết thanh toán qua*
- **Quy mô:** 11 dòng có chữ; dòng tiêu đề cột: 2.
- **Nhận dữ liệu từ:**
  - ngoài: Dư chi đơn hàng, chính sách NCC theo đơn hàng *(theo tệp hướng dẫn)* — Tổng hợp nhu cầu thanh toán theo Số chứng từ misa, giá trị đơn hàng và thời gian dự kiến chi. · Nguồn: Dư chi đơn hàng, chính sách NCC theo 
  - [8. Đối chiếu công nợ NCC, thanh toán và dự chi (QLDL) › Chi tiết thanh toán](#f15-s12) *(theo chữ chú trong sheet)* — Chạy từ chi tiết thanh toán qua

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | STT | nhập |  |  |
| B | Tháng chi | nhập |  |  |
| C | Từ cột C-> L lấy thông tin từ "ĐỐI CHIẾU CÔNG NỢ N > Người đề nghị | nhập |  |  |
| D | Từ cột C-> L lấy thông tin từ "ĐỐI CHIẾU CÔNG NỢ N > Số chứng từ misa | nhập |  |  |
| E | Từ cột C-> L lấy thông tin từ "ĐỐI CHIẾU CÔNG NỢ N > Loại công nợ | nhập |  |  |
| F | Từ cột C-> L lấy thông tin từ "ĐỐI CHIẾU CÔNG NỢ N > Ngày ghi nhận | nhập |  |  |
| G | Từ cột C-> L lấy thông tin từ "ĐỐI CHIẾU CÔNG NỢ N > Mã ncc | nhập |  |  |
| H | Từ cột C-> L lấy thông tin từ "ĐỐI CHIẾU CÔNG NỢ N > Tên ncc | nhập |  |  |
| I | Từ cột C-> L lấy thông tin từ "ĐỐI CHIẾU CÔNG NỢ N > Số hóa đơn | nhập |  |  |
| J | Từ cột C-> L lấy thông tin từ "ĐỐI CHIẾU CÔNG NỢ N > Số tiền công nợ | nhập |  |  |
| K | Từ cột C-> L lấy thông tin từ "ĐỐI CHIẾU CÔNG NỢ N > Chính sách thanh toán | nhập |  |  |
| L | Từ cột C-> L lấy thông tin từ "ĐỐI CHIẾU CÔNG NỢ N > Hình thức TT | nhập |  |  |
| M | Từ cột C-> L lấy thông tin từ "ĐỐI CHIẾU CÔNG NỢ N > Số ngày công nợ | nhập |  |  |
| N | Từ cột C-> L lấy thông tin từ "ĐỐI CHIẾU CÔNG NỢ N > Thương hiệu yêu cầu mua | nhập |  |  |
| O | Từ cột C-> L lấy thông tin từ "ĐỐI CHIẾU CÔNG NỢ N > Công ty nhận hoá đơn | nhập |  |  |
| P | Từ cột C-> L lấy thông tin từ "ĐỐI CHIẾU CÔNG NỢ N > Ngày đến hạn thanh toán | nhập |  |  |
| Q | THÔNG TIN CẦN NHẬP KHI KT THANH TOÁN KO ĐÚNG HẠN > Đánh giá rủi ro nếu không thanh toán đúng hạn (lãi suất, bị ngưng đơn,...) | nhập |  |  |
| S | THÔNG TIN CẦN NHẬP KHI KT THANH TOÁN KO ĐÚNG HẠN > Ghi chú | nhập |  |  |
| T | Chạy từ chi tiết thanh toán qua > Số tiền đã thanh toán | lấy từ nơi khác |  |  |
| U | Chạy từ chi tiết thanh toán qua > Số tiền còn lại phải thanh toán | lấy từ nơi khác |  |  |

<a id="f15-s12"></a>

## Chi tiết thanh toán

- **Mục đích (theo hướng dẫn):** Theo dõi hạn nợ, số đã trả, còn nợ và lãi phát sinh. Cập nhật từng lần thanh toán: mã hồ sơ, tiền gốc, lãi suất, tiền lãi, ngày thanh toán và chứng từ minh chứng. · Nguồn: từ sheet "Dự chi theo đơn hàng" và xử lý thông tin
- **Bước · loại nghiệp vụ:** B8 · Xử lý
- **Bước làm việc:** B8 Đối chiếu công nợ, dự chi, thanh toán
- **Dòng đầu sheet:** *Từ cột C-> L lấy thông tin từ "ĐỐI CHIẾU CÔNG NỢ NCC VÀ MISA" · Nhập tay · Nhập tay · Nhập tay · Nhập tay · Nhập tay · Nhập tay · Nhập tay · Nhập tay · Nhập tay · Nhập tay · Nhập tay · Nhập tay · Nhập tay · Nhập tay · Nhập tay*
- **Quy mô:** 21 dòng có chữ; dòng tiêu đề cột: 4.
- **Nhận dữ liệu từ:**
  - ngoài: từ sheet "Dự chi theo đơn hàng" và xử lý thông tin *(theo tệp hướng dẫn)* — Theo dõi hạn nợ, số đã trả, còn nợ và lãi phát sinh. Cập nhật từng lần thanh toán: mã hồ sơ, tiền gốc, lãi suất, tiền lãi, ngày thanh toán v
  - [ĐÁNH GIÁ NGƯNG HỢP TÁC NCC › TỔNG HỢP](29-danh-gia-ngung-hop-tac-ncc.md#f29-s1) *(theo chữ chú trong sheet)* — Tình trạng thanh toán, dự chi - Khoản đã thanh toán, còn phải thanh toán (gốc, lãi), tình trạng; dự chi đã lên lịch (Nguồn: 8. Đối chiếu côn
- **Cấp dữ liệu cho:**
  - [8. Đối chiếu công nợ NCC, thanh toán và dự chi (QLDL) › Tổng hợp thanh toán](#f15-s13) *(theo tệp hướng dẫn)* — Tự động tổng hợp các lần thanh toán theo đơn hàng ; - Tính tổng đã thanh toán, - Số dư còn lại, - Tổng lãi và tình trạng tất toán. Xem lại (
  - [8. Đối chiếu công nợ NCC, thanh toán và dự chi (QLDL) › Dự chi NCC](#f15-s11) *(theo chữ chú trong sheet)* — Chạy từ chi tiết thanh toán qua
  - [ĐÁNH GIÁ NGƯNG HỢP TÁC NCC › 1.5 QLDL](29-danh-gia-ngung-hop-tac-ncc.md#f29-s6) *(theo chữ chú trong sheet)* — Nguồn: 8. Đối chiếu công nợ NCC › Chi tiết thanh toán, Tổng hợp thanh toán, Dự chi NCC

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | THÔNG TIN CHUNG THANH TOÁN > STT | nhập |  |  |
| B | THÔNG TIN CHUNG THANH TOÁN > Người đề nghị | nhập |  |  |
| C | THÔNG TIN CHUNG THANH TOÁN > Số chứng từ misa | nhập |  |  |
| E | THÔNG TIN CHUNG THANH TOÁN > Loại công nợ | nhập |  |  |
| F | THÔNG TIN CHUNG THANH TOÁN > Ngày ghi nhận | nhập |  |  |
| G | THÔNG TIN CHUNG THANH TOÁN > Mã ncc | nhập |  |  |
| H | THÔNG TIN CHUNG THANH TOÁN > Tên ncc | nhập |  |  |
| I | THÔNG TIN CHUNG THANH TOÁN > Số hóa đơn | nhập |  |  |
| J | THÔNG TIN CHUNG THANH TOÁN > Số tiền công nợ | nhập |  |  |
| K | THÔNG TIN CHUNG THANH TOÁN > Chính sách thanh toán | nhập |  |  |
| L | THÔNG TIN CHUNG THANH TOÁN > Hình thức TT | nhập |  |  |
| M | THÔNG TIN CHUNG THANH TOÁN > Số ngày công nợ | nhập |  |  |
| N | THÔNG TIN HỒ SƠ THANH TOÁN > CTY THANH TOÁN | nhập |  |  |
| O | THÔNG TIN HỒ SƠ THANH TOÁN > Ngày lập hồ sơ | nhập |  |  |
| P | THÔNG TIN HỒ SƠ THANH TOÁN > Nội dung thanh toán | nhập |  |  |
| Q | THÔNG TIN HỒ SƠ THANH TOÁN > Ngày gửi HSTT | nhập |  |  |
| R | THÔNG TIN HỒ SƠ THANH TOÁN > Tổng tiền đã thanh toán | nhập |  |  |
| S | THÔNG TIN HỒ SƠ THANH TOÁN > Số lần thanh toán | nhập |  |  |
| T | THÔNG TIN HỒ SƠ THANH TOÁN > Còn lại chưa thanh toán | nhập |  |  |
| U | THÔNG TIN HỒ SƠ THANH TOÁN > Ngày thanh toán | nhập |  |  |
| V | THÔNG TIN HỒ SƠ THANH TOÁN > Tình trạng TT | nhập |  |  |
| W | THÔNG TIN TÍNH LÃI SUẤT QUÁ HẠN > Số ngày quá hạn | nhập |  |  |
| X | THÔNG TIN TÍNH LÃI SUẤT QUÁ HẠN > Lãi suất % (tháng) | nhập |  |  |
| Y | THÔNG TIN TÍNH LÃI SUẤT QUÁ HẠN > Số tiền lãi suất ((9*22*(21/số ngày thực tế hàng tháng)) | nhập |  |  |
| Z | THÔNG TIN TÍNH LÃI SUẤT QUÁ HẠN > Số tiền đã thanh toán lãi suất | nhập |  |  |
| AA | THÔNG TIN TÍNH LÃI SUẤT QUÁ HẠN > Số tiền chưa thanh toán lãi | nhập |  |  |
| AB | (không tên) | tính | `=T6+AA6` |  |

<a id="f15-s13"></a>

## Tổng hợp thanh toán

- **Mục đích (theo hướng dẫn):** Tự động tổng hợp các lần thanh toán theo đơn hàng ; - Tính tổng đã thanh toán, - Số dư còn lại, - Tổng lãi và tình trạng tất toán. Xem lại (người) cần gì chưa rõ · Nguồn: từ sheet "Chi tiết thanh toán"
- **Bước · loại nghiệp vụ:** B8 · Xử lý
- **Bước làm việc:** B8 Đối chiếu công nợ, dự chi, thanh toán
- **Dòng đầu sheet:** *STT · Mã hồ sơ · Người đề nghị · Số chứng từ misa · Tên ncc · Nội dung thanh toán · Tổng công nợ ban đầu · Tổng đã thanh toán gốc · Còn phải thanh toán gốc · Tổng số lần thanh toán · Lần thanh toán cuối · Ngày thanh toán gần nhất · Tổng tiề*
- **Quy mô:** 2 dòng có chữ; dòng tiêu đề cột: 2.
- **Nhận dữ liệu từ:**
  - [8. Đối chiếu công nợ NCC, thanh toán và dự chi (QLDL) › Chi tiết thanh toán](#f15-s12) *(theo tệp hướng dẫn)* — Tự động tổng hợp các lần thanh toán theo đơn hàng ; - Tính tổng đã thanh toán, - Số dư còn lại, - Tổng lãi và tình trạng tất toán. Xem lại (
  - [ĐÁNH GIÁ NGƯNG HỢP TÁC NCC › TỔNG HỢP](29-danh-gia-ngung-hop-tac-ncc.md#f29-s1) *(theo chữ chú trong sheet)* — Lãi chậm thanh toán chưa thanh toán - Lãi chậm thanh toán chưa thanh toán - Khoản thanh toán trễ hạn, tiền lãi phát sinh: … (Nguồn: 8. Đối c
- **Cấp dữ liệu cho:**
  - [ĐÁNH GIÁ NGƯNG HỢP TÁC NCC › 1.5 QLDL](29-danh-gia-ngung-hop-tac-ncc.md#f29-s6) *(theo chữ chú trong sheet)* — Nguồn: 8. Đối chiếu công nợ NCC, thanh toán và dự chi › Tổng hợp thanh toán, Dự chi NCC

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | STT | nhập |  |  |
| B | Mã hồ sơ | nhập |  |  |
| C | Người đề nghị | nhập |  |  |
| D | Số chứng từ misa | nhập |  |  |
| E | Tên ncc | nhập |  |  |
| F | Nội dung thanh toán | nhập |  |  |
| G | Tổng công nợ ban đầu | nhập |  |  |
| H | Tổng đã thanh toán gốc | nhập |  |  |
| I | Còn phải thanh toán gốc | nhập |  |  |
| J | Tổng số lần thanh toán | nhập |  |  |
| K | Lần thanh toán cuối | nhập |  |  |
| L | Ngày thanh toán gần nhất | nhập |  |  |
| M | Tổng tiền lãi phải trả | nhập |  |  |
| N | Tổng đã thanh toán lãi | nhập |  |  |
| O | Còn phải thanh toán lãi | nhập |  |  |
| P | Tổng công nợ còn phải thanh toán | nhập |  |  |
| Q | Tình trạng thanh toán | nhập |  |  |
| R | Ghi chú | nhập |  |  |

<a id="f15-s14"></a>

## BC DỰ CHI THEO THÁNG

- **Mục đích (theo hướng dẫn):** ★ MỚI – Tổng hợp các khoản công nợ Xem lại (người) cần gì chưa rõ · Nguồn: Tổng hợp từ sheet "Dự chi theo đơn hàng"
- **Bước · loại nghiệp vụ:** B8 · Xử lý
- **Bước làm việc:** B8 Đối chiếu công nợ, dự chi, thanh toán
- **Dòng đầu sheet:** *★ SHEET MỚI BỔ SUNG (30/11/2026) – nếu không dùng, xóa sheet này*
- **Quy mô:** 5 dòng có chữ; dòng tiêu đề cột: 4.
- **Nhận dữ liệu từ:**
  - ngoài: Tổng hợp từ sheet "Dự chi theo đơn hàng" *(theo tệp hướng dẫn)* — ★ MỚI – Tổng hợp các khoản công nợ Xem lại (người) cần gì chưa rõ · Nguồn: Tổng hợp từ sheet "Dự chi theo đơn hàng"

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | Tháng | nhập |  |  |
| B | NCC | nhập |  |  |
| C | Số chứng từ MISA | nhập |  |  |
| D | Mã đơn hàng | nhập |  |  |
| E | Giá trị | nhập |  |  |
| F | Hạn thanh toán | nhập |  |  |
| G | Ngày dự kiến chi | nhập |  |  |
| H | Số tiền dự chi | nhập |  |  |
| I | Đã chi | nhập |  |  |
| J | Còn lại | nhập |  |  |
| K | Ghi chú | nhập |  |  |

<a id="f15-s15"></a>

## Lịch kỳ đối chiếu & nhắc việc

- **Mục đích (theo hướng dẫn):** ★ MỚI – Lịch việc đối chiếu / rà soát từng kỳ ở Drive 6, 7, 8 và trạng thái
- **Bước · loại nghiệp vụ:** B8 · Theo dõi
- **Bước làm việc:** B8 Đối chiếu công nợ, dự chi, thanh toán
- **Dòng đầu sheet:** *★ SHEET MỚI BỔ SUNG (30/11/2026) – nếu không dùng, xóa sheet này*
- **Quy mô:** 11 dòng có chữ; dòng tiêu đề cột: 4.

| Cột | Tên | Loại | Công thức (ô đầu) | Hằng số |
|---|---|---|---|---|
| A | Kỳ | nhập |  |  |
| B | Việc cần làm | nhập |  |  |
| C | Drive / sheet | nhập |  |  |
| D | Hạn | nhập |  |  |
| E | Người làm | nhập |  |  |
| F | Trạng thái | nhập |  |  |
| G | Ngày xong | nhập |  |  |
| H | Ghi chú | nhập |  |  |
