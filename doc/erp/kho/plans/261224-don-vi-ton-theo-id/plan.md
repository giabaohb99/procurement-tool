# Kho đọc đơn vị tồn theo `stock_unit_id` của Sản phẩm

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.1 | 24/12/2026 | NSU209 (Agent 5 viết) | Thay bằng 0.2 | bao-CR-810, duoc-CR-809 |
| 0.2 | 24/12/2026 | NSU209 (Agent 5, A1 chốt) | A1 chốt chỉ đọc id; số prod ở mục 4; chờ Agent 4 rà với mã nguồn rồi mới lập trình | bao-CR-810, duoc-CR-809 |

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

## 3. Đổi gì

1. `resolve_stock_unit` đọc `product.stock_unit_id`: trống thì trả None, có thì trả `Unit` theo id.
   - Bảng tra hàng loạt `_unit_map` đổi sang theo id (`{id: Unit}`). Tham số `unit_by_name` đổi tên thành `units`; chỉ ba nơi
     truyền nó (lưu phiếu, xác nhận, kiểm kê).
2. Câu báo khi mã chưa có đơn vị (ở lưu phiếu, kiểm kê) đổi thành: *mã X chưa có đơn vị tồn; chọn đơn vị ở màn Sản phẩm trước khi
   lập phiếu*.
3. `ensure_stock_unit` (tự điền đơn vị từ ĐMH) gán `product.stock_unit_id = unit.id` thay cho `product.unit = unit.name`.
   - Bộ đồng bộ tự chép tên vào chữ, nên kết quả như cũ.
   - Lý do đổi: gán bằng id thì không phụ thuộc vào việc tra lại theo chữ.

**Phương án A1 chốt 24/12/2026: chỉ đọc id, không đọc chữ dự phòng.**

- Cách khác là đọc id trước, id trống thì tra theo chữ như cũ (dự phòng). Cách này an toàn hơn với dữ liệu lệch, nhưng vẫn giữ lại
  đúng chỗ đọc chữ mà việc này muốn bỏ.
- Dữ liệu dev không có mã nào lệch (mục 4). Nếu prod có, sửa dữ liệu trước khi lên bản này, không giữ đường dự phòng.

**Không đổi trong đợt này.** Các chỗ dưới đây chỉ đọc chữ để hiện hoặc so tên; chữ luôn là tên chép của id nên vẫn đúng. Gom vào
đợt sau nếu A1 muốn bỏ hẳn cột chữ:

- Hiện tên đơn vị: `stock_matrix.py` (180, 796), `item_detail.py` (405), `item_flow.py` (105), `report_controller.py` (259).
- So tên: `rules.py` (466, đơn vị ĐMH bằng đơn vị tồn không), `incoming_split.py` (62, hệ số hàng đang về).
- Kiểm có chữ: `opening_import.py` (184).
- Ghi chữ: `product_fill.py` (điền đơn vị cho mã mới từ ĐMH). Ghi qua ORM nên bộ đồng bộ tự gán id.

## 4. Ảnh hưởng dữ liệu

Rủi ro duy nhất: một mã có chữ `unit` nhưng `stock_unit_id` trống. Ví dụ đơn vị được thêm vào danh mục sau lần lưu cuối của mã: bộ
đồng bộ không quay lại điền id cho các mã cũ.

- Hôm nay Kho vẫn tra ra theo chữ. Sau khi đổi, mã đó bị báo chưa có đơn vị tồn khi lập phiếu.
- Mã có chữ lạ, không khớp danh mục, thì cả hôm nay lẫn sau khi đổi đều không có đơn vị: không đổi gì.

Câu kiểm, chỉ đọc:

```sql
-- 1. Có chữ, id trống, mà chữ khớp một đơn vị trong danh mục (các mã sẽ bị chặn sau khi đổi)
SELECT COUNT(*) FROM tab_product p JOIN tab_unit u ON LOWER(TRIM(u.name)) = LOWER(TRIM(p.unit))
WHERE p.stock_unit_id IS NULL AND TRIM(p.unit) <> '';
-- 2. Có id nhưng chữ khác tên đơn vị (bộ đồng bộ bị đi vòng, ví dụ script UPDATE thẳng)
SELECT COUNT(*) FROM tab_product p JOIN tab_unit u ON u.id = p.stock_unit_id
WHERE LOWER(TRIM(u.name)) <> LOWER(TRIM(p.unit));
```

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
- Kho mã kiểm (`kho_factory`) tạo đơn vị trước mã, nên bộ đồng bộ đã gán id; dự kiến không bài nào phải sửa.
- Bài nào dựng mã chỉ có chữ thì sửa bài, không thêm đường dự phòng.

## 6. Việc và thứ tự

1. A1 duyệt bản này (chọn chỉ đọc id, hay đọc id kèm chữ dự phòng).
2. Agent 5 viết trước 4 bài kiểm mục 5 (đỏ), chưa sửa máy chủ. Agent 4 rà bản này với mã nguồn.
3. Agent 4 đạt thì Agent 5 lập trình mục 3, đẩy erp-v2, A1 dựng dev. Agent 4 rà mã.
4. Lúc lên prod: chạy câu 1 sau migration (plan 261221 mục 8.1 dòng 6); khác 0 thì chạy script sửa dữ liệu (xin xác nhận riêng)
   trước khi mở Kho cho người dùng.
