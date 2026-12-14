# Rà mã độc lập: giao diện cụm (b), gán thủ kho theo kho vật lý và câu *Chưa được giao kho nào* (bao-CR-810)

| | |
|---|---|
| Bản | 1.0 |
| Ngày | 14/12/2026 |
| Người phụ trách | agent rà mã (độc lập; chỉ đọc mã, không sửa, không commit, không ghi DB) |
| Trạng thái | Hiệu lực |
| CR liên quan | bao-CR-810 |

Phạm vi: commit `1fda130a6` (27 tệp, phần `frontend-v2/src/modules/inventory/` cùng `shared/constants/query-keys.ts` và bốn tệp
tài liệu). Merge Sản phẩm đang nằm trong cây chung không thuộc lượt rà này.

Đối chiếu: `doc/erp/kho/chuc-nang/03-thu-kho-nhan-hang-theo-dmh.md` mục 4.1 và 6.2, `doc/erp/kho/tai-lieu-ky-thuat/api.md` (ba đường
`/api/stock/sites/{id}/keepers`, mục `scope_message`), mã máy chủ `backend/app/modules/stock/warehouse_controller.py`,
`backend/app/modules/catalog/keeper_service.py`, `keeper_controller.py`, `warehouse_rules.keeper_scope_message`,
`.claude/rules/chung-dat-ten-va-quy-uoc.md`, `.claude/rules/frontend-v2-ui-conventions.md`, `frontend-v2/.claude/rules/*.md`.

## 1. Kết luận

**ĐƯỢC NHẬN.** Không có lỗi chặn. Có bảy lỗi nhỏ (mục 3), không cái nào làm sai dữ liệu hay hở quyền; mục 3.1 là điều kiện
khi lên prod, cần chủ dự án biết trước.

## 2. Lỗi chặn

Không có.

## 3. Lỗi nhỏ

### 3.1. Kho cũ chưa xếp không có chỗ gán thủ kho trên giao diện v2 (điều kiện lên prod, không phải lỗi của commit này)

- Đường mới chỉ nhận kho vật lý: `warehouse_controller._keeper_warehouse_ids` gọi `warehouse_admin.load_site`, kho không phải cấp 1
  trả 404 *Không thấy kho vật lý* (`backend/app/modules/stock/warehouse_admin.py:144-148`). Kho cũ chưa xếp (cấp 2 không cha cấp
  1) chỉ gán được qua đường cũ `/api/warehouses/{id}/keepers`; máy chủ vẫn giữ đường đó (`keeper_controller.py`) và vẫn cho gán
  (`keeper_service.ensure_assignable` chỉ chặn kho con có cha cấp 1).
- Trong `frontend-v2` không còn chỗ nào gọi đường cũ. Tra lịch sử: `WarehouseKeepersTab` chỉ có một chỗ dùng là ô Thủ kho ở màn
  Chi tiết kho vật lý từ commit `0036c7cf9` (phần B thay màn chi tiết kho cũ); màn đó cũng chỉ mở được kho vật lý. Nghĩa là đường
  vào kho chưa xếp đã mất từ phần B, commit này chỉ bỏ hàm gọi không còn ai dùng tới kho chưa xếp. Màn nhận hàng, màn phiếu kho,
  màn Kho tổng không có chỗ gán thủ kho. Không có lỗi hồi quy.
- Kịch bản cần biết: dữ liệu prod hiện là kho cấp 2 không cha. Lên prod mà chưa chạy script chuyển dữ liệu kho sang cây ba cấp
  thì người quản trị không gán được thủ kho nào trên v2 (không có kho vật lý để mở), màn *Nhận hàng theo ĐMH* chỉ chạy theo phạm vi
  quyền, và người có phạm vi `stock` *của mình* sẽ thấy câu *Chưa được giao kho nào* ở bốn màn tồn.
- Gợi ý: ghi vào kịch bản đợt prod thứ tự *chạy script xếp kho rồi mới mở gán thủ kho*; nếu cần gán trước khi xếp kho thì phải
  làm một chỗ gán riêng cho kho chưa xếp (việc của chủ dự án quyết, không sửa trong commit này).

### 3.2. Hai hàm thuần đặt tên bằng danh từ

`utils/stock-scope.ts:9` `scopeNotice` và `utils/site-keepers.ts:12` `keeperPlace` là danh từ; luật chung mục 1 đòi hàm là động từ.
Gợi ý `buildScopeNotice`, `describeKeeperPlace`. (`isLegacySubRow` đạt.)

