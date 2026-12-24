# Phase 02: Nhập Excel phòng ban (việc E)

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 1 | 24/12/2026 | NSU231 | Nháp | Cấp khi làm |

**Ưu tiên:** P1 vì đang có đường mất dữ liệu. **Công sức:** nhỏ. **Chặn bởi:** không.

## Luật sau khi sửa

| Ô trong file | Kết quả khi cập nhật |
|---|---|
| Không có cột | Giữ giá trị cũ (như hiện tại) |
| Trống | **Giữ giá trị cũ** (hiện đang xóa) |
| Cờ xóa ở trưởng bộ phận | Xóa trưởng bộ phận |
| Mã không tìm thấy | **Giữ giá trị cũ**, ghi dòng cần rà soát (hiện đang xóa) |

Cờ xóa: giữ `__/empty_value/__` đang dùng và nhận thêm đúng chữ `_EMPTY_VALUE_` như yêu cầu Lark, **chỉ với Phòng ban**. Hai cách viết, một chỗ nhận biết.

## Cách làm

1. `backend/app/modules/import_tool/catalog_import.py`:
   - bỏ trường `parent` khỏi bộ nhập Phòng ban; file cũ còn cột thì bỏ qua, không đụng phòng cấp trên đang có;
   - thêm cờ adapter `blank_keeps` và `empty_aliases`, chỉ bật cho Phòng ban; tạo mới vẫn dùng giá trị mặc định;
   - cờ xóa ở cột bắt buộc vẫn báo lỗi dòng; cờ không phân biệt khoảng trắng đầu, cuối;
   - thêm `template_notes`: ô trống là giữ, cờ để xóa, trưởng bộ phận nhập **mã nhân viên**;
   - khi ghi công ty hay trưởng bộ phận, kiểm và đồng bộ `DepartmentCompany` giống `department/service.py`, kể cả lúc hoàn tác. Dùng lại hàm có sẵn, không chép luật.
2. `backend/app/modules/department/service.py`: chỉ mở tên dùng chung cho hai hàm kiểm và đồng bộ nếu cần.
3. `backend/app/modules/export_log/registry.py`: bỏ cột phòng cấp trên ở bản xuất Phòng ban để khớp mẫu nhập.

**Không làm:** không xóa `tab_department.parent`. Sơ đồ tổ chức (`org_chart_controller.py:93`) và tìm người duyệt (`approver_resolver.py:250`) đang đọc; màn chi tiết phòng vẫn sửa được.

## Kiểm (`test/backend/test_import_catalog.py`, `test_export_data.py`)

- [ ] Ô trống, mã lạ, thiếu cột: trưởng bộ phận cũ còn nguyên.
- [ ] Hai cách viết cờ đều xóa đúng ô; ở cột Mã, Tên thì báo lỗi dòng.
- [ ] File cũ có cột phòng cấp trên nhập được, phòng cấp trên không đổi.
- [ ] Chạy thử không ghi; ghi thật rồi hoàn tác trả lại cả phòng lẫn `DepartmentCompany`.
- [ ] Sửa bài xuất rồi nhập lại (dòng 382) theo bộ cột mới.
- [ ] Danh mục khác, nhất là Nhân sự và Công ty, giữ nguyên hành vi.

Thử tay: tải mẫu → thấy hướng dẫn → chạy thử → ghi → hoàn tác. Tạo phiếu ở phòng vừa đổi, xem đúng trưởng bộ phận.

## Rủi ro và lùi

| Rủi ro | Mức | Cách giảm |
|---|---|---|
| Có người đang dùng ô trống để xóa | Vừa x Vừa | Ghi rõ trong mẫu và bài HDSD; chỉ đổi Phòng ban |
| Đổi trưởng bộ phận làm đổi người duyệt phiếu sau | Vừa x Cao | Bắt chạy thử, kiểm người thuộc công ty, có hoàn tác |

Lùi: hoàn commit, dùng nút hoàn tác của lô nếu dữ liệu đã nhập sai. Không có migration.
