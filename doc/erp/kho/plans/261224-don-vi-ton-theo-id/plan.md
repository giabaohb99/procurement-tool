# Kho đọc đơn vị tồn theo `stock_unit_id` của Sản phẩm

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.1 | 24/12/2026 | NSU209 (Agent 5 viết) | Thay bằng 0.2 | bao-CR-810, duoc-CR-809 |
| 0.2 | 24/12/2026 | NSU209 (Agent 5, A1 chốt) | Thay bằng 0.3 | bao-CR-810, duoc-CR-809 |
| 0.3 | 24/12/2026 | NSU209 (Agent 5) | Sửa theo biên bản rà [ra-plan.md](ra-plan.md) của Agent 4: P1 nối id khi có đơn vị mới (mục 3 bước 4), P2 bài kiểm 5-7 và danh sách bài gãy (mục 5), P3 ba chỗ đọc chữ đổi sang id (mục 3 bước 5), S1-S3. Chờ Agent 4 xem lại phần sửa rồi lập trình | bao-CR-810, duoc-CR-809 |

## 1. Mục đích

Kho lấy đơn vị tồn của một mã từ khóa ngoài `tab_product.stock_unit_id` (cột thật, duoc-CR-809), không tra tên trong cột chữ
`tab_product.unit` nữa. `resolve_stock_unit` có ghi chú từ trước: *sau P1 đổi sang đọc cột đơn vị tồn của mã; chỉ sửa hàm này*.
P1 Sản phẩm đã xong, nên giờ đổi.

Ví dụ: mã HH00005 có `stock_unit_id` = 7 (*Chai*) và chữ `unit` = *Chai*. Hôm nay Kho tra danh mục theo chữ *Chai*. Sau khi đổi,
Kho đọc thẳng đơn vị id 7. Kết quả như nhau, nhưng không còn phụ thuộc vào việc chữ gõ ra sao.

## 2. Hiện trạng

- Hàm `stock/doc_service.py::resolve_stock_unit(db, product, unit_by_name)` tra `tab_unit` bằng `LOWER(name) = LOWER(product.unit)`.
  Hàm phụ `_unit_map` dựng bảng tra theo tên cho các nơi gọi nhiều mã một lúc.
- Tám nơi gọi, nơi nào cũng chỉ qua hàm này:

| Tệp | Việc |
|---|---|
| `stock/doc_service.py` (lưu dòng phiếu) | Mã không có đơn vị thì báo *chưa có đơn vị tính* |
| `stock/posting_service.py` (xác nhận phiếu) | `stock_unit_ids` cho luật kiểm dòng |
| `stock/count_service.py` (lấy tồn sổ cho kiểm kê) | Như lưu dòng phiếu |
| `stock/pack_spec.py` (`previous_factor`, `pack_factors`) | Quy cách gợi ý theo đơn vị tồn |
| `stock/po_receipt_sync.py` (`ensure_stock_unit`) | Mã chưa có đơn vị thì điền đơn vị ĐMH |
| `goods_receipt/receiving_service.py` (`unit_plan`, `resolve_pack`) | So đơn vị ĐMH với đơn vị tồn, nhận theo quy cách |

- Sản phẩm giữ chữ và id luôn khớp nhau. Bộ đồng bộ `product/sync_rules.py` chạy ở mọi lần ghi mã qua ORM:
  - có id thì chép tên chuẩn vào chữ;
  - chỉ chữ đổi thì tra id theo `normalize_name_key` (bỏ dấu, không phân biệt hoa thường), cách tra này rộng hơn cách tra của Kho;
  - đổi tên đơn vị thì cập nhật chữ ở mọi mã đang trỏ tới.
