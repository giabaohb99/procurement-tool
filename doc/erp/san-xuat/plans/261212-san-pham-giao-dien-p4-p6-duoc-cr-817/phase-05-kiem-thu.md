# Phase 05. Kiểm thử và hướng dẫn sử dụng

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.2 | 14/12/2026 | anh Được (NSU231) | Đã duyệt 14/12/2026; sửa theo rà cổng 2 (B1 đến B9, C1, C6, mục F) | duoc-CR-817-san-pham-giao-dien-dinh-muc-ma-ncc |

Thuộc [kế hoạch](plan.md). Ước lượng 1,5 ngày (bài vitest viết cùng từng phase, phần này tính dựng dữ liệu, ca bấm tay, ảnh, HDSD). Đợt này chỉ là giao
diện: không có bài pytest mới, không đụng backend.

## 1. Cổng

```bash
docker compose exec -T erp npm run typecheck          # 0 lỗi (máy yếu: chạy trên host, tsc trong container dễ hết bộ nhớ)
docker compose exec -T erp npm run lint               # 0 lỗi, cảnh báo không tăng
docker compose exec -T erp npx vitest run src/modules/production
docker compose exec -T erp npx vitest run src/app/router src/shared/constants src/shared/notifications   # vì có route mới
```

Không chạy full vitest (luật 17/09/2026). Không đụng `shared/crud` (quyết 13) nên không chạy khu đó.

## 2. Bài vitest (đặt cạnh tệp, tên `it` tiếng Anh, mock ở `@/core/api`)

| Tệp | Ca phải có (viết để làm nó sai) |
|---|---|
| `utils/decimal-format.test.ts` | `null`, `undefined`, `''` trả `null`; `'abc'`, `'NH-001'` trả nguyên chuỗi; `'0'`, `0`; `'0.000001'` giữ đủ; `'1.500000'` ra `1,5`; `'999999999999.999999'` ra `999.999.999.999,999999` **không sai một chữ số**; `'-0.5'`; `'1e3'`; `factorSentence` thiếu đơn vị |
| `utils/bom-actions.test.ts` | Nháp và **Chờ duyệt đều có *Lên hiệu lực***; Hiệu lực đã mặc định không có *Đặt mặc định*; *Xuất* cần cả `bom.read` lẫn `bom.export`; Hết hiệu lực chỉ còn *Xuất*; trạng thái lạ 0, 99 không nút vòng đời |
| `utils/bom-explode-rows.test.ts` | `getRowId` không trùng khi cùng mã ở hai mã cha, khi dòng không mã, khi hai dòng y hệt; nhãn nhiều vai nối; vai lạ không làm vỡ |
| `utils/supplier-code-actions.test.ts` | Ba trạng thái × `product.write` × `product.approve`; ngưng không có *Đặt mặc định*, *Duyệt*; chỉ có `supplier.read` thì không nút nào |
| `utils/supplier-code-patch.test.ts` | Không đổi gì ra thân rỗng; hệ số trống bị bỏ khóa (không `null`); không bao giờ có `product_id`, `supplier_id`, `stock_condition` |
| `schemas/product-supplier-code-schema.test.ts` | Hệ số 0, âm, 7 số lẻ bị chặn; trống lúc thêm được; mã bên họ 101 ký tự; tình trạng 4 bị chặn |
| `utils/history-change-text.test.ts` | Hai lý do che, lý do lạ, che mà lý do rỗng; bản chụp có `"***"` ra *đã che* kèm câu lý do; bản chụp không che có `"***"` thật thì giữ nguyên; `null` không che ra *(trống)*; ô chữ `NH-001` không bị làm trống; ô kiểu `code` ra nhãn bộ mã |
| `components/product-bom-tab.test.tsx` | Rỗng; tự chọn bản mặc định; mở tab gọi **đúng 1 lượt** `GET /api/boms/{id}` và **0 lượt** `/explode`, `/export`, `/print`; `?bom=` thắng mặc định; `?bom=` trỏ bản thuộc mã khác thì về mặc định; thiếu `bom.approve` không có nút; *Hết hiệu lực* trống lý do không gửi, lý do 201 ký tự bị chặn; `default_lost` ra toast ngay; bấm đúp *Lên hiệu lực* chỉ một lượt gọi; 409 ra câu thử lại; bảng bung không có cột Tên, có số cảnh báo |
| `components/product-supplier-code-tab.test.tsx` | Rỗng; ô tick chỉ ở dòng chờ duyệt; duyệt gửi đúng `ids`; 400 hiện nguyên chuỗi (kể cả chuỗi không có id và chuỗi có *(và 3 lỗi nữa)*), giữ tick; sửa cặp đã duyệt đổi mã bên họ phải hỏi lại; sửa không đổi gì không gọi API; ô tình trạng không có *Chờ kiểm*; câu quy đổi theo hệ số backend trả |
| `components/product-history-timeline.test.tsx` | Câu che đúng lý do; *Xem thêm* gửi `before_id`; trang cuối ẩn nút; `truncated` hiện câu; 404 hiện câu bản ghi không còn; đổi công tắc gửi `views=all`, mặc định gửi `views=none` |
| `hooks/use-boms.test.ts`, `hooks/use-product-supplier-codes.test.ts` | Sau mutation làm mới gốc `allBoms` / `allSupplierCodes` **và** `allProductHistory`; làm mới gốc trúng cả danh sách lẫn chi tiết |
| `pages/supplier-code-approval-page.test.tsx` | Hai câu rỗng khác nhau; đổi bộ lọc về trang 1; duyệt gửi id của trang đang xem; có `product.approve` mà thiếu cả hai khóa đọc thì hiện câu thiếu quyền và **không gọi** API danh sách |
| `config/product-detail-tabs.test.tsx` | Chỉ `product.read`: không có tab Định mức, Mã nhà cung cấp; chỉ `supplier.read`: có Mã nhà cung cấp, không có Định mức; `bom.read`: có cả hai; hai tab cũ vẫn đứng trước ba tab mới |
| `routes.test.ts` (**tạo mới**) | Thiếu `product.approve` không thấy mục *Duyệt mã nhà cung cấp*; có thì thấy |

