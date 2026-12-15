# Rà mã độc lập duoc-CR-824 đợt 1b (biểu mẫu sửa bản định mức)

Phạm vi: `frontend-v2/src/modules/production` (bom-draft, bom-save, bom-editor, picker, tab Định mức, trang bản), đối chiếu `backend/app/modules/bom/`. Chưa commit, chỉ đọc.

## Kết quả chạy

| Lệnh | Kết quả |
|---|---|
| `tsc --noEmit` | 1 lỗi cũ: `packaging-bom-import-button.tsx(43)` (`packaging_cost`), không thuộc 1b |
| `eslint .` | 0 lỗi, 30 cảnh báo. Cảnh báo ở thư mục `production`: **0**. Cả 30 nằm ở tệp không bị đụng trong cây làm việc và giống hệt `origin/feature-product` (procurement `category-assignee-*`, `survey-*-detail-page`, `*-items-table`, hr, document, finance, app). Mức 23 lên 30 đến từ merge `7bde06e73` (erp-v2), KHÔNG do 1b. Không cần sửa gì ở 1b |
| vitest 6 thư mục theo yêu cầu | 127 tệp, 1072 xanh, 1 expected fail |
| pytest `test_san_pham_p9_khoa_lac_quan_cr824.py` | 8 passed |
| Dấu `«»`, emoji, `any`, `eslint-disable`, `console` trong tệp 1b | không có |

Không thấy tệp tạm hay dữ liệu thật do 1b để lại (`frontend-v2/plans/tmp-backup/` là của việc khác).

## CHẶN (nên sửa trước khi commit)

### B1. Ô số sai chữ thì giá trị cũ vẫn được lưu, không báo ở nút Lưu
`components/decimal-text-input.tsx:48-58` và `hooks/use-bom-editor.ts:101-112`. Khi gõ/dán chuỗi sai (`abc`, `1e30`, `1,1234567` quá 6 số lẻ, `1,2,3`), `handleChange` chỉ `setError` và KHÔNG gọi `onChange`, nên bản nháp giữ giá trị hợp lệ trước đó. `validateBomDraft` không biết ô đang sai.

Hệ quả cụ thể: sửa một ô khác (nên `dirty`), một ô lượng đang hiện `1,1234567` đỏ, bấm Lưu thì máy chủ nhận `1.123456` (hoặc số cũ) và toast "Đã lưu"; ô vẫn hiện chữ sai. Sau lưu, `draft.lines` bị thay bằng dòng của máy chủ nhưng chữ nội bộ của ô (`text`) giữ nguyên vì `value === seen`, nên màn hình và dữ liệu thật lệch nhau tiếp.

Test `bom-editor.test.tsx` "rejects 1e30..." chỉ chứng minh không gửi khi KHÔNG có thay đổi nào khác (khi đó `submit` ra `nothing`); ca "ô sai + một thay đổi khác" chưa có. Test xanh giả.

Cách sửa: thêm prop `onInvalid(uid/field, boolean)` hoặc đẩy trạng thái sai lên `useBomEditor` (Set `invalidCells`), `submit` chặn với câu "Dòng N: ô Lượng đang nhập sai" và tô dòng; hoặc đơn giản hơn, khi `blur` mà còn sai thì trả ô về giá trị của cha. Thêm test: gõ `1,1234567` vào ô A, đổi ô B, bấm Lưu, kỳ vọng không gọi PUT.

### B2. Chọn lại đúng mã đang chọn trong ô tìm sẽ XÓA mã thành phần
`components/bom-component-picker.tsx:31-37` + `shared/ui/search-select.tsx:134-138`. `SearchSelect.pick` luôn gọi `onChange(optionValue)` kể cả khi đó là giá trị hiện tại. Picker chèn giá trị hiện tại vào `options` bằng `unshift` (không có trong `products`), rồi `onPick(next === '' ? null : products.find(...) ?? null)`: `find` trượt thì ra `null`, `patchForPickedProduct(null)` xóa `component_id`, mã, tên, và ghim bản. Mở danh sách (chưa gõ gì, `products` rỗng) rồi bấm vào dòng đang được đánh dấu là mất mã. Cùng lỗi ở ô *Mã cùng ruột* (`bom-line-cell.tsx` case `same_as`, mất `same_as_product_id`).

