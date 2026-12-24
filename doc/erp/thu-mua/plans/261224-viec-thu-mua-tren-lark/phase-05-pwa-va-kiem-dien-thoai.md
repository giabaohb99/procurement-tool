# Phase 05: PWA và kiểm điện thoại cho ERP mới (việc I)

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 1 | 24/12/2026 | NSU231 | Nháp | Cấp khi làm |

**Ưu tiên:** P2. **Công sức:** vừa. **Chặn bởi:** không.

## Phạm vi

- **Đợt 1:** cài ERP lên màn hình chính, mở toàn màn, tự nhận bản mới an toàn. **Không** cho làm việc khi mất mạng, **không** lưu API vào máy.
- **Đợt 1:** kiểm màn Thu mua, Tài chính, Duyệt, Trang chủ ở 390px bằng giả lập và một iPhone, một Android thật.
- **Để sau:** thông báo đẩy cho v2. Đường dẫn hiện theo v1 và một người cài cả hai app có thể nhận hai lần; cần việc riêng.

## Cách làm

1. Thêm `vite-plugin-pwa` bản hỗ trợ Vite 8 (từ 1.3.0) vào `frontend-v2/package.json`; xác nhận bản cụ thể với `vite ^8.2.1` lúc cài.
2. Khai manifest ở `vite.config.ts`: tên **DEGO ERP**, biểu tượng 192, 512, maskable trong `public/`; thêm thẻ màu và biểu tượng Apple ở `index.html`.
3. Service worker chỉ lưu tệp tĩnh. Loại khỏi trang dự phòng: `/api/`, `/oauth/`, `/.well-known/`. API luôn đi mạng.
4. Có bản mới thì hiện nút **Tải lại**, không tự tải khi đang sửa phiếu. Ẩn khi in (bài học duoc-CR-685).
5. `docker/nginx.erp.prod.conf`: `index.html`, `sw.js`, manifest không lưu đệm lâu; chép đủ khối header bảo mật vào location mới.
6. Kiểm từng màn theo bảng dưới. Lỗi giao diện tìm được thì tách CR nhỏ theo màn.

| Nhóm | Phải đạt ở 390px |
|---|---|
| Danh sách YCMH, YCBG, ĐMH, TĐMH, YCTT, công nợ | Không tràn ngang trang; lọc, phân trang, mở phiếu được |
| Chi tiết và hộp dòng | Nhập, lưu, gửi, duyệt, đính kèm được; bàn phím không che nút |
| Đăng nhập, duyệt, tải tệp, bản in | Đi trọn luồng trong app đã cài |

**Tệp sửa:** `package.json`, `package-lock.json`, `vite.config.ts`, `index.html`, `public/`, `src/main.tsx`, thành phần báo bản mới, nginx ERP. Không phase nào khác sửa nhóm này.

## Kiểm

- [ ] `typecheck`, `lint`, dựng bản phát hành; vitest cho thành phần báo bản mới.
- [ ] Trên HTTPS dev: cài, mở lại, đăng nhập, hết phiên, đăng xuất, đổi tài khoản; bộ nhớ đệm không có câu trả lời `/api`.
- [ ] Phát hành hai bản liên tiếp: phiếu đang sửa không mất; bấm Tải lại thì lên bản mới.
- [ ] Màn đồng ý OAuth vẫn có header cấm nhúng khi service worker đang chạy.
- [ ] Mất mạng: báo rõ, không giả vờ đã lưu.

## Rủi ro và lùi

| Rủi ro | Mức | Cách giảm |
|---|---|---|
| Kẹt bản cũ sau phát hành | Vừa x Cao | Không lưu đệm `sw.js`, thử nâng cấp hai bản |
| Lộ dữ liệu trên máy dùng chung | Thấp x Cao | Tuyệt đối không lưu API |
| Mất phần đang nhập | Vừa x Cao | Người dùng tự bấm Tải lại |

Lùi: phát hành service worker **tự gỡ** và xóa bộ đệm của ERP, giữ đường `sw.js` một thời gian. Chỉ hoàn commit là chưa đủ.
