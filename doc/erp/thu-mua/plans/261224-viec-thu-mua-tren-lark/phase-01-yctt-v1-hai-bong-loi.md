# Phase 01: YCTT v1 hiện hai bóng lỗi (việc H4)

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 1 | 24/12/2026 | NSU231 | Nháp | Cấp khi làm |

**Ưu tiên:** P2. **Công sức:** nhỏ. **Chặn bởi:** không. v1 đóng băng nhưng đây là sửa lỗi.

## Nguyên nhân và luồng

Bấm Gửi duyệt → PATCH lưu → POST gửi → máy chủ trả 400 thiếu hóa đơn → `api/client.ts` hiện bóng 1 → `catch` của trang hiện bóng 2.

## Cách làm

1. Ở `frontend/src/pages/PaymentRequestDetail.tsx`, bỏ `toast.error` lặp trong `catch` của các lệnh **ghi**: tạo (204), lưu (440), gửi (451), lưu bản in (470), hành động (473), từ chối (537).
2. Giữ câu lỗi của `refresh-preview` (483): đó là GET, `client.ts` không tự báo. Soát thêm `applyRefresh` ngay dưới.
3. Giữ nguyên `return` khi lưu hỏng và `loadAll()` khi gửi hỏng. Không sửa `client.ts`: nhiều màn dựa vào nó.
4. Không gộp các trang v1 khác vào CR này. Nhiều trang có cùng kiểu viết; ghi lại, xử lý khi có người báo.

**Tệp sửa:** chỉ `frontend/src/pages/PaymentRequestDetail.tsx`. Không đổi API, dữ liệu, quyền.

## Kiểm

- [ ] Kiểm kiểu v1: không tăng lỗi so với mức nền 4 lỗi cũ.
- [ ] Nháp trống hóa đơn, bấm Gửi duyệt: đúng **một** bóng lỗi, phiếu vẫn Nháp, phần vừa sửa đã lưu.
- [ ] Lưu hỏng: một bóng, không gọi `/submit`. Ngắt mạng: vẫn có một bóng.
- [ ] Phiếu đủ hóa đơn gửi được; duyệt, từ chối, tạo phiếu vẫn báo lỗi một lần.
- [ ] v2: cùng ca, một bóng lỗi.

## Rủi ro và lùi

Bỏ nhầm câu của GET làm lỗi im lặng: khả năng thấp, ảnh hưởng vừa; chặn bằng bước 2. Lùi: hoàn commit và dựng lại `web`.