Cách sửa: trong `onChange`, nếu `next === String(value)` thì bỏ qua (`return`); chỉ `null` khi `next === ''`. Thêm test bấm lại giá trị hiện tại.

## NÊN SỬA

### N1. Sau lưu, chữ gõ trong lúc lưu bị ghi đè
`use-bom-editor.ts:135-143`: nhánh `saved` đặt `draft.lines = lines của máy chủ` thay vì hòa với `s.draft` hiện tại. Ô bị `disabled` lúc `saving` nên cửa sổ hẹp, nhưng giữa hai lượt PATCH và PUT `saving` chớp về `false` (hai mutation riêng, `isPending` của từng cái), và `startTransition` làm `disabled` đến trễ vài khung hình. Gõ ở khoảng đó thì mất lặng lẽ. Cách sửa: dùng một cờ `saving` do `useBomSave` giữ bằng state (đặt true trước PATCH, false sau PUT), và/hoặc chỉ ghi đè dòng khi `s.draft.lines === current.draft.lines` (so tham chiếu mảng lúc gửi), không thì chỉ nâng `base` rồi để `dirty` báo còn thay đổi.

### N2. `refetch()` lỗi vẫn trả dữ liệu cũ, sinh vòng 409
`pages/bom-detail-page.tsx:36,41-46`: `(await refetch()).data` trả dữ liệu cache cũ khi mạng lỗi (TanStack v5 giữ `data`). `reopen` (nút *Mở lại bản mới*) và `startEdit` khi đó khởi lại state từ chữ ký CŨ rồi lưu tiếp lại ra 409, hỏi lại, vòng lặp, và người dùng tin là đã mở bản mới. Cách sửa: `const r = await refetch(); if (r.isError || r.isRefetchError) return undefined/ném` và hiện toast lỗi. `reopen` chỉ `setState` khi có dữ liệu mới thật.

### N3. Chế độ sửa bỏ đo thời lượng xem công thức và dòng thông báo (CR-818)
`hooks/use-formula-view-timing.ts` và `FormulaViewNotice` chỉ nằm trong `Body` của `BomDetailPanel`; `BomEditor` thay thế `Body` nên khi sửa, bảng dòng với lượng nguyên liệu hiện ra mà không đo thời lượng và không có dòng báo "đang đo". Lượt `GET` vẫn ghi dấu xem (đúng), nhưng thời gian ngồi nhìn công thức ở chế độ sửa không được tính, trái ý "dấu và thời lượng CR-818 vẫn áp". Cách sửa: gọi `useFormulaViewTiming(bom.id, hasFormulaLines(bom.lines))` trong `BomEditor` và hiện `FormulaViewNotice` khi trả `true` (hook phụ thuộc `bomId`, không mở phiên thứ hai khi vào/ra sửa nếu đổi sang giữ ở cấp trang; cần kiểm lại khi tách).

### N4. `editing` không reset khi `:id` đổi, có thể mở biểu mẫu sửa trên bản hiệu lực
`pages/bom-detail-page.tsx:27-28,76`: `editing` và `autoStarted` sống theo thành phần trang; đổi `bomId` (nút Quay lại/Tiến của trình duyệt, liên kết "Thay cho bản trước" nếu đi qua history) mà trang không remount thì `editing` còn `true`, `BomEditor` dựng cho bản mới dù là bản hiệu lực, hết hiệu lực (`isBomEditable` chỉ được kiểm ở `startEdit`). Máy chủ vẫn chặn (400) nên không mất dữ liệu, nhưng giao diện lừa người dùng. Cách sửa: `useEffect(() => { setEditing(false); autoStarted.current = false }, [bomId])` hoặc `key={bomId}` ở nơi dựng trang, và điều kiện `editing && isBomEditable(bom)`.

### N5. Ô chọn đầu phiếu không chèn giá trị hiện tại vào danh sách
`bom-header-form.tsx` + `hooks/use-bom-ref-options.ts`: `processors` lấy `limit: 50` không có tìm kiếm; `units` 500; `companies` 200. Nơi làm thứ 51 trở đi hoặc đơn vị đã ngưng (`is_active: true`) không có trong `options`, nên `SearchSelect` hiện số id thô (`selectedLabel = selectedOption?.label ?? value`) và người dùng không chọn lại được. Picker dòng đã làm đúng (chèn `currentLabel`); đầu phiếu và ô *Đơn vị* của dòng (`bom-line-cell.tsx` case `unit`, có sẵn `unit_name` từ máy chủ) chưa. Cách sửa: chèn `{ value: id, label: bom.processor_name / unit_name }` khi thiếu.

