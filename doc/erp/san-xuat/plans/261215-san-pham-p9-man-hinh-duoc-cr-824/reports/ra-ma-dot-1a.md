# Rà mã độc lập duoc-CR-824 đợt 1a (chưa commit, nhánh feature-product)

Người rà: code-reviewer, 15/12/2026. Không sửa mã, không commit. Chỉ đọc DB; không chạy MySQL ghi.

## Kết quả chạy

| Cổng | Kết quả |
|---|---|
| pytest (tệp *cr824*, B07 + phạm vi, cr358, cr538, P3 đến P6, CR-818, CR-821, CR-823; đã chạy `-q -q` nên không có dòng tổng) | exit 0, không đỏ |
| ruff `app/modules/bom`, `app/modules/legal_name` | sạch |
| `tsc --noEmit` (host) | chỉ lỗi cũ `packaging-bom-import-button.tsx(43)` |
| eslint tệp sửa | sạch |
| vitest production, shared/crud, data-table, app, core/authorization, shared/constants | 119 tệp, 998 xanh, 1 expected fail |

Ghi chú: bài kiểm BE-2 chạy SQLite, nơi khóa tên (`named_lock`) bị bỏ qua. Ca "hai phiên cùng sửa" trong bài là tuần tự, chưa chứng minh được thứ tự khóa rồi mới so chữ ký trên MySQL. Đọc mã thì thứ tự đúng (khóa tên, `lock_row` bản, `lock_rows` dòng rồi mới so), nhưng chưa có bằng chứng MySQL.

## CHẶN (sửa trước khi commit)

**C1. Giờ trong câu 409 là giờ UTC, lệch 7 giờ.** `backend/app/modules/bom/lines_signature.py:37`: `edited_at.strftime("%H:%M %d/%m")` in thẳng cột `updated_at`. DB và container chạy UTC (đã kiểm: `now() == utc_timestamp()` trên DB local). Giao diện thì coi chuỗi trần là UTC rồi đổi sang giờ máy (`format-date.ts:107-113`), nên dòng *Sửa lần cuối* ở panel đúng còn câu 409 sai 7 giờ, hai chỗ ngay trên cùng màn lệch nhau. Sửa: `(edited_at + VN_OFFSET)` (`app.core.export_xlsx.VN_OFFSET`, cùng cách `core/vn_time.py`), thêm bài kiểm đặt `updated_at = datetime(2026,12,15,2,30)` rồi mong câu có `09:30 15/12`. Bài kiểm hiện tại chỉ so `"sửa lúc" in msg`, không bắt được lỗi này (SQLite cũng UTC nên không có "xanh giả" theo hướng ngược lại, nhưng cũng không ai kiểm giờ).

## NÊN SỬA

**N1. Mục Tổng quan hiện cho người chỉ có `bom.read` hoặc `legal_name.read` nhưng trang báo thiếu quyền.** `routes.tsx` thêm `'bom', 'legal_name'` vào `entities` của Tổng quan, còn `production-dashboard-page.tsx:46` tính `canAny` chỉ trên 5 entity cũ, nhánh `!canAny` hiện "Bạn không có quyền xem danh mục nào của phân hệ Sản xuất". `routes.test.ts` chỉ kiểm nhãn menu, không kiểm trang. Sửa: thêm `can('bom','read') || can('legal_name','read')` vào `canAny` (các thẻ KPI đã tự ẩn theo quyền, đọc `?? 0`), hoặc bỏ hai khóa khỏi `entities`.

**N2. `parseDecimalInput` giữ số 0 đầu.** Đã chạy thử: `"007"` ra `{value:'007'}`; `decimalEquals('007','7')` ra `false`. `trimZeros` chỉ bỏ số 0 cuối phần lẻ. Hệ quả: "có đổi theo giá trị chuẩn hóa" (quyết 7) báo đổi khi người gõ `05` rồi về `5`; chuỗi `"007"` còn đi nguyên lên máy chủ. Sửa: bỏ số 0 đầu phần nguyên (`replace(/^0+(?=\d)/,'')`) trong `trimZeros` hoặc trong `parseDecimalInput`, thêm ca vào `decimal-text.test.ts`.

