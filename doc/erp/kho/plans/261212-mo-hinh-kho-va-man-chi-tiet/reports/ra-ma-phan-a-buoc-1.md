# RÀ MÃ PHẦN A BƯỚC 1: MÔ HÌNH KHO BA CẤP

| | |
|---|---|
| Bản | 0.1 |
| Ngày | 12/12/2026 |
| Người phụ trách | agent rà mã |
| Trạng thái | Hiệu lực |
| CR liên quan | bao-CR-810 |

Rà hai commit `8ae195f8d` và `aef7f7b62` (gộp tại `35bb60a47`) so với [plan.md](../plan.md) bản 0.4 (mục 2, 6, 7),
[phase-01-chia-viec-va-api.md](../phase-01-chia-viec-va-api.md) và [ra-soat-ban-03.md](ra-soat-ban-03.md) (M1..M9). Chỉ đọc mã; không
checkout, không sửa tệp nào ngoài báo cáo này. Số dòng theo bản ở `35bb60a47`.

## 1. Kết luận

**Được nhận** vào `erp-v2` (không có lỗi chặn với dev). **Chưa được đưa lên prod** cho tới khi sửa N1, N2, N3 hoặc có lọc ô chọn kho của
cụm (b): sau migration, sáu dòng kho máy tạo hiện ngay trong mọi ô chọn kho của YCMH / ĐMH (bản v1 trên prod lẫn v2) và sửa / xóa được
bằng màn danh mục kho cũ.

## 2. Đạt

| Mục | Kết quả |
|---|---|
| Một đầu alembic | Đạt. `stock815` → `stock814`; dò toàn bộ `revision` / `down_revision` ở `origin/erp-v2`: một đầu duy nhất `stock815` (389 bản) |
| Chạy lại được | Đạt. Cột kiểm `_has_column`, bảng kiểm `has_table`, dòng kiểm theo mã trước khi chèn |
| Chữ tiếng Việt | Đạt. Tên kho đi qua tham số gắn (`sa.text` + `:n`), chuỗi kết nối `charset=utf8mb4`; không có SQL tay qua `mysql -e` |
| Cấp, cha, loại của dòng máy tạo | Đạt theo plan 2.1, 2.2: KHOTONG cấp 0 không cha; VANCHUYEN (loại 4), KHOCANG (loại 5) cấp 1 cha KHOTONG, `is_group`; VANCHUYEN1, KHOCANG1 (Dùng được), KHOCANGQ (Chờ kiểm) cấp 2, `uses_stock_ledger` bật; công ty trống |
| Bộ mã | Đạt. `WarehouseLevel` 0/1/2, `SubWarehouseKind` 1..5 (thêm `NONE = 0` cho dòng không phải kho con, hợp lý), `WarehouseType.PORT = 5`; đăng ký qua `_set`, `statuses.ts` sinh khớp |
| Model khớp migration | Đạt khi đọc tay: bảy cột cùng kiểu, cùng NOT NULL, cùng `server_default`; `tab_warehouse_item_group` cùng khóa duy nhất cặp, cùng chỉ mục `item_group_id`, hai khóa ngoài CASCADE. `catalog.model` đã nạp ở `core/all_models.py:9`. `env.py` không so `server_default` nên chênh `created_by` (model không có `server_default`) không sinh khác biệt |
| Giới hạn đầu vào | Đạt. Mọi chuỗi ở `warehouse_schema.py` có trần khớp cột (`Str100` cho `ward` / `province` / `receiving_hours`, `OptEmail` 255, `Str50` `misa_code`, `NewCode` 25, `address` 2000 trên cột Text); danh sách có `max_length` |
| Phạm vi dữ liệu | Đạt. `SCOPE_FIELDS["warehouse"] = PUBLIC` (`core/scoping.py:132`) nên kho hệ thống không công ty vẫn hiện; số tồn lọc theo công ty của dòng tồn, không theo kho |
| Bảng mới M1 | Có `tab_warehouse_item_group` nhiều với nhiều đúng đề xuất M1 |
| Dấu xung đột | Không thấy trong các tệp đã đổi |