### N6. Đầu phiếu: ghi chú chưa trim nên bẩn vĩnh viễn sau lưu
`use-bom-editor.ts:135-143` giữ `draft.header` còn `base.header` lấy từ máy chủ (đã `strip()` ở `_normalize`). Gõ ghi chú có dấu cách cuối rồi lưu: `diffHeader` thấy `note` khác, `dirty` còn `true`, rời trang bị hỏi, Lưu lại ra "Không có thay đổi" nhưng cờ vẫn bẩn. Cách sửa: sau `saved` đặt `draft.header = headerFromBom(outcome.header)` khi người dùng chưa gõ thêm (hoặc so `note.trim()` trong `diffHeader`).

### N7. Phase-02 mục 17 đánh `[x]` nhưng chưa có
Trong chế độ sửa không có nút *Lên hiệu lực* nên "khóa khi bẩn" đúng ngầm (không có nút), nhưng dòng `- [x] ... khóa Lên hiệu lực khi bẩn` ở `phase-02-bieu-mau-dinh-muc.md:147` ghi quá. Đổi thành "không áp dụng vì chế độ sửa không có nút này; ở chế độ xem bản không bẩn" hoặc làm thật nếu kế hoạch muốn nút ngay trong chế độ sửa (xem Q8).

### N8. Hiệu năng mở trang 200 dòng (3,4 đến 3,9 giây bản dev)
Nguyên nhân thấy trong mã, không phải N lần gọi API (đã sửa, ô ghim lười): mỗi dòng dựng đồng thời 3 `Select` Radix (`role`, `basis`, `supplied`), 3 `SearchSelect` (`component`, `unit`, `pin`) cộng `same_as` (ở dòng vai 8), 3 `DecimalTextInput`, 2 `Input`, và mỗi picker thành phần gọi `useBomComponentSearch` (`useDebouncedValue` + `useQuery`) nên 200 dòng là 200 đến 400 hook truy vấn nằm không. `RowActions` (4 nút) cũng dựng lại mỗi phím vì `props` mới mỗi lần vẽ.
Rẻ nhất, theo thứ tự:
1. Đo bản `vite build` + `preview`: dev + StrictMode vẽ hai lần và React dev chậm 3 đến 10 lần; có thể đã dưới 1 giây, khi đó đóng việc.
2. Ô nặng dựng lười như ô ghim đã làm: hiện nhãn tĩnh (nút) cho `role`/`basis`/`supplied`/`component`/`unit`/`same_as`, chỉ dựng `Select`/`SearchSelect` thật khi `onPointerEnter`/`onFocus`/`onClick` lần đầu (một hook `useActivateOnce`). Giảm hơn 70% cây Radix.
3. `useDeferredValue(lines)` hoặc dựng 40 dòng đầu rồi phần còn lại ở khung kế để trang tương tác ngay.
4. `React.memo` cho `RowActions` với `onMove/onRemove/onOpen` bọc `useCallback`.
Số 34 đến 40 ms/phím (trần 33 ms) gần đạt; mục 2 cũng giúp cả phím.

## GỢI Ý

