# Phase 06 — Kiểm trên MySQL, tài liệu, phát hành

Ưu tiên P1 · chờ · khoảng 15 phút agent · Phụ thuộc: 03, 04, 05 · [Tổng quan](plan.md)

## Ma trận kiểm

| Tầng | Kiểm gì |
|---|---|
| Đơn vị | Gợi ý phân bổ, tổng tiền, chuyển trạng thái, nút theo quyền |
| Tích hợp (SQLite) | PĐNTU → YCTT → công nợ → tiến độ ĐMH; nhả; hoàn ứng; phạm vi |
| MySQL thật, dữ liệu tạo riêng rồi dọn | Hai luồng cùng giữ một tạm ứng: đúng một luồng thắng; duyệt đồng thời hai YCTT; hai luồng cùng hoàn ứng |
| Trình duyệt | NSTM lập, Admin duyệt và ghi thanh toán, NSTM tạo YCTT, QLTM duyệt, hoàn phần dư; in bốn bản |
| v1 | Mở, lưu nháp, gửi duyệt, in YCTT có cấn trừ |

Truy vấn đối chiếu sau kịch bản, cả ba phải ra 0 dòng: dòng tạm ứng có tổng sổ sống lớn hơn số tiền; `advance_amount` khác tổng sổ; công nợ âm.

## Tài liệu

`chuc-nang/14-yeu-cau-thanh-toan.md` (mục cấn trừ tạm ứng), tài liệu chức năng PĐNTU mới, `01-yeu-cau-chuc-nang.md`, `02-yeu-cau-phi-chuc-nang.md`, `api.md` (chạy `dung_bang_api.py`), `README.md` của thu-mua (thêm dòng kế hoạch này), change-log, sổ nhật ký, HDSD, cẩm nang thu mua, nạp lại RAG. Chạy `KIEM_TAI_LIEU_ROOT=$PWD python backend/scripts/kiem_tai_lieu.py`.

## Phát hành

1. Dev: chạy đủ ma trận, người thu mua nghiệm thu ba ví dụ.
2. Prod chỉ khi có lệnh rõ, theo `quy-trinh-nhanh-va-deploy.md`: sao lưu, migration, api, v1 và v2 cùng đợt.
3. Kiểm quyền: `pur_staff` không duyệt được, `pur_admin` và `pur_manager` duyệt được. Vai trò tự tạo trên prod phải tick tay.
4. Không nạp tạm ứng cũ. Khoản đang dở thì lập PĐNTU mới, đính chứng từ cũ, đi đủ các bước.

## Quay lui

| Lúc | Cách |
|---|---|
| Chưa có PĐNTU nào | Quay lại bản mã trước, giữ bảng rỗng |
| Đã có phiếu, chưa có cấn trừ duyệt | Bỏ YCTT nháp đang giữ, ẩn menu, quay lại mã |
| Đã có cấn trừ duyệt | Không gỡ sổ và bảng; sửa tiến. Công nợ đã đúng ở `paid_amount` |

## Xong khi

Ba truy vấn đối chiếu ra 0 dòng, kiểm đồng thời đạt, HDSD hiện trên Trung tâm trợ giúp, người thu mua ký nhận ba ví dụ trên dev.