## 3. Dữ liệu cho ca bấm tay (local)

Chưa có dữ liệu định mức và cặp mã trên local. Dựng bằng API dưới tài khoản admin (không chèn thẳng cơ sở dữ liệu, không gõ chữ tiếng Việt qua
`mysql -e`):

1. Chọn hai mã có `stock_unit_id`: một thành phẩm X, một bán thành phẩm Y (ruột). `POST /api/boms` cho Y, `PUT .../lines` hai dòng nguyên liệu (vai 9),
   `activate`, `set-default`.
2. `POST /api/boms` cho X, `PUT .../lines` gồm chai, nắp, nhãn, một dòng ruột trỏ Y (`component_bom_id`), một dòng chưa có mã; `activate`, `set-default`.
   `revise` ra bản 2 nháp, sửa một lượng. Có đủ: hai bản, một nháp, cảnh báo, hai tầng để bung.
3. Cặp mã của X: ba cặp ở hai nhà cung cấp; duyệt một, ngưng một; thêm một cặp cùng nhà cung cấp, cùng mã bên họ với cặp đã duyệt nhưng ở mã khác để
   có ca xung đột khi duyệt.
4. Tài khoản: admin (đủ quyền); một tài khoản chỉ có `product.read`; một tài khoản Thu mua (`supplier.read`, `product.write`); một tài khoản có
   `product.approve` (Quản lý thu mua); một tài khoản tạm có `product.approve` mà bỏ `supplier.read`, `bom.read` (ca M13, trả quyền sau khi thử). Mở
   phiên bằng cách đã ghi ở bộ nhớ *thử API local dưới tên người khác*; đăng nhập giới hạn 10 lượt mỗi phút. Admin local có thể thiếu khóa mới (`bom`)
   nếu seed chưa đồng bộ: chạy lại seed hoặc gán ở màn Phân quyền trước khi thử.