- Migration `sanpham809` đã điền id cho mọi mã có chữ khớp danh mục, và tên đơn vị là duy nhất.
- **Lỗ của bộ đồng bộ (Agent 4 tìm ra):** bảng tra `_build_lookup` chỉ đọc đơn vị đã có trong DB. Hai đường sinh ra mã có chữ mà id
  trống, sinh liên tục chứ không chỉ ở dữ liệu cũ:
  - mã có chữ chưa có trong danh mục, rồi sau đó mới thêm đơn vị (nhập mã từ tệp `product/controller.py` 327/377/393,
    `import_tool/po_import.py` 169). Bộ đồng bộ không quay lại nối id cho mã cũ;
  - mã và đơn vị tạo trong cùng một lần lưu (nhiều bài kiểm dựng như vậy, ví dụ `test_kho_kiem_ke_nhe.py` 498-500).

  Hôm nay Kho tra theo chữ nên không ai thấy. Chỉ đọc id thì các mã này bị chặn. Chạy thử của Agent 4 (sửa tạm, không commit):
  15 bài gãy vì đổi, chi tiết ở [ra-plan.md](ra-plan.md) mục 2.

## 3. Đổi gì

1. `resolve_stock_unit` đọc `product.stock_unit_id`: trống thì trả None, có thì trả `Unit` theo id.
   - Bảng tra hàng loạt `_unit_map` đổi sang theo id (`{id: Unit}`). Tham số `unit_by_name` đổi tên thành `units`; chỉ ba nơi
     truyền nó (lưu phiếu, xác nhận, kiểm kê).
2. Câu báo khi mã chưa có đơn vị (ở lưu phiếu, kiểm kê) đổi thành: *mã X chưa có đơn vị tồn; chọn đơn vị ở màn Sản phẩm trước khi
   lập phiếu*.
3. `ensure_stock_unit` (tự điền đơn vị từ ĐMH) gán `product.stock_unit_id = unit.id` thay cho `product.unit = unit.name`.
   - Bộ đồng bộ tự chép tên vào chữ, nên kết quả như cũ.
   - Lý do đổi: gán bằng id thì không phụ thuộc vào việc tra lại theo chữ.
4. **Nối id khi có đơn vị mới (P1).** Thêm `_after_flush` vào `product/sync_rules.py`, đăng ký trong `install_product_sync_listener`
   cạnh `_before_flush`.
   - Chỉ chạy khi lần lưu có `Unit` mới, hoặc `Unit` đổi tên. Lần lưu không đụng đơn vị thì không truy vấn gì (giữ nếp N1).
   - Đọc các mã `stock_unit_id IS NULL AND TRIM(unit) <> ''` qua `session.connection()`. Tính `normalize_name_key(unit)` bằng
     Python. Mã khớp tên một đơn vị mới thì `UPDATE` gán `stock_unit_id` và chép tên chuẩn vào chữ, đúng luật *id thắng*.
   - Mã đang nằm trong phiên thì đặt lại giá trị bằng `set_committed_value`, để đối tượng trong bộ nhớ không bị cũ.
   - Không ghi nhật ký từng mã: chữ không đổi nghĩa, chỉ nối vào đơn vị cùng tên.
   - Ví dụ: mã HH00321 nhập từ tệp với ĐVT *hộp* khi danh mục chưa có Hộp, nên id trống. Hôm sau Được thêm đơn vị *Hộp*. Ngay lần
     lưu đó, HH00321 có `stock_unit_id` của Hộp, chữ thành *Hộp*, và Kho lập phiếu được.
   - Cùng một chỗ sửa này lo luôn trường hợp mã và đơn vị tạo trong cùng một lần lưu: `_before_flush` để id trống,
     `_after_flush` nối lại.
   - Hai đơn vị cùng khóa so (đã có *Thùng*, thêm *Thung*): nối vào đúng đơn vị mà bảng tra `_build_lookup` chọn, không phải đơn
     vị vừa thêm (Agent 4 dặn khi duyệt 0.3).
   - **Tệp `sync_rules.py` là khu của Được.** Trước khi đẩy, A1 báo Được, gửi kèm diff. Thay đổi gồm hàm mới `_after_flush`, một dòng
     đăng ký, và **một sửa ở hàm cũ**: `_build_lookup` đọc đơn vị theo `order_by(Unit.id)`. Lý do: không có thứ tự thì *đơn vị đọc
     trước* tùy CSDL (SQLite đọc theo chỉ mục tên, nên *Cai* thắng *Cái*). Có thứ tự thì đơn vị có trước luôn thắng. Sửa này đổi đơn
     vị được chọn khi trùng khóa ở **mọi** đường ghi chữ của Sản phẩm, không riêng Kho; dữ liệu hôm nay không có hai đơn vị trùng
     khóa thì không đổi gì.