**N3. Dấu chấm kiểu hàng nghìn bị đọc thầm thành thập phân.** `"1.000"` ra `'1'` (lượng 1, người Việt dán từ Excel vi-VN hiểu là 1000), sai gấp 1000 lần mà không báo. `"1.234,5"` thì báo lỗi đúng. Vì `0.125` là lượng hợp lệ nên không thể cấm; đề nghị hiện dòng nhắc nhẹ dưới ô khi chuỗi dạng `^\d{1,3}\.\d{3}$` và phần nguyên >= 1 ("Đang hiểu là 1, dấu chấm là thập phân"). Mức: nên sửa hoặc ghi vào nợ 1b nếu anh Được chốt không làm.

**N4. Mốc 06: khung bảo vệ chỉ có hiệu lực khi giao diện LUÔN gửi chữ ký.** `bom-api.ts` `saveLines`: `expectedSignature ? {expected_signature} : {}` nên thiếu chữ ký (cache cũ, máy chủ cũ) lưu im lặng không kiểm, đúng là hành vi tương thích ngược nhưng ở 1b sẽ thành lỗ lost-update ngầm. Ở 1b: bản đã tải mà `lines_signature` rỗng thì chặn nút Lưu hoặc báo, không lưu mù; sau mỗi lần lưu thành công ghi lại chi tiết trả về vào cache (`setQueryData`), vì `useBom` có `staleTime` 5 phút nên chữ ký trong cache cũ có thể làm người dùng tự 409 chính mình. Ghi vào phase-02 để khỏi sót.

**N5. Hai nơi khai tiền tố 409 không có bài kiểm giữ khớp.** `STALE_MESSAGE_PREFIX` (py) và `STALE_DRAFT_PREFIX` (ts): bài ts so với chính hằng ts, bài py so với chính hằng py. Sửa câu ở một bên là hộp *Nháp đã bị sửa* chết im lặng, giao diện rơi về toast lỗi chung. Thêm một bài canh (vitest đọc `backend/app/modules/bom/lines_signature.py` bằng `fs` rồi so chuỗi, hoặc bài py đọc tệp ts qua mount `/repo`).

**N6. Quyết định nghiệp vụ cần chủ dự án xác nhận, không phải lỗi mã: danh sách *Sản phẩm và Vật tư* nay hiện đủ 6 loại mã cho MỌI người có `product.read`.** Đã đối chiếu `product/controller.py`: danh sách chỉ gác `product.read`, `item_role` là PUBLIC ở `scoping.py` (dòng 122); mặc định lọc 0,1,2 là tiện ích Thu mua (CR-809), không phải rào quyền. Người Thu mua vốn đã tự gõ `item_role=4` vào API được, nên đợt này không mở thêm lỗ API; nhưng giao diện nay bày 5.390 thành phẩm cho cả người chỉ làm Thu mua. Dữ liệu công thức vẫn gác `bom.read` (tab Định mức, trang bản). Ca 06-P1 (mfg_bom_viewer) có kiểm; nên thêm ca người chỉ có `product.read`: thấy mã, không thấy tab Định mức. Ngoài ra BE-7 (xuất Excel ghim 0,1,2) hẹp hơn màn hình đến đợt 3; nếu màn có nút Xuất thì chênh số dòng, cần ghi rõ.

## GỢI Ý

- `serializer.py` `updated_by_name` (họ tên nhân sự) trả cho mọi người có `bom.read`, cả qua `card_service` (kênh trợ lý/MCP) và `print_export_service`. Không lộ dữ liệu mật nhưng là tên người; nếu muốn chặt hơn chỉ trả khi có `bom.write`. `lines_signature` băm một chiều, không lộ giá trị.
- Câu 409 nêu `bom.updated_by`; cột này cũng đổi khi sửa đầu phiếu / chuyển trạng thái, nên có ca báo tên người sửa đầu phiếu thay vì người sửa dòng. Chấp nhận được, nên ghi một dòng vào `api.md`.
- `normalizeDecimalDetailed` làm tròn qua `Number.toFixed` (`'0.0000005'` ra `'0'`, máy chủ làm tròn half-up ra `0.000001`); chỉ xảy ra với giá trị có nhiều lẻ hơn cột, đã gắn cờ `rounded`, chấp nhận.
- `DecimalTextInput`: dòng lỗi chưa có `role="alert"` / `aria-describedby`; chưa có `maxLength` (phần nguyên không trần, máy chủ vẫn chặn bằng 400 vì `MAX_QTY`).
- `routes.tsx`: mục ẩn `Định mức` dùng cùng `path` với `matchPaths: [boms]` của mục Sản phẩm; đợt 2 đổi mục thành hiện sẽ sáng hai mục một lúc, nhớ gỡ `matchPaths`.
- `bom-detail-page.tsx` mũi tên về `product-detail` không kiểm `product.read`; người chỉ có `bom.read` bấm vào gặp trang bị chặn. Nhẹ.
- Dòng *Thay cho: bản trước* link không nêu mã bản; BE-10 chưa trả `replaces_bom_code`.
- Untracked nằm ngoài CR này, cần để ý khi `git add` đúng tệp: `frontend-v2/plans/tmp-backup/`, `plans/reports/*.png`, `frontend-v2/.claude/agent-memory/`, `backend/CLAUDE.md`, `packaging-bom-import-button.tsx` (nguồn lỗi tsc cũ). Chưa ghi mục `nhat-ky-task.md` (luật CLAUDE.md); làm ở bước chốt.