## 3. Chặn

Không có.

## 4. Nên sửa

**N1. Kho con của kho hệ thống mang `warehouse_type` = 0, mã cũ dò *đang đi đường* theo loại của chính kho nên không nhận ra VANCHUYEN1.**
`backend/migrations/versions/stock815_kho_ba_cap.py:92` tạo kho con với `wtype=_TYPE_UNSET`. Các chỗ đang chạy dò theo loại của kho trên phiếu /
dòng tồn: `stock/report_service.py:662` (KB13 Sổ tổng theo kho tổng: cột *Đang đi đường*, *Số ngày ở kho trung chuyển*),
`frontend-v2/.../stock-doc-detail-page.tsx:267` (`toIsTransit`). Kịch bản: lập phiếu chuyển vào VANCHUYEN1, xem KB13 với KHOTONG thì hàng nằm ở
cột kho con thường, *Đang đi đường* bằng 0; form phiếu không bật chế độ chuyển đi đường. Plan mục 6 dòng 4 đã chọn *đọc theo cha bằng hàm
chung*, nhưng hàm đó chưa có. Sửa: hoặc chép loại của cha xuống kho con hệ thống trong migration (đơn nhất, giữ mã cũ chạy), hoặc viết ngay
hàm `site_type_of(warehouse)` và đổi hai chỗ trên trong cùng bước.

**N2. `NON_PURCHASING_WAREHOUSE_TYPES` không loại Kho cảng và không loại VANCHUYEN1; quyết định *Kho cảng vẫn chọn được ở ĐMH* lệch plan.**
`backend/app/core/stock_codes.py:261-263`, `catalog/warehouse_rules.py:125-127`, `phase-01-chia-viec-va-api.md:51`. Plan 4.4 (dòng 150-153) nói
ô chọn kho của ĐMH, YCMH **chỉ hiện kho vật lý**; ngoại lệ Kho cảng là ở **bước nhận** (thủ kho đổi kho con lúc nhận); plan 4.6 nói ĐMH mang
**kho đích**, phiếu nhập vào Kho cảng › Chờ thông quan mang kho đích đó; G-c của lượt rà bản 0.3 đề nghị loại cả hai kho hệ thống cấp 1. Chú
thích ở `stock_codes.py:262` dẫn *plan mục 4.4* là đọc ngược. Thêm nữa, `is_purchasing_warehouse` xét `warehouse_type` của chính kho, nên
VANCHUYEN1 (loại 0, không `is_group`) được coi là kho mua hàng. Hiện hàm này chưa ai gọi ngoài bài kiểm nên chưa hỏng luồng, nhưng cụm (b)
sẽ dựa vào nó. Sửa: thêm `PORT` vào tập, đổi `is_purchasing_warehouse` thành *cấp 1 và loại không thuộc `SYSTEM_SITE_TYPES`* (hoặc ghi rõ
luật chuyển tiếp cho kho cũ cấp 2), sửa câu ở phase-01 mục 3.1 và chú thích.

**N3. Sáu dòng mới lộ ngay vào mọi ô chọn kho và sửa / xóa được bằng màn cũ, trái *không sửa, không xóa* của plan 2.1.**
Ô chọn kho của YCMH / ĐMH lấy cả `/api/warehouses` không lọc (`frontend-v2/.../purchase-request-support-api.ts:161`, v1
`PurchaseOrderDetail.tsx:319`, `PurchaseRequestDetail.tsx:168`). Kịch bản: người mua chọn *Đang vận chuyển* (VANCHUYEN1, đã bật sổ, không
`is_group`) trên ĐMH; thủ kho nhận hàng thì `receiving_service.py:385-451` và `po_receipt_sync.py:426` lập phiếu nhập mua vào Đang vận chuyển.
Màn danh mục kho cũ (`make_crud_router` ở `catalog/controller.py:13`) cho đổi tên, đổi loại, ngừng dùng, xóa VANCHUYEN1 / KHOCANGQ (chưa có
phiếu), rồi xóa luôn VANCHUYEN, KHOTONG; migration đã ở đầu nên không tự tạo lại. Hai dòng VANCHUYEN và VANCHUYEN1 cùng tên *Đang vận
chuyển* nên ô chọn chỉ hiện tên thì thấy hai dòng giống hệt. Sửa tối thiểu trong bước này: chặn ở `before_update_warehouse` /
`before_delete_warehouse` mọi dòng cấp 0 và dòng thuộc kho hệ thống (mã trong bộ máy tạo hoặc cha có loại thuộc `SYSTEM_SITE_TYPES`); không
đưa `stock815` lên prod trước khi ô chọn kho của cụm (b) lọc xong.

