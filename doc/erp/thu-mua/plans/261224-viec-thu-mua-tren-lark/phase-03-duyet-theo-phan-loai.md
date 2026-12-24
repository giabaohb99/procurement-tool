# Phase 03: Duyệt YCMH và YCBG theo phân loại sản phẩm (việc A)

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 1 | 24/12/2026 | NSU231 | Nháp, chờ câu 1 và 2 | Cấp khi làm |

**Ưu tiên:** P1. **Công sức:** lớn. **Chặn bởi:** chốt luật phiếu lẫn phân loại.

## Luật đề nghị

1. Mỗi cặp (tài khoản, vai trò) có thêm ô **Chỉ duyệt phân loại**. Trống là không giới hạn, nên mọi người đang dùng không đổi gì.
2. Có chọn thì người đó chỉ duyệt được phiếu có ít nhất một dòng và **mọi dòng** thuộc các loại đã chọn.
3. Phiếu lẫn loại, dòng trống phân loại, phân loại lạ: **không** duyệt được. Trưởng bộ phận chung duyệt cả phiếu. Không tách phiếu, không duyệt từng dòng.
4. Giới hạn áp cho mọi thao tác dùng quyền Duyệt: duyệt, trả về, từ chối, điều phối, giao việc. **Không** thu hẹp quyền Xem.
5. Nhiều vai trò là phép cộng: chỉ cần một vai trò duyệt không giới hạn là duyệt được hết. Người duyệt bao bì phải **không** giữ thêm vai trò như vậy.
6. ĐMH không nằm trong yêu cầu, không áp.

Hướng bị loại: duyệt từng dòng (đổi vòng đời hai chứng từ, thông báo, bản in, chuyển ĐMH) và chỉ ẩn nút (gõ thẳng API vẫn lọt).

## Nơi khai và luồng dữ liệu

Dùng lại `tab_user_scope`, chiều mới `dim = "item_group"`, `value` là id phân loại. Không cần migration, không dùng tên trong cấu hình.

Màn **Phân quyền tài khoản** v2 → `PUT /api/users/{id}/roles/{rid}/scope` → `tab_user_scope` → `get_perm_profile` → `scope_condition(..., "approve")`
→ mọi đường duyệt, bóng đếm, bộ lọc *Chờ tôi duyệt*, trợ lý AI. Dòng phiếu lưu **tên** phân loại nên điều kiện SQL đổi id thành tên qua `tab_item_group`.

## Bẫy phải xử lý

| Bẫy | Hậu quả | Cách chặn |
|---|---|---|
| `core/auth.py:220` và `user/service.py:360` coi chiều lạ là phòng ban | Id phân loại bị hiểu là id phòng, **mở rộng quyền** | Thêm nhánh rõ ràng; chiều không biết thì bỏ qua và ghi cảnh báo |
| Lùi mã khi dữ liệu mới còn đó | Mã cũ gặp đúng bẫy trên | Lùi theo thứ tự ở cuối tệp |
| `set_user_scope` xóa hết rồi ghi lại; client cũ không gửi ô mới | Mất giới hạn khi lưu | Trường mới `None` là giữ, `[]` là xóa giới hạn |
| Công cụ AI cấp tài khoản so nguyên bộ phạm vi (`account_setup_tool.py:398`) | Ghi thừa, hoặc xem trước thiếu giới hạn | So sau khi bỏ `None`; hiện giới hạn trong xem trước |
| YCBG mở thêm cho trưởng bộ phận được chọn đích danh (`survey_request/controller.py:28`) | Người bị giới hạn lọt qua cửa phụ | AND giới hạn phân loại vào cửa phụ khi hành động là `approve` |
| Danh sách người duyệt luôn cộng Trưởng bộ phận | Chọn được người không bấm duyệt nổi | Bỏ người này nếu họ bị giới hạn và phiếu không khớp |
| Phiếu tạo mới chưa có dòng trong DB | Người duyệt bao bì không hiện để chọn | Gửi các phân loại đang nhập; dựng dòng tạm trong savepoint |
| Chuông gửi mọi người vai trò trưởng phòng | Báo người không duyệt được | Lọc người nhận theo giới hạn phân loại |

## Các bước

