# Tài liệu chức năng — ĐÃ CHUYỂN VỀ TỪNG PHÂN HỆ

> **03/11/2026 (bao-CR-712):** tài liệu chức năng nay nằm trong `doc/erp/<phan-he>/chuc-nang/` của từng phân hệ (bản đồ ở
> [`doc/README.md`](../README.md)). Thư mục này chỉ còn phần Nhân sự (`17-nghi-phep.md`, `18-dat-phong-hop.md`,
> `21-lich-lam-viec.md`) chờ người phụ trách HRM dời về `doc/erp/hrm/chuc-nang/`; các liên kết trong bảng dưới đã trỏ chỗ mới.

Mỗi chức năng một file riêng. Khi có thay đổi (thêm/bớt trường, đổi quyền, đổi luồng),
cập nhật trực tiếp vào file tương ứng.

Mục lục toàn bộ tính năng: [00-muc-luc.md](00-muc-luc.md)

## Tài liệu đã có

| File | Chức năng |
|------|-----------|
| [01-phieu-khao-sat.md](../erp/thu-mua/chuc-nang/10-phieu-khao-sat.md) | Phiếu khảo sát (NCC + Sản phẩm) |
| [16-du-an-cong-viec.md](../erp/cong-viec/chuc-nang/10-du-an-cong-viec.md) | Dự án — quản lý công việc (ERP v2) |
| [../erp/hrm/02-nghi-phep.md](../erp/hrm/02-nghi-phep.md) | Nghỉ phép — đơn nghỉ · quỹ phép năm · lịch nghỉ (ERP v2, trong phân hệ Nhân sự) — **đã dời sang `doc/erp/hrm/`** (22/10/2026) |
| [18-dat-phong-hop.md](18-dat-phong-hop.md) | Đặt phòng họp — lịch phòng · phiếu đặt chạy qua bộ máy duyệt · danh mục phòng (ERP v2, trong phân hệ Nhân sự) |
| [19-bao-cao-thuc-hien-ycbg.md](../erp/thu-mua/chuc-nang/19-bao-cao-thuc-hien-ycbg.md) | Báo cáo thực hiện — khối theo dõi tiến trình thương vụ trên chi tiết Yêu cầu báo giá (ERP v2). Xem thêm TDD kỹ thuật [`tdd-bao-cao-thuc-hien-ycbg.md`](../erp/thu-mua/tai-lieu-ky-thuat/tdd-bao-cao-thuc-hien-ycbg.md) |
| [../erp/hrm/03-lich-lam-viec.md](../erp/hrm/03-lich-lam-viec.md) | Lịch làm việc — mẫu lịch tuần · gán theo 4 cấp · tính ngày công · xem lịch (ERP v2, trong phân hệ Nhân sự) — **đã dời sang `doc/erp/hrm/`** (22/10/2026) |
| [22-ket-noi-ai-rieng-va-kho-skill.md](../erp/tro-ly-ai/chuc-nang/10-ket-noi-ai-rieng-va-kho-skill.md) | Kết nối AI riêng + Kho skill AI — khóa kết nối · nối Claude / Cursor / Gemini · công cụ và skill · quản trị kho skill · nhật ký và lỗi (ERP v2, Trang cá nhân + phân hệ Kho skill AI) |
| [../erp/hrm/05-bao-cao-nhan-su.md](../erp/hrm/05-bao-cao-nhan-su.md) | Báo cáo Nhân sự — kho mẫu báo cáo và mười lăm báo cáo đang chạy (biến động và cơ cấu, nghỉ phép, quỹ phép, hợp đồng lao động, hồ sơ còn thiếu, sổ quản lý lao động, mẫu 01/PLI, quỹ lương, phúc lợi theo dịp, cơ cấu quản lý, điều chuyển, có mặt theo ngày, yêu cầu sửa hồ sơ, sử dụng phòng họp, đối tượng theo luật) và ô Lịch nhắc trong tháng, ERP v2. Bài Help Center: thẻ **Hướng dẫn sử dụng Báo cáo Nhân sự** (`seed_help_bao_cao_nhan_su.py`, duoc-CR-686, mở rộng duoc-CR-687, 688, 689; duoc-CR-692 bỏ phần kế hoạch; duoc-CR-693 quỹ lương đọc ô lương ở hồ sơ nhân sự); nội dung ở tài liệu và ở seed phải khớp nhau |
| [../erp/kho/chuc-nang/09-huong-dan-su-dung-kho.md](../erp/kho/chuc-nang/09-huong-dan-su-dung-kho.md) | Kho — hướng dẫn sử dụng: nhận hàng theo ĐMH, phiếu kho (Lấy từ / Đưa vào, xác nhận, duyệt, chuyển, in, sửa sai, kiểm kê), xem tồn, chi tiết mã và biểu đồ Hàng vào ra, Báo cáo kho, thiết lập kho, Loại nhập xuất, ô Lô, số seri (ERP v2). Bài Help Center: thẻ **Hướng dẫn sử dụng Kho: nhận hàng, phiếu kho, tồn và báo cáo** (`seed_help_kho.py`, bao-CR-810); nội dung ở tài liệu và ở seed phải khớp nhau |
| [../erp/san-xuat/chuc-nang/19-huong-dan-san-pham-man-hinh-p9.md](../erp/san-xuat/chuc-nang/19-huong-dan-san-pham-man-hinh-p9.md) | Sản phẩm (Sản xuất) — màn P9: lập và sửa bản định mức, tra cứu định mức, tên pháp lý, nơi được phép, danh sách mã và Xuất Excel (ERP v2). Bài Help Center: thẻ **Hướng dẫn sử dụng Sản phẩm: lập định mức, tên pháp lý và tra cứu** (`seed_help_san_pham_man_hinh_cr824.py`, duoc-CR-841); nội dung ở tài liệu và ở seed phải khớp nhau |
| [../erp/san-xuat/chuc-nang/18-gia-nvl-doc-dinh-muc-chung.md](../erp/san-xuat/chuc-nang/18-gia-nvl-doc-dinh-muc-chung.md) | Giá nguyên vật liệu đọc định mức chung — công tắc nguồn định mức, dải thông báo ở năm màn tính và màn Định mức bao bì cũ, ba cảnh báo mới (ERP v2 và v1; duoc-CR-825). Bài Help Center: bài **Giá NVL sản xuất — Định mức đọc từ bảng chung: công tắc, thông báo và cảnh báo mới** (`seed_help_gia_nvl_dinh_muc_chung_cr825.py`); nội dung ở tài liệu và ở seed phải khớp nhau |
| [../erp/san-xuat/chuc-nang/17-huong-dan-san-pham-dinh-muc-ma-nha-cung-cap.md](../erp/san-xuat/chuc-nang/17-huong-dan-san-pham-dinh-muc-ma-nha-cung-cap.md) | Sản phẩm (Sản xuất) — tab Định mức, Mã nhà cung cấp, Lịch sử thay đổi, màn Mã nhà cung cấp (trước là Duyệt), ghi thời gian xem công thức (ERP v2). Bài Help Center: thẻ **Hướng dẫn sử dụng Sản phẩm: định mức và mã nhà cung cấp** (`seed_help_san_pham_dinh_muc_ma_ncc_cr820.py`, duoc-CR-820); nội dung ở tài liệu và ở seed phải khớp nhau |
| [../erp/san-xuat/chuc-nang/16-hop-dong-giay-phep-noi-gia-cong.md](../erp/san-xuat/chuc-nang/16-hop-dong-giay-phep-noi-gia-cong.md) | Hợp đồng và giấy phép nơi gia công — bật nơi gia công · hợp đồng gia công · giấy phép · màn hạn gộp · nhập Excel (ERP v2, phân hệ Sản xuất; bao-CR-818; seed `seed_help_hop_dong_giay_phep_gia_cong_cr818.py`); nội dung ở tài liệu và ở seed phải khớp nhau |

