# Rà plan đơn vị tồn theo id (Agent 4)

| Mục | Nội dung |
|---|---|
| Ngày | 24/12/2026 |
| Người rà | Agent 4 |
| Đối tượng | [plan.md](plan.md) bản 0.1 (Agent 5, 2d9982a28), so mã nguồn erp-v2 2d9982a28 |
| Kết quả | **Đạt hướng (chỉ đọc id), phải sửa plan 3 điểm trước khi lập trình** (P1-P3), nên sửa 3 điểm (S1-S3) |

## 1. Đã soát

- **Tám nơi gọi đủ** (`grep resolve_stock_unit`): `doc_service` 180, `posting_service` 398, `count_service` 118,
  `pack_spec` 145 và 164, `po_receipt_sync` 429, `receiving_service` 587 và 617. Bảng mục 2 của plan ghi sáu tệp,
  đúng tám chỗ gọi.
- `_unit_map` / `unit_by_name` chỉ ba nơi truyền (lưu phiếu, xác nhận, kiểm kê). Đúng.
- Số prod A1 đọc (7.240 mã, 825 có id, 0 không khớp, 6.415 chữ trống) khớp giả định mục 4: lên bản này không chặn mã nào.

## 2. Chạy thử: sửa tạm `resolve_stock_unit` chỉ đọc id, chạy 72 tệp kiểm có dính đơn vị tồn

Sửa tạm ở worktree rồi trả lại, không commit. Kết quả: **16 hỏng, 794 đạt**. Trên mã gốc, các tệp đó chỉ hỏng 1 bài
(`test_script_do_du_lieu_chi_doc`, hỏng sẵn do đường dẫn tệp trong container). Vậy **15 bài gãy do đổi**, trái với dự
kiến *không bài nào phải sửa* ở mục 5.

| Tệp | Bài gãy |
|---|---|
| `test_kho_seri_cum_67_cr810.py` | 8 |
| `test_kho_lo_chon_theo_han_cr810.py` | 2 |
| `test_kho_lo_ra_ma_cum_ab_cr810.py`, `test_kho_lo_ra_ma_cum_c_cr810.py`, `test_kho_nghiem_thu_bo_sung_cr810.py`, `test_kho_kiem_ke_nhe.py` | mỗi tệp 1 |
| `test_quy_doi_don_vi_ra_dot1_cr810.py` | 1 (`test_n_c_ma_doi_don_vi_ton_thi_he_so_cu_bo`) |

Nguyên nhân chính: bài dựng mã và đơn vị **trong cùng một lần lưu**
(`db.add_all([kho, chai, Unit(name="Cái")])`, ví dụ `test_kho_kiem_ke_nhe.py` 498-500, `test_kho_nghiem_thu_bo_sung_cr810.py` 85-86).
`sync_rules._build_lookup` (dòng 63) chỉ đọc đơn vị **đã có trong DB**, nên đơn vị mới trong cùng phiên chưa có id,
mã giữ chữ *Cái* mà `stock_unit_id` trống. Hôm nay Kho tra theo chữ nên vẫn chạy; đổi sang id thì gãy.

## 3. Phải sửa trước khi lập trình

### P1. Mã có chữ mà thiếu id vẫn sinh ra mới, không chỉ là dữ liệu cũ

Mục 4 coi *có chữ, id trống* là rủi ro một lần, sửa dữ liệu trước khi lên là xong. Mã nguồn cho thấy nó sinh ra liên tục:

- **Đơn vị thêm vào danh mục sau mã**: nhập mã từ tệp (`product/controller.py` 327, 377, 393 ghi thẳng chữ cột *ĐVT*),
  `import_tool/po_import.py` 169 tạo mã với chữ đơn vị. Chữ chưa có trong danh mục thì id trống. Sau đó người dùng thêm
  đơn vị vào danh mục: hôm nay Kho nhận ngay, sau khi đổi thì mã vẫn bị chặn cho tới khi ai đó lưu lại mã.
- **Mã và đơn vị tạo cùng một lần lưu** (mục 2 ở trên).

Đề xuất: bộ đồng bộ nối id cho mã khi có đơn vị mới. Sau lần lưu có `Unit` mới (`after_flush`), gán `stock_unit_id`
cho các mã đang trống id mà chữ khớp `normalize_name_key` của tên đơn vị mới. Một chỗ sửa này lo cả hai đường trên.
Không phải đọc chữ dự phòng ở Kho, đúng quyết định của A1.

### P2. Mục 5: thêm bài kiểm cho P1, sửa dự kiến *không bài nào phải sửa*

- Bài 5: tạo mã chữ *Hộp* khi danh mục chưa có *Hộp* (id trống), rồi thêm đơn vị *Hộp*: mã tự có `stock_unit_id`, lập
  phiếu được.