1. **Lõi máy chủ.** Viết một hàm điều kiện dùng chung, chỉ áp cho `purchase_request`, `survey_request` với `approve`: EXISTS dòng phiếu và NOT EXISTS dòng ngoài danh sách. Gắn trong `_grant_scope_condition` theo **từng vai trò**. Danh sách có khai nhưng rỗng do phân loại không còn: chặn.
2. **Cấu hình.** Thêm `item_groups` vào `ScopeUpdate` và đọc, ghi phạm vi. Kiểm id tồn tại, loại trùng, có trần số mục; xóa bộ nhớ đệm quyền như hiện nay; ghi nhật ký.
3. **Chọn và gửi duyệt.** Truyền phân loại của form vào API ứng viên; kiểm lại từ dòng **đã lưu** ở cả hai đường `/submit`. Không còn ai duyệt được thì báo rõ: chọn trưởng bộ phận chung hoặc tách phiếu. Với YCBG chỉ thêm kiểm giới hạn phân loại, không siết các ca khác.
4. **Thông báo.** Lọc người nhận của hai chứng từ, vẫn giữ người được chọn hợp lệ.
5. **Giao diện v2.** Ô chọn nhiều phân loại trong hộp phạm vi; câu tóm tắt và cảnh báo khi một vai trò khác làm mất giới hạn. Màn YCMH, YCBG tải lại ứng viên khi phân loại dòng đổi; nút bám cờ hoặc phạm vi máy chủ.
6. **Tài liệu và cấu hình thật.** Quản trị chọn danh sách bao bì trong danh mục phân loại, không viết cứng tên trong mã.

## Tệp sửa

- `backend/app/core/auth.py`, `scoping.py`, `approver_candidates.py`.
- `backend/app/modules/user/schema.py`, `service.py`; `notification/service.py`; `assistant/tools/account_setup_tool.py`.
- `purchase_request/controller.py`; `survey_request/controller.py`, và `serializer.py` nếu cần cờ `can_approve` cho YCBG.
- v2: `system/components/user-scope-dialog.tsx`, `system/utils/scope-summary.ts`, `hr/types/user-account.ts`; trong `procurement/`: `api/approver-candidates-api.ts`, `hooks/use-approver-candidates.ts`, hai trang chi tiết YCMH, YCBG.
- v1: không thêm tính năng. Người duyệt bao bì chọn được sau khi phiếu đã lưu; quyền vẫn do cùng máy chủ gác.

## Bài kiểm: tệp mới `test/backend/test_duyet_theo_phan_loai_<mã CR>.py`

Chạy cho **cả YCMH và YCBG**, gọi thẳng API, không chỉ hàm phụ:

- [ ] Toàn bao bì: duyệt được. Lẫn nguyên liệu, trống loại, loại lạ, không dòng: bị chặn, trạng thái không đổi.
- [ ] Cùng giới hạn áp cho trả về, từ chối, điều phối, giao việc; quyền Xem không đổi.
- [ ] Phân loại đúng nhưng khác phòng, khác công ty: vẫn bị phạm vi cũ chặn.
- [ ] Không giới hạn: hành vi y cũ. Hai vai trò: đúng phép cộng.
- [ ] YCBG chọn đích danh người bị giới hạn: phiếu lẫn vẫn bị chặn.
- [ ] Lưu từ client cũ không mất giới hạn; đổi giới hạn có hiệu lực ngay; id phân loại không thành id phòng.
- [ ] Ứng viên lúc tạo, lúc sửa chưa lưu, lúc gửi duyệt cùng một kết quả; savepoint không để lại phiếu hay dòng tạm.
- [ ] Bóng đếm, *Chờ tôi duyệt*, trợ lý AI và chuông khớp quyền thật.

Chạy lại: `test_pham_vi_khai_du_b07`, `test_pham_vi_luat_bat_bien`, `test_nguoi_duyet_chon_duoc_cr552`, `test_nguoi_duyet_theo_phong_xu_ly_cr803`, `test_loc_duyet_cua_toi_cr821`, `test_bong_dem_cho_duyet_menu_cr723`, `test_assistant_account_setup_tool`, `test_luong_duyet_thu_mua`. Kiểm câu SQL trên MySQL vì so chữ khác SQLite. v2: vitest `system` và `procurement`.

Thử tay với ba tài khoản: người lập, duyệt bao bì, trưởng bộ phận chung; gồm phiếu lẫn bị sửa thêm dòng rồi gửi lại.

## Rủi ro và lùi

| Rủi ro | Mức | Cách giảm |
|---|---|---|
| Lọt duyệt qua cửa phụ | Vừa x Cao | Điều kiện chung ở lõi, bài kiểm API cho từng cửa |
| Người có thêm vai trò rộng nên giới hạn vô hiệu | Cao x Cao | Cảnh báo ở màn cấu hình, thử bằng chính tài khoản thật |
| Phiếu lẫn không ai duyệt | Vừa x Cao | Chặn từ lúc gửi, giữ một người duyệt chung |

Triển khai: đưa mã lên khi chưa ai có giới hạn, chạy bài kiểm, rồi mới khai một tài khoản. **Lùi:** thu hồi quyền Duyệt của tài khoản bị giới hạn → xóa dòng
`dim = "item_group"` bằng script có sao lưu → xóa đệm quyền → mới hoàn mã. Không được hoàn mã trước. Giữ bản ghi sao lưu để khai lại.
