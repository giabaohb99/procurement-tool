---
title: "Pháp lý sản phẩm: nói rõ khi một mã có nhiều hồ sơ"
description: "Thẻ Pháp lý của mã cho biết máy dựa vào hồ sơ nào và còn hồ sơ nào hết hạn; không đổi mô hình dữ liệu."
status: pending
priority: P2
effort: "viết mã khoảng 3 phút (agent làm), chưa tính thời gian chạy bài kiểm và rà mã"
branch: feature-product
tags: [san-xuat, san-pham, phap-ly]
created: 2026-12-24
---

# Pháp lý sản phẩm: nói rõ khi một mã có nhiều hồ sơ

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 1.0 | 24/12/2026 | anh Được (NSU231) | Nháp, chờ duyệt | chưa cấp số |

Trạng thái kế hoạch: **chưa làm, chờ anh Được chốt mục 5**. Hiện trạng và ví dụ: [nghien-cuu.md](nghien-cuu.md).

## 1. Hướng chọn

Giữ nguyên: một mã một tên pháp lý, một tên nhiều hồ sơ, máy lấy hồ sơ tốt nhất, chỉ cảnh báo. Chỉ sửa để màn **nói ra** điều máy đang làm.

| Làm | Không làm, vì sao |
|---|---|
| Ghi rõ nhãn dựa vào hồ sơ số mấy | Bảng nối mã với nhiều tên: chưa thấy thành phẩm nào cần |
| Báo khi còn hồ sơ đang kinh doanh đã hoặc sắp hết hạn | Ô quốc gia: chưa có dữ liệu hay yêu cầu |
| Mỗi dòng hồ sơ hiện bên nhận thuê tên, phạm vi, giấy nào hỏng | Đổi luật chọn hồ sơ, chặn lên đơn: trái quyết định đã chốt |
| Dòng tóm tắt cho lúc thẻ đóng | Migration, đổi quyền: không cần |

## 2. Các phase

| Phase | Việc | Ai làm | Chờ gì | Trạng thái |
|---|---|---|---|---|
| [01](phase-01-noi-ro-ho-so.md) | Một trường API và nội dung thẻ Pháp lý | Lập trình | Mục 5 được chốt | chưa làm |
| 02, không lập trình | Khai phạm vi cho 58 tên có nhiều hồ sơ (số local), bắt đầu từ tên có hồ sơ đang kinh doanh hết hạn; gắn tên cho 412 mã bao bì có chữ khớp danh mục | Phòng Pháp lý, trên màn đang có | Không chờ gì | chưa giao |

Phase 02 làm ở trang tên pháp lý: *Sửa phạm vi* trong từng hồ sơ, *Gắn thêm mã* ở tab Mã đang gắn. Trước khi làm phải đếm lại trên bản đang dùng thật.

## 3. Luồng dữ liệu

Mã → `POST /api/legal-checks` → nhãn, từng hồ sơ, **id hồ sơ được chọn (mới)** → dòng tóm tắt và thẻ. Khi thẻ mở, `GET /api/legal-names/{id}` (đã có) cấp thêm
bên và phạm vi. Hai đường cùng gác `legal_name.read`; không ghi dữ liệu.

## 4. Rủi ro, tương thích, lùi

| Rủi ro | Khả năng x ảnh hưởng | Giảm thiểu |
|---|---|---|
| Đụng tệp với kế hoạch gom tab thành thẻ (`261224-gom-tab-chi-tiet-san-pham`) | Cao x Vừa | Kế hoạch này giữ các tệp `product-legal-*`; kế hoạch kia giữ khung thẻ, chỉ gọi `ProductLegalSummary` |
| Cây đang có sửa đổi chưa commit của người khác ở bài HDSD và `api.md` | Cao x Vừa | Chờ họ commit rồi mới sửa hai tệp đó |
| Giao diện tự tính hồ sơ được chọn, lệch máy chủ | Vừa x Cao | Máy chủ trả id, giao diện không tính lại |
| Báo quá nhiều vì hồ sơ đã ngưng kinh doanh | Cao x Vừa | Chỉ đếm hồ sơ đang kinh doanh, giống màn Giấy sắp hết hạn |

Trường API chỉ thêm, nơi gọi cũ không ảnh hưởng. Lùi bằng cách hoàn commit; không có migration.

## 5. Câu cần anh Được chốt

1. Mã có một hồ sơ còn hạn và một hồ sơ hết hạn: vẫn hiện *Còn hạn*? **Đề nghị:** vẫn *Còn hạn*, kèm dòng *1 hồ sơ khác cần xem*.
2. Có thành phẩm nào phải mang hai tên pháp lý cùng lúc không? **Đề nghị:** không, khác tên thì khác mã; ruột dùng chung thì không gắn tên.
3. Hồ sơ *ngưng kinh doanh* mà giấy còn hạn có được tính là *Còn hạn* không (694 mã ở local)? **Đề nghị:** vẫn tính như đã chốt, nhưng ghi rõ *ngưng kinh doanh* cạnh số hồ sơ.

## 6. Xong khi

Mở mã có từ hai hồ sơ, người không rành hệ thống chỉ ra được nhãn dựa vào hồ sơ nào và hồ sơ nào cần xử lý; đủ các ca kiểm ở phase 01; không đường nào chặn vì pháp lý.