## 4. Ca bấm tay trên trình duyệt (http://localhost:8083)

Mọi ca chụp ảnh khổ 1440. Khổ 390 **chỉ chụp ca đại diện** (D9, M12, M14, L7), dùng giả lập thiết bị, **không** kéo cửa sổ (kéo cửa sổ kẹt ở khoảng
500px). Ảnh lưu `reports/anh-<ca>-<khổ>.png`, không commit. Ghi kết quả từng ca vào `reports/ket-qua-bam-tay.md`.

| Ca | Người | Làm | Mong đợi |
|---|---|---|---|
| D1 | chỉ `product.read` | Mở mã X, gõ `?tab=bom` | Không có tab Định mức, rơi về Thông tin |
| D2 | admin | Mở tab Định mức của X, xem tab Network | Bản mặc định được chọn, đủ dòng, cảnh báo, dòng ruột là link; đúng 1 lượt `GET /api/boms/{id}`, không có `/explode` |
| D3 | admin | Bấm link dòng ruột | Sang mã Y, đúng bản của Y |
| D4 | admin | *Lên hiệu lực* bản 2 (bản thay), bấm đúp nhanh | Hộp nói bản cũ hết hiệu lực; một lượt gọi; bản 2 *Hiệu lực*, bản 1 hết hiệu lực |
| D5 | admin | *Đặt mặc định* một bản hiệu lực chưa mặc định | Bản mặc định cũ thôi mặc định |
| D6 | admin | *Hết hiệu lực* bản mặc định, để trống rồi ghi lý do | Trống không gửi được; có lý do thì đổi trạng thái, toast mất mặc định hiện ngay |
| D7 | admin | Bung 1000, một tầng rồi mọi tầng; thử 0 và 1000000001 | Có tầng 2 từ Y, không cột Tên, cảnh báo ở khối chung; 0 và quá trần bị chặn ở ô |
| D8 | admin | *Xuất Excel* | Tải tệp tên bắt đầu `dinh-muc-<mã bản>`, đuôi `.xlsx` |
| D9 | admin | Khổ 390 | Thẻ thay bảng, nút không tràn ngang |
| D10 | admin | Bản ở trạng thái Chờ duyệt (dựng qua API nếu có đường, không thì bỏ ca và ghi lý do) | Có nút *Lên hiệu lực* |
| M1 | chỉ `product.read` / Thu mua | Mở mã X | Không tab / có tab Mã nhà cung cấp kèm nút ghi |
| M2 | Thu mua | Thêm cặp, để trống hệ số | Cặp *Chờ duyệt*, hệ số tự tính, câu quy đổi đúng chiều |
| M3 | Thu mua | Thêm trùng cặp | Câu lỗi 400 của backend |
| M4 | Thu mua | Sửa mã bên họ của cặp đã duyệt; đổi đơn vị mà không đụng hệ số | Hỏi lại, lưu xong về *Chờ duyệt*; báo hệ số sẽ tính lại, câu quy đổi theo số mới |
| M5 | Thu mua | Mở sửa rồi lưu không đổi | Báo *Không có gì thay đổi*, không có lượt gọi |
| M6 | Thu mua | Cặp đã ngưng: sửa, rồi *Mở lại* | Ba ô then chốt chỉ xem; mở lại về *Chờ duyệt* |
| M7 | Thu mua | *Ngưng* kèm ghi chú | Ghi chú đứng đầu dạng *Ngưng: …* |
| M8 | Thu mua | Xóa cặp mặc định | Cặp kế tiếp nhận mặc định |
| M9 | Quản lý thu mua | Tick hai cặp (một xung đột), *Duyệt* | Hộp hiện nguyên chuỗi lỗi, không cặp nào được duyệt, tick giữ nguyên; gỡ cặp xung đột rồi duyệt được |
| M10 | Thu mua | Gõ thẳng `/production/supplier-codes/pending` | Trang cấm, không có mục menu |
| M11 | Quản lý thu mua | Màn duyệt: lọc nhà cung cấp, tìm, đang ở trang 2; duyệt một lô có cặp ngoài phạm vi duyệt (nếu dựng được) | Về trang 1; câu rỗng theo bộ lọc khác câu không có gì; lô ngoài phạm vi hiện câu *Không có cặp mã id N*, giữ tick |
| M12 | Quản lý thu mua | Khổ 390 tab và màn duyệt | Thẻ, ô tick dùng được |
| M13 | tài khoản tạm (`product.approve`, thiếu hai khóa đọc) | Mở màn duyệt | Câu thiếu quyền, không có lượt gọi danh sách |
| M14 | Thu mua | Khổ 390, mở hộp thêm cặp | Hộp một cột, nút không tràn, ô chọn mở được |
| L1 | admin | Tab Lịch sử thay đổi của X | Mục mới nhất trước, *Xem thêm* ra mục cũ hơn |
| L2 | chỉ `product.read` | Cùng tab | Ô định mức hiện *Không đủ quyền xem*, dòng thêm định mức hiện *đã che*; **không thấy** dòng thay đổi của cặp mã (bị bỏ hẳn) |
| L3 | admin | Mục ghi từ P4 đến P6 trước khi đổi cách che | *Không lưu giá trị (ghi trước 12/2026)* nếu có |
| L4 | admin | Mở tab Định mức rồi bật *Hiện lượt xem công thức* | Thấy lượt xem vừa ghi, tắt thì ẩn |
| L5 | admin | Khối lịch sử của bản trong tab Định mức, sau D4 đến D6 | Thấy lượt lên hiệu lực, đặt mặc định, hết hiệu lực; tab Lịch sử đang mở cũng đã tải lại |
| L6 | Thu mua | Tab lịch sử sau M2 đến M8 | Thấy câu và dòng thay đổi của cặp mã (có `supplier.read`) |
| L7 | admin | Khổ 390 | Ô đổi xuống dòng, không tràn |