Danh sách đầy đủ ở [00-muc-luc.md](00-muc-luc.md); bảng trên chỉ liệt kê vài mục
tiêu biểu, đừng coi là danh sách đủ.

## Quy ước cột trong bảng trường

- **Trường**: tên hiển thị (kèm mã kỹ thuật trong ngoặc).
- **Kiểu nhập**: Nhập tay / Nhập số / Nhập nhiều dòng / Chọn (danh sách) / Chọn ngày / Checkbox / Tự tính / Tự động.
- **Mặc định**: giá trị khi mới tạo dòng (trường số mặc định 0 nhưng hiển thị trống).
- **Bắt buộc**: `Không` / `Khi gửi duyệt` (không bắt buộc lúc Nháp, bắt buộc khi bấm Gửi duyệt) / `Có`.
- **Nguồn / Giá trị**: bảng nguồn (nếu Chọn) hoặc danh sách giá trị cố định.
- **Người sửa**: vai trò được phép chỉnh + điều kiện trạng thái.

## Vai trò quy ước

- **NSPT / Người tạo phiếu**: quyền `survey:write` (hoặc `create` khi tạo mới). Sửa các trường nội dung.
- **TP/QL / Người duyệt**: quyền `survey:approve`. Chỉ sửa các trường duyệt.