- G1. `bom-draft-validation.ts:68` dùng số `2` cứng cho "Bản thuế"; đổi sang `BOM_PURPOSE_CODE.TAX` (luật nhãn trạng thái không viết tay).
- G2. `decimal-text.ts` `normalizeDecimalDetailed().rounded` không có nơi nào dùng (comment nói "nơi gọi hiện cảnh báo"). Bỏ, hoặc dùng thật.
- G3. `PackInput` (`bom-header-form.tsx:36-43`) tự về `0` khi xóa hết rồi gõ `5` ra `05` hiển thị lại `5`; xóa ô không được trống. Chấp nhận được, nên cho phép trống tạm thời.
- G4. `addLine` (`use-bom-editor.ts:68-72`) chỉ đếm dòng không trống, thêm vô hạn dòng trống, im lặng bỏ lúc lưu. Giới hạn tổng dòng hiển thị (ví dụ 250).
- G5. Header trong lúc `saving` đổi `scopeLocked` ra `ReadOnlyValue` (`bom-header-form.tsx:59`) làm hộp chọn đổi hình và hiện tên CŨ của nơi làm; nên chỉ `disabled`, không đổi kiểu.
- G6. Xóa nháp trong tab (`bom-edit-actions.tsx:46-55`): `remove` gọi `removeQueries(bom(id))` khi panel còn gắn, trước khi danh sách cập nhật, có thể ra một lượt `GET /api/boms/{id}` 404 và dòng "Không tải được bản" chớp. Đổi thứ tự: `navigate` trước, `removeQueries` sau, hoặc `cancelQueries`.
- G7. Picker tìm mã (`use-bom-component-search.ts`) chỉ gác theo `bom.write`, mã/tên lấy từ `/api/products` (gác `product.read`, có `apply_scope`). Không lộ thêm so với danh sách sản phẩm; người thiếu `product.read` chỉ thấy "Không tìm được, thử lại". Nên tắt `enabled` và hiện "Không đủ quyền" khi `!can('product','read')`.
- G8. `change-log.md` dòng 824 lặp câu "Kế hoạch ... ở `doc/erp/...`" hai lần (phần cũ của 1a); gọn lại.

## Trả lời theo từng trọng tâm