`truncated` (quá 2.000 dòng thay đổi một trang) không dựng được bằng tay hợp lý: chỉ kiểm bằng vitest.

## 5. Hướng dẫn sử dụng

- Viết theo skill `viet-hdsd`: một bài *Định mức và mã nhà cung cấp trên trang sản phẩm* (ba tab, màn duyệt, câu che trong lịch sử). Ghi rõ: mọi nút
  trong ba tab **tự lưu ngay**, nút *Lưu* trên đầu trang chỉ dùng cho tab Thông tin. Script `backend/scripts/seed_help_san_pham_dinh_muc_ma_ncc_cr817.py`
  (có `--dry-run` thật, soát `grep dry` trước khi chạy).
- Soát chữ trên local; **chạy trên dev khi `feature-product` gộp `erp-v2`** (quyết 14), kèm `reindex_help_rag.py`. P9 viết lại khi thay màn.

## 6. Sổ

Khi xong: sửa dòng duoc-CR-817 ở `doc/tai-lieu-ky-thuat/change-log.md`, ghi mục `nhat-ky-task.md` (câu tiếng Việt trọn ý, mã mục duy nhất), sửa cột *Ai
gọi* của các đường ở `api.md` (chạy lại `dung_bang_api.py`, cột tự dò sẽ thấy frontend-v2), sửa dòng P9 ở `san-pham/README.md` ghi phần đã làm sớm.

## 7. Xong khi

Ba cổng xanh; mọi ca D, M, L đạt có ảnh (1440 mọi ca, 390 ca đại diện); HDSD soát trên local; sổ đã ghi.