5. **Ba chỗ Kho còn đọc chữ để tính hoặc quyết định, đổi sang id (P3):**

   | Chỗ | Hôm nay | Sau khi đổi |
   |---|---|---|
   | `incoming_split.py` 62 (`stock_factors`, hệ số hàng đang về) | join `Unit` theo chữ `Product.unit` | join theo `Product.stock_unit_id` |
   | `rules.py` 466 (chặn hay chỉ nhắc khi nhận vượt lần giao) | so đơn vị ĐMH với chữ `product.unit` | so với tên của `resolve_stock_unit` |
   | `opening_import.py` 184 (kiểm mã có đơn vị trước khi nhập tồn đầu) | kiểm chữ có | kiểm `stock_unit_id`, báo bằng câu mới ở bước 2 |

   Lý do: chữ và id lệch nhau thì hai nơi tính hai kiểu. Bài `test_n_c_ma_doi_don_vi_ton_thi_he_so_cu_bo` đã cho thấy điều này:
   `stock_factors` đọc chữ thấy đổi, `previous_factor` đọc id thấy không đổi.
6. **Nên sửa (S1, S3):**
   - S1 (`product_fill.py` chọn mã theo id trống): **không làm**. Chạy bộ kiểm thấy nó ghi đè chữ người đã gõ (mã ghi *Kg*, danh
     mục chưa có Kg, tệp ghi *Cái* thì thành *Cái*), bài `test_kho_danh_muc.py::test_bu_don_vi_chi_dien_ma_dang_trong...` canh đúng
     điều này. Mã có chữ lạ thì cách đúng là thêm đơn vị đó vào danh mục, rồi bước 4 tự nối id; hoặc chọn ở màn gợi ý đơn vị (plan
     `261224-goi-y-don-vi-theo-dmh`). `product_fill` chỉ là script, không có nơi gọi.
   - `assistant/tools/stock_tool.py` 177 (công cụ AI Kho, khu Agent 3) bỏ đường dự phòng lấy chữ `product.unit`. Mã Kho coi là
     chưa có đơn vị thì công cụ cũng không hiện tên đơn vị. Báo Agent 3 trước khi sửa.

**Phương án A1 chốt 24/12/2026: chỉ đọc id, không đọc chữ dự phòng.**

- Cách khác là đọc id trước, id trống thì tra theo chữ như cũ (dự phòng). Cách này an toàn hơn với dữ liệu lệch, nhưng vẫn giữ lại
  đúng chỗ đọc chữ mà việc này muốn bỏ.
- Dữ liệu dev không có mã nào lệch (mục 4). Nếu prod có, sửa dữ liệu trước khi lên bản này, không giữ đường dự phòng.

**Không đổi trong đợt này.** Các chỗ dưới đây chỉ đọc chữ để **hiện** tên. Chữ luôn là tên chép của id nên vẫn đúng. Gom vào đợt
sau nếu A1 muốn bỏ hẳn cột chữ:

- Hiện tên đơn vị: `stock_matrix.py` (180, 796), `item_detail.py` (405), `item_flow.py` (105), `report_controller.py` (259).
- Ghi chữ qua ORM (bộ đồng bộ tự gán id): `product_fill.py`, nhập mã từ tệp, `po_import`, `seed`.

Bản 0.2 xếp `rules.py`, `incoming_split.py`, `opening_import.py` vào nhóm này. Bản 0.3 chuyển cả ba sang bước 5 ở trên.

## 4. Ảnh hưởng dữ liệu

Rủi ro: một mã có chữ `unit` nhưng `stock_unit_id` trống.

- Hôm nay Kho vẫn tra ra theo chữ. Sau khi đổi, mã đó bị báo chưa có đơn vị tồn khi lập phiếu.
- Mã có chữ lạ, không khớp danh mục, thì cả hôm nay lẫn sau khi đổi đều không có đơn vị: không đổi gì.
- Bản 0.2 coi đây là rủi ro một lần với dữ liệu cũ. Agent 4 chỉ ra nó sinh ra liên tục (mục 2). Bước 4 của mục 3 bịt chỗ sinh ra;
  các câu kiểm dưới đây bắt phần dữ liệu đã có.