### 3.3. Câu lỗi gán không tự tắt khi người dùng sửa ô

`components/warehouse-keepers-tab.tsx:104`, `:124`, `:135`: câu lỗi chỉ xóa khi bấm *Gán thủ kho* lần sau. Kịch bản: gán trùng
người, hiện câu 409, đổi sang người khác thì câu 409 vẫn nằm dưới ô cho tới khi bấm gán. Gợi ý: xóa `failure` khi đổi tài khoản
hoặc công ty. Đóng hộp thoại thì biểu mẫu dựng lại nên câu cũ mất, đúng.

### 3.4. Hằng `SILENT` khai lần thứ ba

`api/warehouse-site-api.ts:44` lặp đúng hằng ở `api/receiving-api.ts:23` và `api/stock-api.ts:15`. Không sai, chỉ thừa; gợi ý gom
một chỗ trong phân hệ khi có dịp.

### 3.5. Kiểu `WarehouseKeeper` nằm ở `types/receiving.ts`

`api/warehouse-site-api.ts:16` nhập kiểu thủ kho từ tệp kiểu của màn nhận hàng, trong khi đường đã dời sang nhóm kho vật lý. Gợi ý
dời hai kiểu sang `types/warehouse-site.ts` (hoặc một tệp riêng) để tệp kiểu khớp tệp API. Không gấp.

### 3.6. Bài kiểm còn thiếu ba ca

- Bảng tồn ở màn chi tiết kho (`components/site-stock-panel.tsx:558-560`) đổi câu bảng trống theo `scope_message` mà không có bài
  kiểm nào; bốn bài mới chỉ phủ Kho tổng, Tồn kho, Chi tiết một mã.
- Không có bài kiểm gán thành công rồi bảng tự cập nhật theo danh sách máy chủ trả (`setQueryData`) và dọn bộ nhớ màn nhận hàng
  (`invalidateQueries(receivingAll)`).
- Không có ca 409 (trùng người) hiện nguyên văn; ca 400 đã có và kiểm thật (`_silent`, `role="alert"`, bấm lại thì câu mất).

### 3.7. Cột *Thao tác* trong bảng thủ kho (có từ trước)

`components/warehouse-keepers-tab.tsx:47` giữ cột *Thao tác* với nút gỡ. Luật D16 (14/12) bỏ cột Thao tác ở màn danh sách; đây là
bảng nhỏ trong hộp thoại, không có màn chi tiết dòng, cột có từ trước commit này. Ghi lại để chủ dự án quyết có áp D16 cho bảng
trong hộp thoại hay không.

### Ghi nhận phía máy chủ (không thuộc commit giao diện)

`keeper_service.add_keeper` chỉ dò trùng trên đúng `warehouse_id` của kho vật lý. Người đã có dòng gán cũ ở kho con, gán thêm ở kho
vật lý cùng công ty thì không bị 409, bảng hiện hai dòng (*Cả kho (mọi kho con)* và *Kho con X (dòng gán cũ)*). Không sai quyền
(hai dòng cùng phủ kho đó), script dời sẽ gộp; báo để bên máy chủ biết.

## 4. Điểm đạt

- **Đường mới.** `siteKeeperApi` gọi đúng ba đường `/api/stock/sites/{id}/keepers[/{keeper_id}]`; gán gọi `_silent`, gỡ để toast
  chung. Không còn chỗ nào trong `frontend-v2/src` gọi `/api/warehouses/{id}/keepers`, không còn `warehouseKeeperApi`,
  `useWarehouseKeepers`, `useWarehouseKeeperMutations`, khóa `warehouseKeepers`. Trình duyệt (localhost:8083, kho Dego Cần Thơ id 5)
  chỉ gọi `GET /api/stock/sites/5/keepers` (200).
- **Dòng gán cũ.** `isLegacySubRow` so `warehouse_id` với id kho vật lý; máy chủ chỉ trả dòng của kho vật lý và kho con trực tiếp
  (`_keeper_warehouse_ids`), nên phép so đủ. Cột *Gán ở* ghi *Cả kho (mọi kho con)* hoặc *Kho con X (dòng gán cũ)*, vắng tên thì
  lùi về `#id`; ô Thủ kho ở thẻ Thông tin chung ghi *đang gán ở kho con X* chỉ cho dòng cũ. Gỡ dòng ở kho con đi qua đường của kho
  vật lý, máy chủ nhận (`remove_keeper(db, ids, ...)`).