## Trả lời theo từng điểm trọng tâm

1. **fixedListParams**: đúng. `{...fixedListParams, ...queryParams}` rồi ô lọc nhanh ghi đè; khóa trần đi qua `apply_product_list_filters` (AND ngoài nhóm toán tử), còn `conjunction=or` chỉ nối các điều kiện `__op` (`filter_operators.py:157`), nên không bung ra cả bảng; `apply_filters` bỏ qua `0,1,2,3,4,5` vì không phải số nguyên. Tùy chọn, không khai thì spread `undefined`, các màn CRUD khác không đổi. Giá trị đa trị đi qua `read_multi_param`. Hiệu năng: có chỉ mục `ix_tab_product_role_active_code`, trang 20 dòng; không thấy lo. Bài `crud-list-fixed-params.test.tsx` phủ ba ca.
2. **BE-2**: chữ ký ổn định (xếp `(line_no,id)`, `Decimal` về dạng `normalize` rồi `'f'`, 13 trường `VALUE_FIELDS`, không qua collation vì băm ở Python; `None` và `''` là hai giá trị nhưng cả hai lần đọc đều từ DB nên nhất quán). So sau khi khóa, `expected_signature` rỗng thì không kiểm, lưu y nguyên thì rollback không đổi chữ ký, `updated_at` đã tường minh. Lỗi duy nhất là múi giờ (C1). Chi phí chữ ký: tính trên bộ dòng đã nạp, tối đa 200 dòng, không thêm truy vấn (hai `db.get` cho tên người sửa, cố định).
3. **BE-9/BE-10**: chỉ thêm khóa (bài hợp đồng giữ khóa cũ, gửi lại thân có tên vẫn nhận), bốn truy vấn gom, bài đếm truy vấn so hai bản kích thước khác nhau. `product`, `supplier`, `brand` là PUBLIC nên tên không thêm lộ. `same_as_product_*` và `component_bom_code` nằm trong gói chi tiết chỉ người có `bom.read` gọi được; không có lộ mã/tên công thức cho người thiếu `bom.read`.
4. **DecimalTextInput**: xem N2, N3 và mục gợi ý; không qua `Number` cho chuỗi gõ tay, trống là `null` khác `'0'`, `,` và `.` đều nhận, âm / `e` / ký tự lạ bị từ chối.
5. **Trang bản**: route, mục ẩn gác `bom.read`, `routes.test` gõ thẳng URL, đo thời lượng CR-818 dùng chung `BomDetailPanel` đều đúng; vướng N1.
6. **Màn Sản phẩm và Vật tư**: xem N6.
7. **Quy ước**: kebab-case, không emoji, không ngoặc kép góc, tệp mới dưới 200 dòng; `statuses.ts` không viết tay; `expected_signature` có `max_length=64`. `crud-list-page.tsx` (452) và `product-crud.tsx` (277) quá 200 từ trước, không do đợt này.
8. **Xanh giả**: SQLite không có khóa tên và không có múi giờ khác UTC, nên (a) thứ tự khóa và hai phiên thật chưa được chứng minh, (b) lỗi C1 lọt.
9. **Tệp tạm**: không có tệp `/tmp` trong repo (script thử của người rà đã xóa).
10. **Việc để lại**: `types/legal`, `api/legal`, `createBom`, `allLegal` hoãn sang 1b/1c khớp phase-01 đã ghi `[~]`; không gây nợ, trừ N4 cần ghi vào phase-02.

## Câu hỏi còn mở

- Anh Được có chốt thành phẩm hiện cho mọi người có `product.read` (N6)?
- N3: làm nhắc nhẹ hay chấp nhận cách đọc dấu chấm là thập phân?
