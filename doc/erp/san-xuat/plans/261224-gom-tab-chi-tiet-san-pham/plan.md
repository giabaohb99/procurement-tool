---
title: "Gom tab trang chi tiết mã thành thẻ gập, định mức thành bảng"
description: "Trang mã sản phẩm còn một trang gồm chín thẻ gập; thẻ Định mức là bảng các bản, bấm dòng sang trang bản"
status: completed
priority: P2
effort: "vừa (5 phase: vừa, vừa, vừa, nhỏ, vừa)"
branch: feature-product
tags: [san-xuat, san-pham, giao-dien, dinh-muc]
created: 2026-12-24
---

# Gom tab chi tiết sản phẩm và bảng định mức

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.1 | 24/12/2026 | anh Được | Đã làm | duoc-CR-897 |

Trạng thái kế hoạch: **xong**. **Bản làm khác đề xuất ở mục 1:** anh Được muốn chừa vài tab, nên trang mã có sáu tab (Thông tin, Định mức, Dùng trong sản phẩm, Tồn kho, Lịch sử mua hàng, Lịch sử thay đổi); chỉ Mã nhà cung cấp, Pháp lý, Tệp đính kèm là thẻ gập trong tab Thông tin (khai bằng `sectionOf`, không có `detailLayout: 'sections'`). Trong các phase, `FE` = `frontend-v2/src`, `SX` = `FE/modules/production`, `BE` = `backend/app/modules`.

## 1. Đề xuất

- Bỏ dải chín tab. Trang mã còn **một trang** gồm chín thẻ gập, cả chín đều vào, không thẻ nào đứng riêng.
- Chỉ **Thông tin** mở sẵn. Thẻ đóng không dựng thân nên không gọi API; tiêu đề thẻ đóng có số tóm tắt.
- Thẻ **Định mức** là bảng các bản. Bấm dòng sang trang bản có sẵn `/production/boms/:id`, không mở tại chỗ.
- `?tab=<khóa>` cũ giữ nguyên nghĩa: mở đúng thẻ rồi cuộn tới.
- Lớp CRUD chung thêm **một** kiểu bố cục mới, màn nào không khai thì không đổi.

## 2. Điều tìm thấy trong mã làm đổi thiết kế

1. Tab Định mức hôm nay **tự ghi dấu xem công thức** ngay khi mở: `product-bom-tab.tsx:31,86` tự chọn bản rồi dựng `BomDetailPanel`, gọi
   `GET /api/boms/{id}`, đường này ghi `formula_view` (`BE/bom/controller.py`, `get_bom`). Đường danh sách `GET /api/boms` không ghi. Đổi sang
   bảng là hết ghi sai, nên thẻ Định mức mở lúc nào cũng an toàn.
2. `GET /api/boms/where-used` **có ghi dấu** mỗi lượt tra (`where_used` trong cùng tệp). Đây là thẻ duy nhất còn rủi ro.
3. Nút Lưu đang **chết** khi đứng ở tab khác Thông tin: nút trỏ `form="crud-detail-form"` (`crud-detail-page.tsx:460`) còn biểu mẫu chỉ
   dựng trong tab Thông tin (`:531`). Gom một trang thì hết lỗi này.
4. Trang mã **chưa có** cảnh báo rời trang; `useUnsavedGuard` chỉ dùng ở trang sửa bản và trang mẫu thuộc tính, lại so cả `search`, dùng nguyên thì mở thẻ cũng bị hỏi.
5. Gắn tên pháp lý xong là nạp lại bản ghi (`use-legal-mutations.ts:29,47`), `useEffect` ở `crud-detail-page.tsx:140` đặt lại biểu mẫu,
   **mất chữ đang gõ**. Trên một trang việc này dễ gặp hơn hẳn, phải chặn.

## 3. Các phase

| Phase | Việc | Cỡ | Chờ | Trạng thái |
|---|---|---|---|---|
| [01](phase-01-bang-dinh-muc.md) | Thẻ Định mức thành bảng, gỡ chế độ xem trong tab | Vừa | không | xong |
| [02](phase-02-khung-the-gap-lop-crud.md) | Bố cục `sections` trong lớp CRUD chung | Vừa | không | xong |
| [03](phase-03-ap-vao-trang-san-pham.md) | Áp vào trang mã, bỏ khung lồng, cảnh báo rời trang; **bản phác** | Vừa | 01, 02, CR-895 đã commit | xong |
| [04](phase-04-so-tom-tat-the-dong.md) | API tóm tắt và số trên thẻ đóng | Nhỏ | 03 | xong |
| [05](phase-05-kiem-thu-va-tai-lieu.md) | Kiểm trên trình duyệt, tài liệu, HDSD, cẩm nang AI | Vừa | 03, 04 | xong |

01 và 02 làm song song được (không chung tệp). 01 đẩy riêng được: bảng chạy ngay trong tab hiện nay. 03 mà thiếu 04 vẫn dùng được, chỉ thiếu số.

## 4. Xong khi

- Mở trang mã với `localStorage` trống: không có lượt gọi `/api/boms`, `/where-used`, `/purchase-history`, `/product-history`,
  `/product-supplier-codes`, tệp đính kèm, kiểm pháp lý; nhật ký không thêm dòng *Xem công thức*.
- Tám khóa `?tab=` cũ đều mở đúng thẻ và cuộn tới; thiếu quyền thì thẻ không có và trang đứng ở đầu.
- Ở 1280 và 390: không cuộn ngang trang, không khung lồng khung mới, thẻ đóng xếp gọn.
- Các bài kiểm có sẵn của lớp CRUD chung xanh mà **không sửa** dòng nào.

## 5. Tương thích và quay lui

Không migration, không đổi dữ liệu, không đổi quyền. Lùi 03: bỏ `detailLayout: 'sections'` ở `product-crud.tsx` là dải tab quay lại (giữ khung
thẻ nhờ ngữ cảnh). Lùi 01: revert commit của phase. Lùi 04: gỡ nơi gọi, API mới chỉ thêm nên để lại không hại.

## 6. Câu chờ người chủ chốt (kèm đề nghị)

1. Bấm bản định mức thì sang trang bản (đề nghị), hay mở tại chỗ dưới bảng?
2. Chỉ Thông tin mở sẵn, máy nhớ các thẻ mỗi người đã mở, trừ *Dùng trong sản phẩm* (đề nghị), hay lần nào cũng gập hết?
3. Có làm số tóm tắt trên thẻ đóng (đề nghị có, cần một API nhỏ ở phase 04)?
4. Thứ tự: Thông tin, Định mức, Dùng trong sản phẩm, Tồn kho, Lịch sử mua hàng, Mã nhà cung cấp, Pháp lý, Tệp đính kèm, Lịch sử thay đổi (đề nghị)?