**N4. Migration *nhận* dòng có sẵn trùng mã và ghi đè cấp, cha, `is_group`, `uses_stock_ledger`; đường lùi xóa luôn dòng đó.**
`stock815_kho_ba_cap.py:63-80` và `:114-121`. Plan 7.1 ghi *kiểm trùng mã trước khi tạo*. Kịch bản: prod đã có kho người dùng tự tạo mã
`KHOCANG` đang bật sổ, có dòng sổ: migration đặt `is_group = 1`, `uses_stock_ledger = 0` (trái luật *kho tổng không bật sổ* của
`validate_warehouse`), kho bỗng thành kho cha không lập phiếu được; chạy lùi thì `DELETE` dòng của người dùng (bị FK chặn nếu có phiếu, còn
không thì mất). Local không có mã trùng (đã soi `procurement`, 24 kho), prod chưa soi được. Sửa: dòng có sẵn mà không phải dòng máy tạo (ví dụ
cấp khác mong đợi, hoặc đã có phiếu / dòng sổ) thì dừng migration kèm câu báo rõ mã; hoặc trước khi lên prod chạy câu đọc kiểm sáu mã.

**N5. VANCHUYEN1 mang loại kho con Dùng được, trái luật *ở Đang vận chuyển tình trạng dòng quyết định*; chú thích schema lại nói `None`.**
`stock815_kho_ba_cap.py:44`; `warehouse_schema.py:302` và `:376` (*`None` ở kho con của Đang vận chuyển / Kho cảng*). Plan 2.2: chỉ Đang
vận chuyển giữ tình trạng của dòng; Kho cảng theo luật kho thường (M2), nên KHOCANG1 / KHOCANGQ **phải** có loại (Dùng được / Chờ kiểm) để
tách *Chờ thông quan không bù* ở mục 3.1. Kịch bản: cụm (c) dùng `SUB_KIND_USABLE` theo loại kho con thì hàng lỗi đang đi ở VANCHUYEN1 bị
tính là dùng được; còn nếu màn 3 / 8 trả `sub_kind = None` cho Kho cảng như chú thích thì không phân biệt được Hàng về cảng với Chờ thông
quan. Sửa: đặt `sub_kind` VANCHUYEN1 = 0 (hoặc ghi một luật rõ là mọi hàm tính theo loại phải loại trừ kho con của `TRANSIT`), và sửa hai
chú thích chỉ còn *`None` ở kho con của Đang vận chuyển*. Ghi luật này vào api.md mục 2.

**N6. Thiếu bài kiểm cho phần mới.** `test/backend/test_kho_danh_muc.py` chỉ đổi hai chuỗi nhãn. Chưa có bài cho: bộ mã `warehouse_level`,
`sub_warehouse_kind` đã đăng ký và nhãn (bài `test_bo_ma_kho_da_dang_ky...` dòng 300 chưa thêm hai tên này, chưa kiểm `PORT`);
`GET /api/warehouses` trả bảy trường mới; `SUB_TEMPLATES` khớp bảng plan 2.4 và `SUB_KIND_COUNTED` / `VALUED` / `USABLE` khớp bảng plan 2.3;
`warehouse_schema.py` (một ca 422 cho `contact_email` sai dạng, một ca `warehouse_type` 4 / 5 bị từ chối ở `SiteCreate`). Migration không
chạy được trên SQLite của bộ kiểm; người viết báo đã thử lên / lại / lùi / lên trên DB thử ở local, nên ghi lệnh thử đó vào phase-01 để
người rà sau lặp lại được.