1. **Mất/sai dữ liệu.** PUT cả bộ dòng: payload dựng từ `draft.lines` đầy đủ (không có cắt, lọc, ảo hóa; `LinesTable` vẽ mọi hàng, cột ẩn vẫn nằm trong dữ liệu), `line_no` = vị trí, đúng 14 khóa, `component_text` rỗng khi có mã, `component_bom_id` null khi không mã. Dòng nháp trống bị bỏ có chủ đích; dòng cũ bị xóa trắng hết ô cũng bị coi là trống và bị XÓA khi lưu (ghi rõ bằng `dirty`, nhưng nên xác nhận khi có `id` thật bị xóa ngầm). Thập phân là chuỗi chuẩn, không qua `Number`; số mũ, âm, NaN bị chặn ở ô (và gặp B1). 1e-07 từ máy chủ không xảy ra vì cột 6 số lẻ. Số lớn trên 15 chữ số có nghĩa bị float làm tròn ở đường đọc (đã ghi nhận trong comment, chấp nhận). Đua gõ và Lưu: bản thật nằm ở `latest` nên Lưu gửi đủ phím vừa gõ (tốt, trừ B1). Chữ ký: nút Lưu tắt khi thiếu; sau lưu đặt chữ ký mới; header PATCH không làm mất chữ ký dòng. Lưu hai bước: PATCH xong PUT lỗi để lại đầu phiếu đã lưu, dòng chưa; mốc gốc đầu phiếu đã nâng nên thử lại không PATCH lại (có test). Mất mạng sau khi máy chủ đã commit: lần Lưu kế ra 409 nêu chính mình, chọn *Mở lại* thì về đúng bản đã lưu, không mất dữ liệu; vòng lặp chỉ xảy ra khi N2. Hai phiên: chữ ký bảo vệ đúng, và PATCH đầu phiếu theo luật "người sau thắng từng ô" (quyết 17).
2. **Quyền.** `getBomEditActions`: sửa cần `bom.write` (nháp, chờ duyệt), lập bản sửa cần `bom.create` (hiệu lực), xóa cần `bom.delete` (chỉ nháp); trang chỉ vào chế độ sửa khi `canWrite`; hook danh mục gác theo từng quyền (units, companies, processors) và không gọi khi thiếu. Máy chủ không che cột theo quyền ở chi tiết bản (`serializer.py`), nên không có nguy cơ ghi đè giá trị bị che bằng rỗng. Dấu xem công thức giữ ở `GET` nhưng mất đo thời lượng (N3). Bản hiệu lực không có đường sửa (đúng).
3. **Bẫy biểu mẫu.** Không có `<form>`, mọi nút `type="button"`, Enter bị chặn ở mọi ô con; bấm đúp bằng `useRef` (Lưu) và `useSingleFlight` (Lập bản, Lập bản sửa, Xóa). `useUnsavedGuard`: cleanup `beforeunload` đúng, `useBlocker` dùng router dữ liệu (`createBrowserRouter` có ở `app-router.tsx`), `alive` chống hộp hỏi chồng; không ghi đè điều hướng khác. Lỗi máy chủ hiện nguyên văn qua `extractErrorMessage`.
4. **Hiệu năng.** Xem N8; cảnh báo eslint: 0 từ 1b.
5. **Giao diện.** Thẻ 390 dùng `button` bao dòng, hộp dòng đủ ô; thanh Lưu có `pr-16 sm:pr-20` tránh nút trợ lý; tên tệp kebab-case, mọi tệp dưới 200 dòng (tệp test 323 dòng nằm ngoài luật). a11y: ô có `aria-label`, nút icon có `aria-label`; hộp lỗi `role="alert"`. Nhỏ: ô "Mã thành phần" của hộp dòng nhãn `Label` không `htmlFor`.
6. **Tab Định mức.** Lập bản mới gác `bom.create`, luật 400/409 của máy chủ hiện qua toast nguyên văn (không có chỗ hiện lâu); mặc định `base_qty` 1 và đơn vị tồn của mã do máy chủ đặt, hộp không cho nhập `base_qty`/đơn vị (đủ cho đợt này, người dùng sửa ở biểu mẫu sau khi mở). Lập bản sửa: 201/200 phân biệt đúng, bản cũ giữ hiệu lực. Xóa nháp có xác nhận; "người khác đang sửa" không được cảnh báo trước (máy chủ chỉ chặn khi bản bị ghim, 400 hiện nguyên văn); xem G6.
7. **Test xanh giả.** `bom-editor.test.tsx` có 22 ca: thiếu ca "ô sai + thay đổi khác" (B1), "bấm lại giá trị đang chọn" (B2), đua chữ gõ giữa hai lượt (N1), refetch lỗi (N2), mất mạng sau commit, hai phiên (chỉ mô phỏng 409 bằng mock). Ca "200 lines" chỉ chặn trần 15 giây trong jsdom, không đo hiệu năng thật; số 3,4 giây phải đo ở bản build. `usePermission` mock luôn `can: () => true` nên ca thiếu quyền của `BomEditor` không được thử (có ở `bom-edit-actions.test.tsx`, nhưng chỉ cho nút).
8. **Việc cố ý chưa làm.** Bản hiệu lực không sửa riêng *Ghi chú*, *Hiệu lực đến* dù phase-02 bảng quyền cho phép (`bom.write`). Ý kiến: nên làm trong đợt này nếu rẻ, vì máy chủ đã hỗ trợ (`ACTIVE_EDITABLE`); nếu hoãn thì phải bỏ chữ "Hiệu lực: Ghi chú, Hiệu lực đến" khỏi bảng quyền và ghi vào Chưa làm (nhật ký đã ghi). Thiếu nút Lên hiệu lực ở chế độ sửa là chấp nhận được, vì Thoát chế độ sửa rồi bấm ở chế độ xem; sửa lại N7.
9. **Dữ liệu thật rò, tệp tạm.** Không phát hiện trong phạm vi 1b.

## Câu hỏi chưa rõ

- B1 đã có chủ ý "giá trị sai thì ô hiện lỗi, giá trị cũ giữ" chưa? Nếu có thì nút Lưu cần chặn rõ ràng khi còn ô sai.
- Có chấp nhận dòng cũ bị xóa trắng hết ô (nay bị xóa khi lưu) hay cần xác nhận?
- Số 3,4 giây có đạt mục tiêu sau khi đo bản build thật không (cần số đo trước khi quyết N8).

**Status:** DONE_WITH_CONCERNS
**Summary:** 1b chạy xanh (vitest 1072, pytest 8, eslint 0 lỗi và 0 cảnh báo mới từ 1b; 30 cảnh báo đến từ merge erp-v2), nhưng có 2 điểm chặn về sai dữ liệu: ô số sai vẫn lưu giá trị cũ (B1) và chọn lại mã đang chọn xóa mã (B2).
**Concerns/Blockers:** B1, B2 phải sửa trước commit; N1 đến N6 nên sửa cùng đợt; N8 cần đo bản build.