Câu kiểm, chỉ đọc:

```sql
-- 1. Có chữ, id trống, mà chữ khớp một đơn vị trong danh mục (các mã sẽ bị chặn sau khi đổi)
SELECT COUNT(*) FROM tab_product p JOIN tab_unit u ON LOWER(TRIM(u.name)) = LOWER(TRIM(p.unit))
WHERE p.stock_unit_id IS NULL AND TRIM(p.unit) <> '';
-- 2. Có id nhưng chữ khác tên đơn vị (bộ đồng bộ bị đi vòng, ví dụ script UPDATE thẳng)
SELECT COUNT(*) FROM tab_product p JOIN tab_unit u ON u.id = p.stock_unit_id
WHERE LOWER(TRIM(u.name)) <> LOWER(TRIM(p.unit));
-- 3. Có chữ, id trống, KHÔNG cần khớp danh mục (đếm rộng, bắt cả chữ chỉ khác dấu như *Thung* với *Thùng*)
SELECT COUNT(*) FROM tab_product p WHERE p.stock_unit_id IS NULL AND TRIM(p.unit) <> '';
```

Câu 1 so bằng `LOWER(TRIM())` và collation của MySQL, hẹp hơn `normalize_name_key` của bộ đồng bộ (S2). Vì thế câu 1 có thể đếm
thiếu, nhưng không đếm thừa. Câu 3 đếm rộng để không sót: câu 3 khác 0 thì xem từng mã.

| Nơi | Câu 1 | Câu 2 | Ghi chú |
|---|---|---|---|
| Dev (đọc 24/12/2026) | 0 | 0 | 6.815 mã; không mã nào có chữ mà thiếu id |
| Prod (A1 đọc 24/12/2026, chỉ SELECT) | không chạy được | không chạy được | Prod chưa có cột `stock_unit_id` (bản Sản phẩm chưa lên). Thay bằng đếm chữ: 7.240 mã; 825 mã có chữ khớp danh mục (`LOWER` + `TRIM`), `sanpham809` sẽ điền id; 0 mã có chữ không khớp; 6.415 mã chữ trống |

Kết luận cho prod: chỉ đọc id không làm xấu hơn hiện nay. Mã chữ trống hôm nay đằng nào cũng bị chặn lập phiếu; 825 mã có chữ
khớp sẽ có id sau `sanpham809`.

**Kiểm lại sau migration lúc phát hành:** chạy câu 1 trên prod ngay sau khi `alembic upgrade head` xong, kết quả phải bằng 0. Bước này
đã đưa vào plan lên prod `261221-len-prod-kho-cr810` mục 8.1 dòng 6.

Nếu câu 1 khác 0 (trên prod sau migration, hoặc ở nơi khác), sửa bằng một script nhỏ: gán `stock_unit_id` theo tên khớp, ghi nhật ký từng mã.
- Script chạy qua ORM để bộ đồng bộ kiểm luật 3. Luật 3 không chặn trường hợp này: nó chỉ chặn đổi từ một id sang id khác.
- Script này là thay đổi dữ liệu prod, phải xin xác nhận riêng.

## 5. Bài kiểm

Tệp mới `test/backend/test_kho_don_vi_ton_theo_id_cr810.py`:

1. Mã có `stock_unit_id`: lập và xác nhận phiếu nhập đúng đơn vị đó, kể cả khi chữ `unit` bị sửa thẳng thành tên khác bằng SQL.
   Chứng minh Kho không còn đọc chữ.
2. Mã có chữ nhưng `stock_unit_id` trống (dựng bằng SQL thẳng): lưu phiếu báo 400 với câu mới.
3. Kiểm kê lấy tồn sổ, và `pack_factors` / `unit_plan`, trả đúng đơn vị theo id.
4. `ensure_stock_unit`: mã chưa có đơn vị, nhận theo ĐMH thì máy gán `stock_unit_id`, chữ `unit` thành tên chuẩn.

