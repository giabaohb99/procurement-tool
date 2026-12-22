# YÊU CẦU PHI CHỨC NĂNG — SẢN XUẤT GIA CÔNG

| | |
|---|---|
| Bản | 0.2 |
| Ngày | 22/12/2026 (thêm PCN-SX-18; bản 0.2: 26/11/2026) |
| Người phụ trách | chưa giao |
| Trạng thái | Nháp |
| CR liên quan | bao-CR-712 |

Mỗi yêu cầu một mã `PCN-SX-NN`, ghi **mức đo được** và **cách kiểm**. Phân hệ chưa có mã nên cột *Hiện trạng* đều là
*Chưa đo*; yêu cầu nào chưa có nguồn ghi *Chưa có*. Các ràng buộc dưới lấy từ [`10`](../nghien-cuu/20-tong-quan-nghiep-vu-chuan-tt99.md) §13.3 và
luật chung của hệ.

| Mã | Nhóm | Yêu cầu (đo được) | Cách kiểm | Hiện trạng |
|---|---|---|---|---|
| PCN-SX-01 | Hiệu năng | Chưa có. Quy mô tham khảo từ khảo sát: 10–15 đơn mỗi ngày hoặc 15 đơn mỗi tuần (chưa thống nhất, theo khảo sát 10/2026) | Bộ tiêu chí ở [rà soát API hiệu năng](../../../tai-lieu-ky-thuat/van-hanh/ra-soat-api-hieu-nang.md) khi có mã | Chưa đo |
| PCN-SX-02 | Phân quyền | Mỗi entity quyền mới (dự kiến `production`) phải khai đủ phạm vi trong `SCOPE_FIELDS`, lấy một bản ghi qua `get_scoped`; phạm vi xem theo nhà máy / pháp nhân. Luật hai trục ở [`CLAUDE.md`](../../../../CLAUDE.md) | `test_pham_vi_khai_du_b07.py` | Chưa đo |
| PCN-SX-03 | Dữ liệu nhạy cảm | Chưa có. Khảo sát ghi ba điểm nhạy cảm về chứng từ, thuế với NCC, không ghi trong tài liệu (theo khảo sát 10/2026) | Chưa có | Chưa đo |
| PCN-SX-04 | Giới hạn đầu vào | Cột `String(n)` phải có `max_length` khớp ở schema; danh sách con (dòng BOM, dòng phiếu) phải có trần số dòng | [`backend-input-limits.md`](../../../../.claude/rules/backend-input-limits.md); kiểm ở tầng schema | Chưa đo |
| PCN-SX-05 | Nhật ký và truy vết | Chưa có | Chưa có | Chưa đo |
| PCN-SX-06 | Lưu trữ và dọn dữ liệu | Chưa có | Chưa có | Chưa đo |
| PCN-SX-07 | Sao lưu và khôi phục | Chưa có (dữ liệu sẽ nằm trong CSDL ERP, theo bản sao lưu chung của [Nền tảng](../../nen-tang/chuc-nang/02-yeu-cau-phi-chuc-nang.md) PCN-NT-07) | Chưa có | Chưa đo |
| PCN-SX-08 | Đồng thời | Chưa có. Lưu ý dữ liệu: đơn giá bình quân di động hiện tính lại mỗi lần nhận hàng; thêm nhập thành phẩm với giá tạm thì phải quyết có tính lại bình quân khi chốt giá thật không | [`10`](../nghien-cuu/20-tong-quan-nghiep-vu-chuan-tt99.md) §8.2, §13.3 | Chưa đo |
| PCN-SX-09 | Tích hợp | Dùng lại `tab_product` (nối bằng `product_code`), `tab_inventory`, `tab_inventory_move`, YCMH / ĐMH, công nợ phải trả, bộ máy duyệt. Không thêm bảng biến thể dưới `tab_product`, không đổi / tái dùng `product_code`, không đặt cột giá lên sản phẩm. Kế toán dùng MISA: ranh giới ERP sinh bút toán hay chỉ xuất số chưa chốt (câu C1) | [`10`](../nghien-cuu/20-tong-quan-nghiep-vu-chuan-tt99.md) §3, §13.1, §13.3, §14; [mô hình dữ liệu sản phẩm](../../mat-hang/tai-lieu-ky-thuat/mo-hinh-du-lieu-san-pham.md) | Chưa đo |
| PCN-SX-10 | Khả dụng và thiết bị | Chưa có | Chưa có | Chưa đo |
| PCN-SX-11 | Pháp lý | Hạch toán theo Thông tư 99/2025/TT-BTC (hiệu lực 01/01/2026) và Chuẩn mực kế toán số 02 *Hàng tồn kho*; phần vượt mức bình thường vào thẳng giá vốn, không vào tồn kho; pháp nhân theo chế độ doanh nghiệp nhỏ và vừa thì không dùng 621, 622, 627 (câu C3). Chứng từ phải mang đúng pháp nhân nhận hóa đơn | [`10`](../nghien-cuu/20-tong-quan-nghiep-vu-chuan-tt99.md) §1, §5, §7 | Chưa đo |
| PCN-SX-12 | Vận hành | Chưa có | `/api/system/jobs` khi có việc chạy ngầm | Chưa đo |
| PCN-SX-13 | Bảo mật công thức và giá vốn | Dòng công thức thật của BTP, hàm lượng, mã nguyên liệu mã hóa (`NA`) và giá vốn chỉ hiện với vai trò được cấp; Kinh doanh và NCC gia công thấy tên công thức khác nhau ([`11`](11-san-pham.md) SX-SP-15, SX-SP-17). Chưa chốt ai được xem gì | Bài kiểm phạm vi theo vai trò khi có mã | Chưa đo |
| PCN-SX-14 | Chuyển dữ liệu từ Google Sheets | Mã hàng, định mức, tồn đầu kỳ, ánh xạ mã NCC nhập được bằng Excel có tệp mẫu, chạy thử trước khi ghi, nhập lại không sinh trùng ([`11`](11-san-pham.md) SX-SP-54, [`12`](12-kho.md) SX-KHO-07) | Nhập hai lần cùng tệp, số dòng không đổi | Chưa đo |
| PCN-SX-15 | Toàn vẹn tồn kho | Không cho xuất âm kho; mọi thay đổi tồn đi qua sổ giao dịch, không sửa thẳng số tồn; tồn tính lại được từ sổ ([`12`](12-kho.md) SX-KHO-19, SX-KHO-31) | Bài kiểm dựng lại tồn từ sổ giao dịch | Chưa đo |
| PCN-SX-16 | Không ảnh hưởng Thu mua đang chạy | Mở rộng `tab_product`, `tab_inventory`, định mức bao bì (`tab_packaging_bom`, `tab_packaging_bom_part`) phải giữ nguyên hành vi các màn Thu mua và Giá nguyên vật liệu sản xuất trên prod | Chạy lại bài kiểm Thu mua, kho và cụm giá trước mỗi đợt | Chưa đo |
| PCN-SX-17 | Đo thời lượng xem công thức | Mỗi lần người dùng mở công thức của một bản định mức (có dòng nguyên liệu hoặc phụ gia) ghi MỘT phiên (`tab_formula_view_session`: người, bản, lúc mở, nhịp cuối, thời gian hiện trên màn, thời gian thao tác, phiên đăng nhập); giữ 500 ngày rồi xóa hẳn (không gói R2); chỉ người có `bom.read` và `bom.approve` kèm phạm vi duyệt xem được; công tắc riêng `formula_view_timing_enabled` (mặc định bật). Số đo là **cận trên do trình duyệt khai, máy chủ chỉ kẹp theo đồng hồ của mình**, là số tham khảo, không phải bằng chứng: không dùng một mình làm căn cứ xử lý ai; số duy nhất máy chủ tự thấy là khoảng phiên. Không đo được: nhìn qua vai, chụp màn hình, giả thao tác, chặn yêu cầu, token hết hạn lúc rời trang | Bài kiểm `test_thoi_luong_xem_*_cr818.py` (SQLite) và `backend/scripts/kiem_cr818_mysql.py` (MySQL: hai luồng cùng nhịp, giờ, chỉ mục, migration lên / lùi / lên) | Backend xong, chờ giao diện |
| PCN-SX-18 | Tích hợp Sản phẩm - Kho trên trang mã | Nhãn tồn ở đầu trang và tab Tồn kho dùng CHUNG một lần gọi `GET /api/stock/balances` (cùng bộ tham số, một mục cache); thiếu `stock.read` thì không gọi; số tồn chỉ gồm kho trong phạm vi được giao, chưa được giao kho nào (`scope_message`) thì không có nhãn; đọc tối đa 100 dòng, bị cắt thì nhãn và chữ rê chuột ghi dấu `+`; đang tải, lỗi (kể cả lỗi khi tải lại) hay máy chủ trả thiếu `items` thì nhãn ẩn, không làm vỡ trang; nhãn không đọc khóa tiền. Chi tiết [`20`](20-trang-ma-noi-kho.md) (duoc-CR-854) | `components/product-stock-chips.test.tsx`: cùng bộ tham số, không gọi khi thiếu quyền, `scope_message`, lỗi lúc tải lại, thiếu `items`, dấu `+`; `utils/product-stock.test.ts`. Riêng "không hiện tiền": đọc mã (nhãn không dùng `value`), không có bài kiểm riêng | Đạt (22/12/2026, local) |

**Ảnh sản phẩm (duoc-CR-844).** Nhận JPG, PNG và WebP tối đa 5 MB mỗi ảnh, 20 ảnh mỗi lượt. Chỉ cho quản lý ảnh khi có quyền tạo hoặc sửa sản phẩm trong phạm vi được phép. Khi đường dẫn kho lỗi, danh sách dùng mã liên kết lấy cùng lượt với sản phẩm để đọc ảnh qua API có kiểm quyền.
