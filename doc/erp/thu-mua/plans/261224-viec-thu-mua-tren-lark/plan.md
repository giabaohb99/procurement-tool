---
title: "Đối chiếu việc Thu mua còn mở trên Lark"
description: "Trạng thái thật của 13 việc theo mã nguồn, kế hoạch nhỏ nhất cho phần còn lại"
status: pending
priority: P2
effort: "2 nhỏ, 2 vừa, 1 lớn; 2 việc chờ chốt (B, F)"
branch: feature-product
tags: [thu-mua, lark, phan-quyen, nhap-excel, pwa]
created: 2026-12-24
---

# Đối chiếu việc Thu mua còn mở trên Lark

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 1 | 24/12/2026 | NSU231 | Nháp, chờ chốt 4 câu ở dưới | Cấp số khi bắt đầu từng phase |

Trạng thái kế hoạch: **chưa bắt đầu**. Đọc mã tại `68974381d` (nhánh `feature-product`), **chưa chạy trình duyệt, chưa chạy bài kiểm**.
*Đã xong* nghĩa là mã đã có, không khẳng định prod đang chạy bản đó. Bằng chứng tệp:dòng ở [phase-00](phase-00-bang-chung-doi-chieu.md).

## Bảng trạng thái

| Việc | v1 | v2 | Còn gì | Công sức | Phase |
|---|---|---|---|---|---|
| A. Duyệt theo phân loại | Chưa làm | Chưa làm | Toàn bộ; gác ở máy chủ, màn cấu hình ở v2 | Lớn | [03](phase-03-duyet-theo-phan-loai.md) |
| B. Xuất dữ liệu ra Drive cá nhân | Chưa rõ yêu cầu | Chưa rõ yêu cầu | Xuất tệp đã có; đề nghị không đẩy ra Drive cá nhân | Vừa nếu làm | [06](phase-06-viec-cho-chot.md) |
| C. ĐMH báo thiếu nhà cung cấp | Đã xong | Đã xong | Thử lại rồi đóng | Không | — |
| D. Chép mã hàng trên ĐMH | Đã xong khi khóa sửa | Đã xong ở bảng | Thẻ điện thoại v2 chép trong hộp chi tiết | Không | — |
| E. Nhập phòng ban | Đã ngừng, trỏ sang v2 | Xong một phần | Bỏ cột phòng cấp trên, ô trống không được xóa dữ liệu, hướng dẫn cờ xóa | Nhỏ | [02](phase-02-nhap-excel-phong-ban.md) |
| F. Checklog và quan sát VPS | Không làm ở v1 | Xong một phần | Màn nhật ký đã có; tài nguyên VPS mới xem qua bot | Vừa | [06](phase-06-viec-cho-chot.md) |
| G. Xem nhân viên, phạm vi *Của mình* | Đã xong | Đã xong | Thử bằng tài khoản thật rồi đóng | Không | — |
| H1. Bảng YCMH ẩn nhân sự phụ trách | Đã xong | Đã xong | Ô lọc vẫn còn, cố ý | Không | — |
| H2. TĐMH lọc nhà cung cấp | Đã xong | Đã xong | Nằm trong bộ lọc điều kiện | Không | — |
| H3. Trang chủ tìm phiếu | Chưa làm (đóng băng) | Chưa làm | Hộp tìm v2 mới tìm màn, chưa tìm phiếu | Vừa | [04](phase-04-tim-phieu-theo-tu-khoa.md) |
| H4. YCTT hiện 2 bóng lỗi | **Còn lỗi** | Đã xong | Bỏ bóng lặp ở v1 | Nhỏ | [01](phase-01-yctt-v1-hai-bong-loi.md) |
| I. Mobile và PWA cho ERP mới | Có PWA riêng | Xong một phần | v2 chưa có PWA; chưa kiểm hết màn trên máy thật | Vừa | [05](phase-05-pwa-va-kiem-dien-thoai.md) |
| J. Nghiệp vụ thu mua đến sản xuất | Không áp dụng | Đã xong phần tìm hiểu | Tài liệu đã có, còn câu hỏi cho Kế toán, Thu mua | Không | [06](phase-06-viec-cho-chot.md) |

## Thứ tự và phụ thuộc

1. Phase 01 và 02: làm ngay, song song. 02 chặn mất dữ liệu trưởng bộ phận.
2. Phase 03: ưu tiên nghiệp vụ, bắt đầu khi chốt câu 1.
3. Phase 04 và 05: song song với nhau và với 03.
4. Phase 06: chỉ mở việc khi có câu trả lời 3 và 4.

Không phase nào sửa chung tệp mã. Tệp dùng chung (`change-log.md`, `nhat-ky-task.md`, `api.md` của Thu mua, bài HDSD) do người gộp ghi
sau cùng, theo từng phase. Chỉ phase 05 sửa `package.json`. Cây hiện tại đang có việc khác chưa commit, kể cả `query-keys.ts`:
làm trong worktree từ `origin/erp-v2`. Riêng kế hoạch Kho đã chốt 30/11 là chưa sửa Thu mua; các phase này không đụng nhận hàng hay công nợ.

## Tiêu chí xong chung

- Bài kiểm của phase xanh; v2 thêm `typecheck` và `lint` 0 lỗi; backend thêm `ruff` 0 lỗi.
- Có người thử trên trình duyệt theo kịch bản trong phase, kể cả khổ 390px nếu đụng giao diện v2.
- Cập nhật tài liệu chức năng, API, HDSD và chỉ mục trợ lý khi đổi cách dùng.

## Câu cần chốt

1. Phiếu lẫn bao bì và loại khác: đề nghị người duyệt bao bì **không** duyệt được, phiếu do trưởng bộ phận chung duyệt cả phiếu.
2. Trưởng bộ phận chung có vẫn duyệt được phiếu toàn bao bì không: đề nghị **có**, để thay nhau khi vắng.
3. Drive: đề nghị giữ nút tải về; nếu cần Drive thì chỉ Drive dùng chung của công ty. Cho biết ai dùng, dữ liệu nào.
4. Màn quan sát VPS trong ERP: đề nghị **chưa làm**, dùng bot đang có; có làm thì chỉ quản trị xem.