- **Làm mới.** Gán, gỡ ghi thẳng danh sách máy chủ trả vào khóa `siteKeepers(siteId)`; ô ở thẻ Thông tin chung và bảng trong hộp
  thoại dùng chung khóa nên cùng đổi. Dọn `receivingAll` để màn nhận hàng (danh sách, chi tiết, ô lọc kho) của người đang dùng đọc
  lại. Danh sách kho (cây kho) không mang thông tin thủ kho nên không cần dọn. Người được gán dùng phiên khác, bộ nhớ của họ không
  liên quan.
- **Gác quyền.** Màn chỉ dựng ô Thủ kho khi có `role.read` và kho không phải kho hệ thống (`warehouse-site-detail-page.tsx:108`);
  bảng trong hộp thoại thêm `enabled: can('role','read')`. Thiếu `role.read` thì không gọi đường thủ kho, không có 403 lộ ra (hai
  bài kiểm, một ở mức thành phần, một ở mức màn). Nút *Gán thủ kho*, biểu mẫu gán, nút gỡ chỉ có khi `role.write`. Ô chọn tài khoản,
  công ty tắt theo `user.read`, `company.read`.
- **Câu lỗi.** `extractErrorMessage` lấy đúng `error.message` của phong bì, hiện trong `<p role="alert">` dưới ô gán; không toast
  đôi vì gán là `_silent`.
- **`scope_message`.** Chỉ hiện khi máy chủ gửi chuỗi khác rỗng (`null`, `undefined`, khoảng trắng: không hiện); không tự suy từ
  bảng rỗng (có bài kiểm ca `null`). Chữ máy chủ giữ nguyên, nối thêm câu hướng dẫn *Liên hệ quản lý kho để được giao.* đúng
  `phase-01-chia-viec-va-api.md` dòng 270. Ba màn bảng (Kho tổng, Tồn kho, bảng tồn chi tiết kho) chỉ thay câu bảng trống, bảng,
  ô lọc, phân trang giữ nguyên; câu máy chủ thắng câu *Không có mã nào khớp bộ lọc* khi đang lọc (có bài kiểm). Chi tiết một mã hiện
  một dòng `role="status"` trên các ô số, không phải lỗi. Kiểu `scope_message?: string | null` thêm đủ ở bốn kiểu kết quả.
- **Đặt tên, chữ.** Định danh tiếng Anh, tệp kebab-case (`stock-scope-notice.tsx`, `site-keepers.ts`, `stock-scope.ts`), khóa query
  ở `shared/constants/query-keys.ts` đúng dạng `[module, entity, id]`; chuỗi, chú thích tiếng Việt; không emoji, không ngoặc kép góc
  trong các dòng thêm (đã dò); sổ task không có chữ cấm.
- **Bài kiểm.** 16 bài mới kiểm hành vi thật: đường gọi, tham số `_silent`, nội dung câu lỗi, câu mất khi gán lại, gỡ dòng ở kho
  con qua đường kho vật lý, ẩn nút theo quyền, không gọi khi thiếu quyền, câu `scope_message` ở ba màn. Bài *không gọi khi thiếu
  `role.read`* kiểm ngay sau khi dựng: TanStack Query gọi `queryFn` đồng bộ khi đăng ký nên bài này không rỗng nghĩa.
- **Trình duyệt.** Hộp *Thủ kho của Dego Cần Thơ* mở đúng, có cột *Gán ở*, câu bảng trống *Kho này chưa giao cho thủ kho nào.*,
  nút gán tắt khi chưa chọn tài khoản. Chỉ bấm mở và đóng, không gán, không gỡ.

## 5. Kết quả cổng kiểm

| Cổng | Lệnh | Kết quả |
|---|---|---|
| Kiểu | `docker compose exec -T erp npm run typecheck` | 0 lỗi |
| Lint | `docker compose exec -T erp npm run lint` | 0 lỗi, 30 cảnh báo; không cảnh báo nào ở tệp của commit |
| Bài kiểm | `docker compose exec -T erp npx vitest run src/modules/inventory` | 42 tệp, 486 / 486 bài đạt (342 giây) |
| Tệp rác | `git status --short` sau khi chạy | không có `tsconfig.tsbuildinfo`, không tệp lạ do lượt rà |