Chạy lại các bộ có dính đơn vị tồn: `*kho*cr810*`, `*quy_doi*`, `*nhan_hang*`, `*kiem_ke*`, trên SQLite và MySQL tạm.
- Kho mã kiểm (`kho_factory`) tạo đơn vị trước mã, nhưng nhiều bài dựng mã và đơn vị trong cùng một lần lưu.
- Agent 4 chạy thử chỉ đọc id: 15 bài gãy. Danh sách ở [ra-plan.md](ra-plan.md) mục 2, nhiều nhất là `test_kho_seri_cum_67_cr810.py`
  (8 bài). Có bước 4 thì phần lớn dự kiến tự hết.
- Bài còn gãy thì sửa bài, không thêm đường dự phòng, và ghi tên bài vào đây khi lập trình xong.
- **Kết quả lập trình (24/12/2026):** có bước 4 thì cả 15 bài gãy tự hết. Chỉ sửa bốn bài, đều do đổi có chủ ý:
  `test_kho_phieu_nhap.py` và `test_kho_ton_ban_dau.py` (câu báo mới *chưa có đơn vị tồn; chọn đơn vị ở màn Sản phẩm*),
  `test_quy_doi_don_vi_ra_dot1_cr810.py::test_n_c...` (đổi id thay cho đổi chữ). Bài thứ tư
  `test_kho_danh_muc.py::test_bu_don_vi...` gãy vì S1, nên bỏ S1 (mục 3 bước 6), không sửa bài.
- Bài 5 trùng khóa so dùng hai tên chỉ khác khoảng trắng (*Hộp lớn*, *Hộp  lớn*): tên chỉ khác dấu thì MySQL chặn bằng khóa duy
  nhất. Không có `order_by(Unit.id)` thì SQLite chọn *Hộp  lớn* (đọc theo chỉ mục tên), bài đỏ.
- `test_quy_doi_don_vi_ra_dot1_cr810.py::test_n_c_ma_doi_don_vi_ton_thi_he_so_cu_bo` viết lại: đổi `stock_unit_id` bằng SQL thẳng,
  thay cho đổi chữ.

Bài thêm ở bản 0.3:

5. Mã nhập với chữ *Hộp* khi danh mục chưa có Hộp (id trống). Thêm đơn vị *Hộp*: mã tự có `stock_unit_id`, chữ thành tên chuẩn,
   lập phiếu được.
6. Mã và đơn vị tạo trong cùng một lần lưu: sau lần lưu, mã có `stock_unit_id`.
7. Ba chỗ ở bước 5 đọc theo id: sửa thẳng chữ `unit` bằng SQL thành tên khác. Hệ số hàng đang về, luật nhận vượt và nhập tồn đầu
   vẫn theo đơn vị của id. Mã id trống thì nhập tồn đầu báo câu mới ngay ở bước kiểm, không đợi tới lúc ghi sổ.
8. Lần lưu không có `Unit` mới thì `_after_flush` không chạy câu truy vấn nào. Đếm câu lệnh, giống bài N1 của bộ đồng bộ.

Chạy thêm bộ kiểm của Sản phẩm có dính `sync_rules` (`*san_pham*`, `*sanpham*`, `*don_vi*`), vì bước 4 sửa tệp của Được.

## 6. Việc và thứ tự

1. A1 chốt chỉ đọc id (xong 24/12/2026).
2. Agent 5 viết trước 4 bài kiểm (xong, đỏ đúng lý do, chưa đẩy). Agent 4 rà bản 0.2 (xong, [ra-plan.md](ra-plan.md)).
3. Bản 0.3: Agent 4 xem lại phần sửa P1-P3. A1 báo Được về bước 4 (`sync_rules.py`) và Agent 3 về `stock_tool.py`.
4. Agent 5 viết thêm bài 5-8 (đỏ), rồi lập trình mục 3 theo thứ tự: bước 4 (nối id) trước, chạy lại 15 bài gãy; rồi bước 1-3, 5, 6.
5. Đẩy erp-v2, A1 dựng dev, Agent 4 rà mã.
6. Lúc lên prod: chạy câu 1 và câu 3 sau migration (plan 261221 mục 8.1 dòng 6); khác 0 thì chạy script sửa dữ liệu (xin xác nhận riêng)
   trước khi mở Kho cho người dùng.