**N7. Màn danh mục kho cũ vẫn cho chọn loại 4 Đang vận chuyển và 5 Kho cảng khi tạo kho mới.** `warehouse-crud.tsx:22, 169-175` dùng toàn bộ
`WAREHOUSE_TYPE`; `validate_warehouse` nhận mọi giá trị của enum (`warehouse_rules.py:18, 84-86`). Gợi ý chữ mới nói *là kho hệ thống do
máy tạo* nhưng không chặn. Sửa: ô chọn dùng `USER_SITE_TYPES` (đã khai ở `stock_codes.py`), máy chủ từ chối tạo mới với loại thuộc
`SYSTEM_SITE_TYPES`.

## 5. Gợi ý

| # | Tệp:dòng | Mô tả |
|---|---|---|
| G1 | `stock815_kho_ba_cap.py:85` | `Column.copy()` đã cũ trong SQLAlchemy 2.0 (cảnh báo khi chạy). Khai `_COLUMNS` bằng hàm trả cột mới mỗi lần gọi |
| G2 | `phase-01-chia-viec-va-api.md:51` | Còn ghi *`KHOCANG` (kho con `KHOCANG1`)*; commit thứ hai đã thêm `KHOCANGQ` nhưng không sửa dòng này |
| G3 | `export_log/registry.py:198` | Chú thích cột còn *4 trung chuyển*, thiếu 5 Kho cảng và nhãn mới |
| G4 | `catalog/model.py:44` | Không có gì bảo đảm *một* dòng cấp 0 (plan 2.1). Khi viết luật kho con, chặn tạo cấp 0 qua API |
| G5 | Dữ liệu cũ | Kho cũ `is_group` (local: *Dego Cần Thơ*) nhận `level = 2` mặc định: một kho cha mang cấp kho con tới khi chạy script chuyển dữ liệu. Màn cây kho (cụm a) phải chịu được dòng lai này hoặc script phải chạy trước khi bật màn |
| G6 | `stock_codes.py:13-18` | Chú thích nói `warehouse_type` *chỉ có nghĩa ở cấp 1*, trong khi kho cũ cấp 2 vẫn mang loại thật (NT01, `opening_import.py:258`). Ghi rõ là luật đích sau khi chuyển dữ liệu |

## 6. Bài kiểm đã chạy

Cây làm việc chung đang ở `5a3675147` (chưa có hai commit), nên xuất `35bb60a47` ra thư mục tạm `D:\tmp\ra810` bằng `git archive` và
chạy trong một container riêng từ ảnh `procurement-tool-api:latest`: `test_kho_danh_muc.py`, `test_status_catalog_b01.py`,
`test_gan_thu_kho_cr810.py`, `test_kho_bao_cao.py` (`--timeout=120`). Lệnh bị ngắt với mã 137 (giết do hết thời gian chờ 600 giây
hoặc hết bộ nhớ), không in kết quả: **chưa có bằng chứng bài kiểm xanh**. Lần sau chạy riêng `test_kho_danh_muc.py` trong container `api`
sau khi cây làm việc đã có hai commit.

## 7. Chưa rà

- Kết quả bài kiểm ở mục 6 (chưa có lúc ghi).
- Chưa chạy migration thật trên MySQL (lên, chạy lại, lùi); DB local `procurement` đang ở `stock814`, không được ghi.
- Chưa soi prod có mã KHOTONG / VANCHUYEN / VANCHUYEN1 / KHOCANG / KHOCANG1 / KHOCANGQ hay chưa (N4).
- Chưa chạy `typecheck` / `vitest` phân hệ `inventory` cho thay đổi `statuses.ts` và `warehouse-crud.tsx` (chỉ đổi chữ gợi ý và thêm hằng,
  rủi ro thấp; đã grep không còn bài kiểm giao diện nào so các nhãn cũ).
- Chưa đối chiếu từng trường của `warehouse_schema.py` với bản phác 9 (`mockup-chi-tiet-kho.html`); mới đối chiếu với phase-01 mục 3.2 và
  api.md mục 2.
