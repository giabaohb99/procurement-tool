# Phase 01: thẻ Pháp lý nói rõ hồ sơ được chọn

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 1.0 | 24/12/2026 | anh Được (NSU231) | Nháp | chưa cấp số |

Ưu tiên P2, chưa làm. Nền: [plan.md](plan.md), [nghien-cuu.md](nghien-cuu.md) mục 5 và 6.

## 1. Nội dung màn

### Dòng tóm tắt khi thẻ đóng

| Trường hợp | Dòng hiện |
|---|---|
| Chưa gắn tên | *Chưa gắn tên pháp lý* |
| Bán thành phẩm chưa gắn tên | *Ruột dùng chung nhiều tên thì để trống, xem ở thành phẩm* |
| Một hồ sơ | *Tên thử A 5SC* · nhãn **Còn hạn** |
| Nhiều hồ sơ, không có gì cần xem | *Tên thử A 5SC* · **Còn hạn** theo hồ sơ số 2 |
| Nhiều hồ sơ, còn hồ sơ cần xem | *Tên thử A 5SC* · **Còn hạn** theo hồ sơ số 2 · *1 hồ sơ khác cần xem* (màu cảnh báo) |
| Hồ sơ được chọn đã ngưng kinh doanh | thêm *(ngưng kinh doanh)* hoặc *(ngưng sử dụng)* sau số hồ sơ |
| Không hồ sơ nào áp dụng | *Tên thử A 5SC* · **Chưa có hồ sơ áp dụng** |
| Đang tải, lỗi | khung chờ; *Không kiểm được, thử tải lại* |

Nhãn tay chỉ thêm vào dòng này khi là *Thiếu giấy tờ*. Điện thoại: tên một hàng, nhãn và phần còn lại xuống hàng dưới.

**Hồ sơ khác cần xem** = hồ sơ áp dụng cho mã, *đang kinh doanh*, không phải hồ sơ được chọn, tình trạng sắp hết hạn, thiếu ngày, đang gia hạn hoặc hết hạn.

### Bên trong thẻ

```text
Tên pháp lý   Tên thử A 5SC                       [Bỏ tên] [Đổi sang tên khác]
Tình trạng giấy tờ   Còn hạn                      Trạng thái pháp lý  Đủ  Đổi
  Theo hồ sơ số 2, hồ sơ tốt nhất áp dụng cho mã này.
  Chưa xét công ty và nơi gia công.
Hồ sơ của tên này
  Hồ sơ số 1 · Đang kinh doanh · Thuê tên độc quyền              Hết hạn  >
    Bên nhận thuê tên: Công ty X · Áp dụng cho mọi mã của tên
    Ủy quyền UQ-1 hạn 01/03/2028 · Thông báo hợp quy TB-1 hạn 01/10/2026 (hết hạn)
  Hồ sơ số 2 · Đang kinh doanh · Thuê tên độc quyền  [Đang dùng để tính]  Còn hạn  >
    Bên nhận thuê tên: Công ty Y · Chỉ áp dụng: thương hiệu B
```

- Hồ sơ giữ thứ tự số. Từng giấy không còn hạn có chữ tình trạng, không chỉ dùng màu.
- *Đang dùng để tính* chỉ hiện khi có từ hai hồ sơ. Câu *Chưa xét công ty và nơi gia công* chỉ hiện khi có hồ sơ giới hạn hai chiều đó.
- Khi nhãn không phải *Còn hạn*, giữ câu cảnh báo nói rõ giấy nào của máy chủ.
- Nút *Đổi tên* thành *Đổi sang tên khác*, để không nhầm với sửa chữ của tên.

## 2. Tệp