- Bài 6: tạo mã và đơn vị trong cùng một lần lưu: mã có id.
- Có P1 thì phần lớn 15 bài gãy tự hết. Bài còn gãy thì sửa bài, ghi danh sách vào plan.

### P3. Ba chỗ Kho vẫn đọc chữ để tính hoặc quyết định, plan xếp là *chỉ hiện / so tên*

| Chỗ | Đọc chữ để làm gì |
|---|---|
| `incoming_split.py` 62, `stock_factors` | Tính hệ số hàng đang về (số lượng) |
| `rules.py` 466 | Quyết định **chặn** hay chỉ **nhắc** khi nhận vượt lần giao |
| `opening_import.py` 184 | Kiểm mã có đơn vị trước khi nhập tồn đầu |

Hôm nay chữ và id khớp nên kết quả như nhau. Nhưng chạy thử đã thấy chúng lệch nhau: ở
`test_n_c_ma_doi_don_vi_ton_thi_he_so_cu_bo`, khi chữ đổi mà id không đổi, `stock_factors` đọc chữ thấy đổi
còn `previous_factor` đọc id thấy không đổi. Với mã có chữ mà thiếu id, `opening_import` cho qua rồi tới lúc ghi sổ mới
báo lỗi. Đề xuất đổi luôn ba chỗ này sang id trong đợt này:

- `stock_factors`: join `Unit` theo `Product.stock_unit_id`.
- `rules.py`: so với tên của `resolve_stock_unit`.
- `opening_import`: kiểm `product.stock_unit_id`, câu báo dùng chung câu mới ở mục 3.2.

Bài `test_n_c...` viết lại: đổi `stock_unit_id` bằng SQL thẳng thay cho đổi chữ.

## 4. Nên sửa

- **S1.** `product_fill.py` 82 chọn mã cần điền đơn vị theo chữ trống (`not product.unit`). Mã có chữ lạ, id trống thì
  không bao giờ được điền. Nên chọn theo `stock_unit_id` trống.
- **S2.** Câu kiểm 1 ở mục 4 so `LOWER(TRIM())`, còn bộ đồng bộ so `normalize_name_key` (bỏ dấu). Mã chữ *chai* với
  danh mục *Chai*, hay *Thung* với *Thùng*, thì bộ đồng bộ nối được mà câu kiểm không đếm. Không sai hướng (đếm thiếu ít
  hơn đếm thừa), nhưng nên ghi rõ, hoặc thêm câu đếm *có chữ, id trống* không cần khớp danh mục.
- **S3.** `assistant/tools/stock_tool.py` 177 (công cụ AI Kho của Agent 3) hiện `unit.name`, không có thì lấy chữ
  `product.unit`. Sau khi đổi, mã Kho coi là chưa có đơn vị vẫn hiện tên đơn vị. Chỉ ảnh hưởng chữ hiện, nên bỏ đường
  dự phòng này cho khớp.

## 5. Ghi `ensure_stock_unit` và các đường ghi

- `ensure_stock_unit` gán id qua ORM: bộ đồng bộ chép tên vào chữ, chữ và id khớp. Đạt.
- `product_fill`, nhập mã từ tệp, `po_import`, `seed`: ghi chữ qua ORM, bộ đồng bộ tra id. Đạt, trừ hai lỗ ở P1.
- Script ghi thẳng `UPDATE tab_product SET unit` chỉ thấy ở các script kiểm (`kiem_san_pham_p1*`), không có ở đường chạy thật.
  Câu kiểm 2 ở mục 4 đủ để bắt nếu có.

## 6. Xem lại bản 0.3 (2206b5e7e, 24/12)

**Đạt, lập trình được.** P1, P2, P3 và S1-S3 đều đã đưa vào plan đúng như biên bản đề nghị:

- P1: mục 3 bước 4, `_after_flush`, chỉ chạy khi có đơn vị mới hoặc đổi tên.
- P2: mục 5, bài 5-8, có danh sách 15 bài gãy và viết lại `test_n_c`.
- P3: mục 3 bước 5, bảng ba chỗ.
- S2: thêm câu 3 đếm rộng, kèm ghi chú câu 1 hẹp hơn.

Một điểm cần giữ khi lập trình bước 4:

- **Hai đơn vị trùng khóa.** Danh mục có thể có hai đơn vị cùng `normalize_name_key`, ví dụ *Thùng* đã có và người dùng
  thêm *Thung*. `_build_lookup` lấy đơn vị đầu tiên (`setdefault` theo thứ tự đọc). `_after_flush` phải nối mã vào đúng đơn
  vị mà `_build_lookup` sẽ chọn, không phải luôn chọn đơn vị vừa thêm. Nếu không, cùng chữ *thung* mà mã lưu trước và mã lưu
  sau trỏ hai id khác nhau. Có thể thêm vào bài 5 một ca: thêm *Thung* khi đã có *Thùng*.
