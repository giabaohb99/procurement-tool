# Báo cáo mã đợt 2b của P9 (duoc-CR-824)

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.1 | 16/12/2026 | anh Được (NSU231) | Nháp, chờ rà mã | duoc-CR-824-san-pham-p9-man-hinh |

Phạm vi: B08 so hai bản, B04 phiếu in, B12 nơi được phép, đồng bộ nhãn Làm tại / Làm trong nhà, bốn điểm rà mã 2a (N1 đến N4) và G1.

## Điểm tự quyết

1. Khóa ghép dòng (vai, mã thành phần hoặc mô tả chuẩn hóa); trùng khóa ghép theo thứ tự. Đổi mã thành phần là Bỏ cộng Thêm.
2. Dòng Bỏ xếp chen ngay trước dòng cùng số của bản mới; nếu đổi thì sửa `sortKey` ở `utils/bom-diff.ts`.
3. Hai bản cùng mã sản phẩm: bản số nhỏ là bản cũ khi tick; khác mã theo thứ tự tick. Trang có nút Đổi chiều.
4. Tick hai bản chỉ ở khổ rộng: thẻ điện thoại là một `<button>` nên không lồng ô tick được (React cảnh báo nút lồng nút). Trên điện thoại so qua nút So với bản trước.
5. Phiếu in mang lựa chọn trên đường dẫn (`levels`, `qty`, `title`, `loss`); giá trị lạ về mặc định. Phiếu không có cột giá. Cổng quyền `bom.print` ở `print-route-access.ts` (máy chủ đòi thêm `bom.read`).
6. B12 chỉ đọc, gác `bom.read` hoặc `legal_name.read`; ô tên pháp lý, loại tên, nút xem theo tên chỉ có với `legal_name.read`. Xem theo là khóa xếp `processor_name` hoặc `legal_name`.
7. Ô Làm tại mới (`BomPlaceSelect`) tra nơi gia công tại máy chủ qua `/api/processors/options?q=`, dùng lại `useLegalProcessorOptions`; không sửa `processor-api.ts`.

## Kiểm

- `tsc --noEmit`: 0 lỗi mới (còn 1 lỗi của người khác ở `packaging-bom-import-button.tsx`, tệp chưa theo dõi, không add).
- eslint: 0 lỗi.
- vitest `src/modules/production src/app/router src/shared/constants`: 96 tệp, 808 bài xanh (trước các bài sửa nhỏ cuối, đã chạy lại các tệp liên quan).
- Backend: `test_san_pham_p9_tra_cuu_dinh_muc_cr824`, `test_dong_bo_giao_dien_v2`, `test_pham_vi_khai_du_b07` xanh (33 bài); ruff còn đúng 1 lỗi cũ ở `stock/stock_matrix.py`.
- Ảnh: `cr824-d2b-*` (so hai bản, so khác nơi, phiếu in, phiếu in mọi tầng, nơi được phép, danh sách tick) ở 390 (iPhone 12 giả lập thiết bị) và 1440, sáng và tối.

## Còn lại

- Chưa thử in thật ra giấy (chỉ xem trang in trên màn hình).
- Ca 06-R3 đến R8 của phase 06 cần anh Được duyệt tay, đặc biệt R8 (hai phiên cho hai bản ở bảng Ai đã xem).