| Tệp | Việc |
|---|---|
| `backend/app/modules/legal_name/legal_check.py` | `LegalCheck` thêm `decided_record_id`, lấy từ `best_rec` đã có trong `_assemble`; chỉ trả khi `detail=True` |
| `frontend-v2/src/modules/production/types/legal.ts` | `LegalCheckResult` thêm `decided_record_id?: number \| null` |
| `frontend-v2/src/modules/production/utils/product-legal-summary.ts` (tạo) | Hàm thuần: tìm hồ sơ được chọn, đếm hồ sơ cần xem |
| `frontend-v2/src/modules/production/components/product-legal-summary.tsx` (tạo) | Dòng tóm tắt, dùng `useLegalCheck` |
| `product-legal-tab.tsx`, `product-legal-record-list.tsx` | Nội dung mục 1; tab gọi thêm `useLegalName` |
| `test/backend/test_san_pham_p3_kiem_phap_ly_cr812.py`, `product-legal-tab.test.tsx`, bài kiểm của tệp mới | Mục 4 |
| `seed_help_san_pham_man_hinh_cr824.py`, `chuc-nang/19-huong-dan-san-pham-man-hinh-p9.md`, `tai-lieu-ky-thuat/api.md` | Sửa sau khi người đang sửa đã commit |

Không sửa `product-detail-tabs.tsx`: tệp đó thuộc kế hoạch gom thẻ.

## 3. Các bước

- [ ] Thêm `decided_record_id`, giữ nguyên một truy vấn. Không có hồ sơ được chọn thì trả `null`.
- [ ] `_drop_processor_contract_docs` ở `processor_check` tính lại hồ sơ sau khi bỏ giấy: để trường mới là `None`, không chép id cũ.
- [ ] Viết hàm thuần và bài kiểm trước, rồi dòng tóm tắt.
- [ ] Sửa thẻ và danh sách hồ sơ. Ghép bên, phạm vi theo **id hồ sơ**. `useLegalName` lỗi thì bỏ dòng phụ, thẻ vẫn chạy.
- [ ] Cập nhật bài hướng dẫn, `api.md`, sổ nhật ký; đẩy bài hướng dẫn theo quy trình của nhánh.

## 4. Bài kiểm

| Loại | Ca |
|---|---|
| Backend | Hồ sơ 1 hết hạn, 2 còn hạn: id của 2. Hai hồ sơ bằng nhau: số nhỏ hơn. Không giấy hoặc không áp dụng: `null`. Không `detail`: không có khóa mới. Số truy vấn vẫn là một. Bài C24 của nơi gia công vẫn xanh |
| Hàm thuần | Không đếm hồ sơ được chọn, hồ sơ không áp dụng, hồ sơ ngưng kinh doanh, hồ sơ không giấy; đếm đủ bốn tình trạng cần xem |
| Màn | Đủ tám trường hợp ở mục 1; một hồ sơ thì không có *Đang dùng để tính*; `useLegalName` lỗi vẫn thấy nhãn; người thiếu `legal_name.write` không thấy nút; mở thẻ chỉ gọi kiểm pháp lý một lần |
| Thử tay | Ba mã ở local: một hồ sơ, nhiều hồ sơ đều tốt, nhiều hồ sơ lẫn hết hạn; máy tính và điện thoại |

Chạy: hai tệp pytest liên quan (`test_san_pham_p3_kiem_phap_ly_cr812.py`, `test_hop_dong_giay_phep_gia_cong_cr818.py`), ruff, typecheck, lint, vitest của `src/modules/production`.

## 5. Bảo mật, rủi ro

- Người thiếu `legal_name.read` không thấy thẻ, không thấy dòng tóm tắt và không phát sinh lượt gọi.
- Dòng tóm tắt cần kết quả kiểm ngay khi mở trang nên thêm một lượt gọi mỗi lần xem mã; thẻ mở ra dùng lại kết quả đó. Bên và phạm vi chỉ tải khi mở thẻ.
- Bên nhận thuê có thể là nhiều dòng: nối bằng dấu phẩy; trống thì không vẽ.

## 6. Xong khi

Mọi ca ở mục 4 đạt; với mã có hồ sơ 1 hết hạn và hồ sơ 2 còn hạn, dòng đóng hiện đúng *Còn hạn theo hồ sơ số 2 · 1 hồ sơ khác cần xem*.
