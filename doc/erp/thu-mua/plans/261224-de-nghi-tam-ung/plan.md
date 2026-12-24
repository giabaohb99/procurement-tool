---
title: "Đề nghị tạm ứng cho đơn mua hàng và cấn trừ vào đề nghị thanh toán"
description: "Phiếu đề nghị tạm ứng (PĐNTU) theo ĐMH, giữ chỗ và cấn trừ dần vào YCTT, ghi nhận hoàn ứng, hai mẫu in"
status: pending
priority: P1
effort: "khoảng 2h15 thời gian agent"
branch: "nhánh mới từ origin/erp-v2 (không làm trên feature-product)"
tags: [thu-mua, tai-chinh, tam-ung, yctt, cong-no]
created: 2026-12-24
---
# Đề nghị tạm ứng (PĐNTU)

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 1 | 24/12/2026 | Chờ giao | Nháp | Chưa cấp (sổ đang tới 895; giữ số và đẩy ngay khi nhận việc) |

Trạng thái kế hoạch: chờ chốt câu hỏi.

## Đã có gì trong hệ

| Đã có | Khác gì với yêu cầu | Dùng lại |
|---|---|---|
| Tiền treo trả trước: YCTT `prepay=1`, CR-146 / 267 / 268 | Công ty chi thẳng cho **NCC**; không có người nhận tạm ứng, dòng chi phí hay hoàn ứng của nhân sự | Luật trần `min(còn tạm ứng, còn nợ)`, trừ phiếu cũ trước |
| Cấn trừ ghi trên YCTT, thực thi lúc **Duyệt**: `offset_amount`, CR-260 | Chỉ trừ tiền treo cấp NCC, **không giữ chỗ** | Điểm thực thi `set_status`, bảng xem trước trong hộp tạo YCTT |
| Mẫu in 002/BM/PKT, *Mẫu thường* / *Mẫu thuế* | Bảng *Đã tạm ứng/thanh toán* và ô *Phải hoàn lại cho Công ty* đang để trống điền tay | Điền số thật vào đúng hai chỗ đó |
| Chi phí thu mua `tab_po_cost` + danh mục loại chi phí | Chi phí Quyết toán sinh công nợ, chưa biết ai đã ứng tiền | Danh mục loại chi phí; công nợ để cấn trừ |

Kết luận: phiếu tạm ứng là chứng từ **mới**. Không nhét vào YCTT vì YCTT gắn với NCC và NSTM có quyền ghi nhận chi.

## Thiết kế chốt

- Một PĐNTU = một ĐMH + một người nhận (nhân sự), nhiều dòng chi phí. Chỉ phiếu **Đã thanh toán** mới được cấn trừ.
- Trạng thái `SMALLINT`: 1 Nháp, 2 Chờ duyệt, 3 Đã duyệt, 4 Đã thanh toán. Từ chối = trả về Nháp kèm lý do.
- Sổ `tab_advance_settlement` là nguồn duy nhất của số đã dùng. Còn lại = số tiền dòng − (đang giữ + đã trừ + đã hoàn).
- Lưu YCTT nháp là **giữ chỗ**; duyệt thì thành **đã trừ** và cộng vào `payable.paid_amount`; xóa nháp / từ chối thì **nhả**.
- Chỉ trừ khi trùng **pháp nhân + ĐMH + NCC + loại công nợ** (và dòng hàng, nếu dòng tạm ứng có chỉ định).
- `YCTT.total` luôn là số còn phải chi, nên v1, danh sách và báo cáo cũ không phải đổi nghĩa.

## Ví dụ: công nợ 10.800.000 đ

| | Tạm ứng | Trừ vào YCTT | Công ty chi thêm | Hoàn lại công ty |
|---|---:|---:|---:|---:|
| Thiếu | 4.000.000 | 4.000.000 | 6.800.000 | 0 |
| Đủ | 10.800.000 | 10.800.000 | 0 | 0 |
| Dư | 12.000.000 | 10.800.000 | 0 | 1.200.000 |

## Phase

| # | Nội dung | Chờ | Công sức | Trạng thái |
|---|---|---|---|---|
| [01](phase-01-be-phieu-tam-ung-va-quyen.md) | Backend: bảng, migration, quyền, vòng đời phiếu | Câu 1, 2 | 25 phút | chờ |
| [02](phase-02-be-can-tru-va-hoan-ung.md) | Backend: giữ chỗ, cấn trừ, hoàn ứng | 01 | 35 phút | chờ |
| [03](phase-03-fe-man-phieu-tam-ung-va-in.md) | v2: danh sách, chi tiết, hai mẫu in PĐNTU | 01 | 25 phút | chờ |
| [04](phase-04-fe-can-tru-tren-yctt.md) | v2: hộp tạo YCTT, chi tiết và bản in YCTT | 02 | 25 phút | chờ |
| [05](phase-05-v1-va-tich-hop.md) | v1 chỉ hiển thị, Excel, Trợ lý / MCP | 02 | 10 phút | chờ |
| [06](phase-06-kiem-thu-tai-lieu-phat-hanh.md) | Kiểm trên MySQL, tài liệu, phát hành | 03, 04, 05 | 15 phút | chờ |

02 song song với 03; sau 02 thì 04 song song với 05 (và 03 nếu chưa xong). Không phase song song nào sửa chung tệp.
Công sức là thời gian agent viết mã và chạy cụm kiểm, không gồm chờ chốt, soát tay và deploy.
**Lên prod cùng lúc 01-05**: có phiếu mà chưa có cấn trừ thì người dùng tưởng tiền đã được trừ.

## Câu cần chốt

1. Tiền tạm ứng trả cho bên thứ ba (xe, bốc xếp) có được trừ vào tiền NCC bán hàng không? Đề nghị: **không**, trừ vào công nợ của đúng bên nhận tiền.
2. QLTM **hoặc** Admin duyệt là đủ? Ai bấm *Đã thanh toán* và ghi hoàn ứng? Đề nghị: một người là đủ; cùng nhóm duyệt bấm; không tự duyệt phiếu mình lập hoặc mình nhận tiền.
3. YCTT còn tạm ứng chưa trừ thì có chặn gửi duyệt không? Đề nghị: chặn, trừ khi ghi lý do.
4. Xin tệp đính kèm nhắc trong yêu cầu (không có trên Lark): danh mục chi phí và mẫu in. Tạm dùng danh mục Loại chi phí thu mua và khung 002/BM/PKT.
5. Phiếu lập **sau** khi đã chi hay cả khi xin tiền trước? Đề nghị: cho cả hai; lúc cấn trừ sửa giảm được theo số thực chi.
