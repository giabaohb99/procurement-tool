# Phase 02: bố cục thẻ gập trong lớp CRUD chung

Cỡ: **vừa**. Chờ: không. Trạng thái: chờ. Tổng quan: [plan.md](plan.md).

## Cách không ảnh hưởng màn khác

`detailLayout` đang có `'card'` (mặc định) và `'flat'`. Thêm giá trị `'sections'`; màn không khai đi đúng nhánh cũ. Các cấu hình khác có `tabs`
(như hồ sơ, chức vụ, chính sách nghỉ, loại nghỉ, phòng họp, nhà cung cấp) không đụng. `crud-detail-page.tsx` đã 561 dòng nên chỉ thêm một nhánh rẽ,
phần mới nằm ở tệp riêng.

`CrudTab` thêm hai khóa tùy chọn, bố cục cũ bỏ qua:

- `summary?: (row) => ReactNode`: chữ tóm tắt cạnh tiêu đề. Không được tự gọi API.
- `rememberOpen?: boolean` (mặc định `true`): `false` thì không nhớ trạng thái mở.

## Vì sao không dùng thẳng thành phần có sẵn

| Có sẵn trong `FE/shared/ui` | Dùng được gì |
|---|---|
| `collapsible-section.tsx` | Luôn dựng thân, chỉ ẩn: thân gọi API ngay khi đang đóng. **Không** dùng cho thẻ dữ liệu |
| `accordion.tsx` (Radix) | Hủy thân khi đóng, đúng cho thẻ dữ liệu, sai cho Thông tin: hủy ô nhập là mất luật chặn khi Lưu |
| `card-collapse.tsx` | Chỉ nút mũi tên, khóa nhớ theo tiêu đề |
| `section-open-storage.ts` | Dùng lại để nhớ trạng thái |

Hai nhu cầu ngược nhau nên viết một thẻ nhỏ `CrudSectionCard` có `keepMounted`: dữ liệu thì hủy thân khi đóng, Thông tin thì giữ và đặt `hidden`.

## Tệp

- Tạo `FE/shared/crud/crud-section-card.tsx`: `Card` + tiêu đề `<button type="button" aria-expanded aria-controls>` + `summary`.
- Tạo `FE/shared/crud/crud-detail-sections.tsx`: xếp thẻ, nối URL, cuộn.
- Tạo `FE/shared/crud/use-section-open-state.ts`, `FE/shared/crud/crud-section-context.ts` (`useInCrudSection()`), `FE/shared/utils/scroll-to-element.ts`.
- Tạo `FE/shared/crud/crud-detail-sections.test.tsx`.
- Sửa `FE/shared/crud/crud-detail-page.tsx` (một nhánh, `onInvalid`), `FE/shared/crud/types.ts`.
- Sửa `SX/components/bom-section-nav.tsx`: dùng chung hàm tìm khung cuộn vừa tách, không đổi hành vi.

## Luật trạng thái mở

1. Thông tin mở sẵn. Thẻ khác: bản nhớ của người dùng, không có thì đóng.
2. Mở thẻ ghi `?tab=<khóa>` (kiểu `replace` như nay); đóng đúng thẻ đang ghi trên URL thì xóa tham số. Mở nhiều thẻ cùng lúc được.
3. Đi tới bằng URL (vào trang, link trong trang, Lùi): mở thẻ `tab`, cuộn tới. Nghe theo `location.key` chứ không theo giá trị `tab`, để bấm nhãn
   tồn kho lần hai khi URL vẫn là `?tab=stock` vẫn cuộn. Lần bấm tiêu đề thẻ đánh dấu bằng `ref` để **không** tự cuộn dưới tay người dùng.
4. `rememberOpen: false`: chỉ mở khi bấm hoặc khi URL trỏ tới; không đọc, không ghi bản nhớ.
5. Khóa lạ hoặc thẻ bị ẩn vì quyền: bỏ qua, trang ở đầu (cùng tinh thần `resolve-tab-key.ts`).
6. **Không nạp trước** khi rê chuột lên tiêu đề; bố cục này bỏ qua `prefetch`.

Đóng thẻ là hủy thân, có hai lợi: truy vấn bị làm mới không chạy lại khi đang đóng (thẻ Dùng trong sản phẩm không ghi dấu ngầm), và giống hệt cách
tab ẩn đang chạy nên không sinh hành vi mới. Bản nháp trong thẻ dùng `useCrudTabDraft` như cũ.

## Bước làm

1. Tách hàm tìm khung cuộn và cuộn có trừ thanh dính. Cuộn đúng khung `main`, **không** dùng `scrollIntoView` (lý do ghi sẵn ở
   `bom-section-nav.tsx`, hàm `jump`).
2. Đích trôi khi thẻ phía trên nạp xong dữ liệu: căn lại bằng `ResizeObserver` tối đa 2 giây, dừng ngay khi người dùng lăn chuột, chạm hay gõ phím.
3. Dựng thẻ và danh sách thẻ; lọc quyền dùng lại `visibleTabs` (`crud-detail-page.tsx:103`), không viết luật thứ hai.
4. Thông tin nhận nguyên `infoPanel` (`:299`), thẻ bọc đã có khung nên bản `sections` bỏ `Card` trong biểu mẫu.
5. `onInvalid`: mở Thông tin, cuộn tới ô sai đầu tiên. Nhóm *Thông tin thêm* đã tự mở khi có ô sai (`forceOpen` ở `crud-form-fields.tsx`).
6. Thẻ dữ liệu nằm **ngoài** `<form>`, nên Enter hay nút của bảng con không gửi biểu mẫu cha.
7. Trang Thêm mới không có thẻ, giữ nguyên nhánh cũ.

## Bài kiểm

- Thẻ đóng không gọi `render`; đóng rồi thì thân bị gỡ; đóng Thông tin thì ô nhập và chữ đang gõ vẫn còn.
- `?tab=a` mở và cuộn; bấm tiêu đề không cuộn; link cùng URL lần hai vẫn cuộn; Lùi về vẫn mở thẻ.
- Thẻ thiếu quyền: không hiện, `render` không chạy. `rememberOpen: false` không đọc `localStorage`.
- Ô bắt buộc trống trong khi Thông tin đóng, bấm Lưu: thẻ mở, thấy câu lỗi, không gửi lệnh nào.
- Enter trong ô của thẻ con, bấm tiêu đề thẻ: không gửi biểu mẫu.
- Toàn bộ `crud-detail-*.test.tsx` cũ xanh, **không sửa**.

## Xong khi

`typecheck`, `lint` 0 lỗi; `vitest run src/shared/crud src/shared/ui src/modules/production` xanh; chưa màn nào đổi giao diện.

## Rủi ro

| Rủi ro | Mức | Giảm |
|---|---|---|
| Sửa tệp dùng chung làm lệch màn khác | khả năng thấp, tác động cao | Nhánh rẽ sớm, bài cũ không sửa, mở tay trang Nhà cung cấp và Loại nghỉ |
| Cuộn lệch vì nội dung nạp dần | vừa | Bước 2; kiểm cả Safari |
| Hai thẻ cùng dùng một tham số URL | thấp | Hiện các bảng trong trang giữ trang, lọc bằng state; ghi luật này ở chú thích `CrudTab` |

Quyền: ẩn thẻ chỉ là giao diện, máy chủ vẫn gác từng API như cũ.
