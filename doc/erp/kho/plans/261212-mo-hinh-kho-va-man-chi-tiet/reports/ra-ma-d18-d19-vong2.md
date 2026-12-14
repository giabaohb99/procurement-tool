# Rà mã độc lập vòng 2: D18, D19 sửa theo bản rà vòng 1 (bao-CR-810)

| | |
|---|---|
| Bản | 1.0 |
| Ngày | 14/12/2026 |
| Người phụ trách | agent rà mã (độc lập; chỉ đọc mã, không sửa, không commit) |
| Trạng thái | Hiệu lực |
| CR liên quan | bao-CR-810 |

Phạm vi: commit `a0f19273d` (đầu `origin/erp-v2` là merge `7109791c6`, không đổi thêm tệp Kho). Cây chung đang ở `306913a91`
nên bản rà dựng riêng bằng `git archive a0f19273d` ra thư mục tạm, chạy trong container riêng không nối DB. Bản vòng 1:
[ra-ma-d18-d19-n4.md](ra-ma-d18-d19-n4.md).

## 1. Kết luận

**TRẢ LẠI.** Hai lỗi chặn vòng 1 đã sửa đúng luật đã chốt (C1, C2), các lỗi nhỏ 1 đến 7 và 9 đạt. Nhưng cách chia mới của C1
sinh một lỗi chặn mới (C3, mục 3): khi giá ĐMH **giảm** mà ở kho khác có dòng tồn cùng mã giá trị thấp (hàng cho tặng, hàng mẫu,
tồn ban đầu giá 0 hoặc giá thấp), phần chia cho dòng đó làm giá trị tồn âm, phiếu ngầm bị luật chặn, máy chỉ ghi log và **không bao
giờ** cập nhật được giá trị phiếu nhập đó nữa. Sửa gọn (vài dòng), cần một bài kiểm.

Ngoài ra có một điểm cần chủ dự án quyết (mục 4, N1): khi tổng tồn lớn hơn số nhập, phần chênh bị rải sang hàng của lần nhập khác
ở kho khác, kể cả khi hàng của chính phiếu nhập còn nguyên ở kho nhập.

## 2. Bảng từng mục vòng 1

| Mục | Kết quả | Bằng chứng |
|---|---|---|
| C1 hàng đã chuyển bị coi như đã xuất | **Đạt** theo luật đã chốt | `po_price_sync._split` (dòng 109): `kept = min(số nhập, tổng tồn)`, chia theo số lượng các dòng tồn có hàng, mỗi kho một phiếu, phần còn lại một dòng ghi chú `PO_EXPENSE_NOTE` ở kho phiếu nhập; `posting_service._simulate` dòng 391: phiếu ngầm theo ĐMH lấy trọn phần máy đã chia, dòng chi phí `ratio = 0`. Bài thử tay vòng 1 (nhập 60, chuyển hết sang BS, giá lên 1.200) nay ra 12.000 vào tồn ở BS. Bài thử tay vòng 2: chuyển, xuất, đổi giá sáu lần liên tiếp, tổng luôn đúng (mục 5) |
| C1 hủy phiếu nhập hủy phiếu ngầm mọi kho | **Đạt** | `auto_adjustment_ids` lấy theo `ref_line_id` (mọi kho); bài `test_huy_phieu_nhap_huy_phieu_ngam_o_moi_kho` |
| C2 giá mua gần nhất | **Đạt**, một lỗi nhỏ kèm theo (N3) | `po_receipt_sync.py:183-184`: chỉ `approved / partial / received / completed`, `PurchaseOrder.company_id == company_id`, `limit(20)` mỗi mã. Bài thử tay vòng 1 (đơn bị trả lại 9.999, đơn công ty ABA 7.777) không còn lọt |
| Nhỏ 1 làm tròn 0,01 | **Đạt**, một ca biên còn sót (N4) | `base_amount` dòng 69-84 bỏ phần chi phí kèm theo tỷ lệ giá trị, khớp `_extra_cost_shares` (chia theo giá trị); thêm ngưỡng 1 đồng (dòng 160). Bài thử tay vòng 1 (10 cuộn × 50.000, hệ số 24, chi phí kèm 1.000) không còn lập phiếu ngầm |
| Nhỏ 2 phiếu tay bị xóa | **Đạt** | `value_adjustments(auto_only=True)` trong `_sync_doc`; bài thử tay vòng 1 (phiếu tay +5.000): lưu lại đơn không còn phiếu ngầm -5.000 |
| Nhỏ 3 sao chép giữ ô tiền | **Đạt** | `controller.copy_stock_doc` gọi `_clear_money` khi thiếu quyền; bài `test_sao_chep_phieu_nguoi_thieu_quyen_khong_mang_so_tien` |
| Nhỏ 4 xếp theo cột che | **Đạt** | `_MONEY_SORT_KEYS = {extra_cost}` (cột tiền duy nhất của `StockDoc`), chỉ nhận khi `stock_value.read` phạm vi toàn bộ; khác thì xếp mặc định |
| Nhỏ 5 trả NCC theo giá lúc nhập | **Đạt**, không âm; có lệch khi phần chênh đã bị rải đi (xem N1) | `posting_service.py:344` cộng mọi lần điều chỉnh giá trị của dòng nhập gốc; vẫn kẹp `min(..., have_value)` nên không âm |
| Nhỏ 6 hủy theo ngày gốc | **Đạt** | `_cancel_once` truyền `None` cho phiếu ngầm; bài `test_huy_phieu_nhap_theo_ngay_goc_phieu_huy_cua_phieu_ngam_lay_hom_nay` |
| Nhỏ 7 tài liệu cũ | **Đạt** | docstring `get_stock_doc`; `api.md` dòng `GET /api/stock/docs/{doc_id}`, mục mô tả D19 |
| Nhỏ 8 nhật ký thay đổi | **Chưa làm** (bên sửa ghi rõ, chờ quyết vì tệp dùng chung) | `phase-01-chia-viec-va-api.md` |
| Nhỏ 9 bài kiểm `adjust_prices`, `ConcurrentWrite` | **Đạt** | `test_duong_dieu_chinh_gia_dmh_cap_nhat_gia_tri_phieu_nhap`, `test_ghi_trung_lap_lai_roi_thanh_cong`, `test_ghi_trung_qua_so_lan_thi_bo_qua_khong_loi` |

Các điểm được giao soi thêm:

| Điểm | Kết quả | Bằng chứng (bài thử tay) |
|---|---|---|
| Nhiều công ty | **Đạt** | Công ty ABA có 100 cái cùng mã ở BS; IDA nhập 60, xuất 30, giá 1.000 lên 1.200: phiếu ngầm 6.000 vào tồn + 6.000 vào chi phí, dòng tồn của ABA giữ 100.000 |
| Hàng giữ hộ | **Đạt** | 100 cái giữ hộ nhà cung cấp ở BS không tính: cùng kết quả 6.000 / 6.000 (`_on_hand_rows` lọc `owner_type == OWN`) |
| Tồn lớn hơn số nhập | Đúng luật đã chốt, **lệch theo kho** (N1) | BS có sẵn 940 cái (giá 1.000) của lần nhập khác; nhập 60 vào HL; giá lên 1.200 (chênh 12.000): HL nhận 720, BS nhận 11.280. 60 cái của ĐMH nằm nguyên ở HL mà giá bình quân HL là 1.012 |
| Gọi lại nhiều lần sau khi tồn đổi | **Đạt** | Chuỗi: nhập 60; chuyển 20 sang BS; giá 1.200; xuất 10 ở HL; giá 1.300; chuyển thêm 10; xuất 15 ở BS; giá 900; giá 900 lần nữa (0 phiếu); giá 1.100; xuất hết HL; giá 1.150. Sau mỗi bước tổng (vào tồn + vào chi phí) của các phiếu ngầm = (giá mới − 1.000) × 60: 12.000, 18.000, -6.000, -6.000, 6.000, 9.000; `assert_balance_matches_ledger` đạt mọi bước |
| Nhỏ 5 làm lệch hay âm giá trị | Không âm; **lệch** khi phần chênh đã rải sang kho khác | Tiếp ca *tồn lớn hơn số nhập*: trả 50 cái ở HL theo giá 1.200 = 60.000; HL còn 10 cái giá trị 720 (72 đồng một cái), BS vẫn 951.280. Tổng công ty không sai, nhưng mỗi kho sai |
| Gỡ bản vá thì bài mới có đỏ không | **Có** | Chạy `test_gia_kho_theo_dmh_vong2_cr810.py` trên mã của commit cha `af6c3d69c`: 10 đỏ, 3 xanh. 10 bài đỏ đúng chỗ (phiếu ngầm một kho thay vì hai, ngày phiếu hủy, giá 7.777 thay 1.500, lập phiếu ngầm khi giá không đổi, bù phiếu tay, trả NCC -10.000, sao chép giữ 5.000, thứ tự xếp). 3 bài xanh là bài phủ đường cũ (`adjust_prices`, hai bài `ConcurrentWrite`), đúng vì lỗi nhỏ 9 chỉ đòi thêm bài |

## 3. Lỗi chặn mới

### C3. Giá ĐMH giảm, dòng tồn giá thấp ở kho khác: phiếu ngầm bị chặn vì giá trị âm, giá trị phiếu nhập không bao giờ cập nhật

- Chỗ: `backend/app/modules/stock/po_price_sync.py:109-135` (`_split` chia phần vào tồn theo **số lượng**, không xét giá trị đang có
  của từng dòng) gặp `backend/app/modules/stock/posting_service.py:400-402` (*Điều chỉnh làm giá trị tồn âm*, lỗi chặn). Dòng 183
  `_sync_doc` trả `False`, `sync_po_prices` lùi giao dịch, chỉ ghi log.
- Kịch bản đã chạy (bài thử tay):
  1. BS có 100 cái nhập *cho tặng* (`NHAP_TANG`, loại giá 0); nhập 60 cái theo ĐMH giá 1.000 vào HL; Thu mua sửa giá xuống 500.
     Phần chênh -30.000, tồn 160 nên cả -30.000 vào tồn, BS nhận -18.750 trên giá trị 0. Kết quả: `sync_po_prices` trả 0, không có
     phiếu ngầm, HL vẫn 60 cái giá trị 60.000 (đúng phải là 30.000).
  2. Như trên nhưng BS có 100 cái *tồn ban đầu* giá 100: BS nhận -18.750 trên 10.000, cũng bị chặn, cùng kết quả.
- Vì sao chặn: trái D19 (giá ĐMH đổi thì giá trị phải đổi theo); không ai thấy (chỉ log), mọi lần lưu đơn sau đó gặp lại đúng lỗi
  đó, và không có đường sửa trên phiếu kho. Trước bản vá, phần chênh chỉ vào dòng tồn của chính phiếu nhập nên ca này không xảy
  ra: đây là lỗi lùi do cách chia mới. Ca thật hay gặp: hàng tặng, hàng mẫu (loại giá 0), tồn ban đầu thiếu giá, nhập khác khi mã
  chưa từng mua (D19 cho giá 0).
- Gợi ý sửa (giữ luật C1, giữ tổng): ở nhánh `po_split` của `_simulate`, nếu `have_value + amount < 0` thì kẹp `amount = -have_value`
  và đưa phần còn lại sang `expense` thay vì báo lỗi; hoặc ở `_split` chia phần giảm theo tỷ lệ **giá trị** thay vì số lượng (không
  dòng nào xuống dưới 0 khi tổng giá trị đủ), phần thiếu vào chi phí. Bài kiểm: hai kịch bản trên, kiểm tổng vào tồn + vào chi phí
  = -30.000 và không dòng tồn nào âm.

## 4. Lỗi nhỏ và điểm cần quyết

- **N1 (cần chủ dự án quyết, nên sửa cùng lượt C3). Tồn lớn hơn số nhập: phần chênh rải sang hàng của lần nhập khác.**
  `_split` chia cho mọi dòng tồn có hàng của mã theo số lượng, kể cả khi hàng của chính phiếu nhập còn nguyên ở kho nhập. Ví dụ ở
  mục 2: HL (60 cái của ĐMH, còn nguyên) nhận 720 trong 12.000, BS (940 cái của lần mua khác) nhận 11.280. Tổng công ty đúng; theo
  từng kho thì sai, và vì mỗi dòng tồn là một bình quân riêng nên các lần xuất sau ở BS gánh giá của ĐMH này, còn trả nhà cung cấp ở
  HL (lỗi nhỏ 5) lấy theo giá mới làm HL hụt (10 cái còn 720). Nhận định: chiều *hàng của ĐMH đã xuất hết, dòng tồn chứa hàng lần
  khác* là giới hạn của giá bình quân, chấp nhận được như vòng 1 đã ghi; còn chiều này thì hàng của ĐMH vẫn ở kho nhập mà giá trị
  lại chạy sang kho khác, không hợp lý theo bình quân. Cách sửa rẻ, vẫn không lần theo phiếu chuyển: chia cho **dòng tồn của chính
  phiếu nhập trước** (tối đa số nhập), phần còn tồn chưa đủ mới chia theo số lượng cho các dòng khác. Ca *chuyển hết sang kho khác*
  vẫn đúng như bây giờ.
- **N2. Kho Hủy, kho lỗi vẫn tính là còn tồn.** Đúng chữ luật đã chốt (*mọi kho con*); vòng 1 đã nêu để chủ dự án chọn có trừ kho
  Hủy không. Chưa có quyết định ghi lại.
- **N3. ĐMH không có công ty bị bỏ khỏi giá mua gần nhất.** `po_receipt_sync.py:184` so `PurchaseOrder.company_id == company_id`
  thẳng; nơi khác của chính phân hệ Kho (`rules.py:332`, `po_receipt_sync.py:503`) coi `company_id` 0 hoặc trống là *lấy công ty
  của kho*. DB local có 1 ĐMH đã duyệt không công ty. Nên dùng cùng cách lùi đó (đơn không công ty thì xét công ty của kho nhận).
- **N4. Ca biên lỗi nhỏ 1.** `base_amount` dòng 81: phiếu nhập theo đơn vị giao dịch, giá ĐMH lúc nhập bằng 0, có chi phí kèm tính
  vào tồn: `total <= extra` nên trả `line.amount` (đang là đúng phần chi phí kèm) như thể là giá trị hàng. Bài thử tay: 10 cuộn,
  giá 0, chi phí kèm 1.000; Thu mua sửa giá lên 50.000: phiếu ngầm 499.000, giá trị tồn 500.000, đúng phải 501.000 (mất trọn chi phí
  kèm). Sửa: khi `total <= extra` (mọi dòng giá 0, `_extra_cost_shares` chia theo số lượng) thì lấy `line.amount − phần chia theo số
  lượng`, hoặc trả 0.
- **N5. Khóa đọc rồi khóa ghi cùng dòng tồn.** `_on_hand_rows` khóa đọc (`FOR SHARE`) các dòng tồn, lúc xác nhận phiếu ngầm lại khóa
  ghi chính các dòng đó. Hai lần đồng bộ giá chạy cùng lúc trên cùng mã (hai ĐMH cùng mã sửa giá một lúc) dễ gặp deadlock của MySQL;
  lỗi đó không phải `ConcurrentWrite` nên rơi vào nhánh *ghi log, bỏ qua* của `sync_po_prices`, phiếu nhập đó chờ lần lưu đơn sau.
  Không chặn Thu mua, không lệch tiền; nên khóa ghi (`with_for_update()`) ngay từ đầu hoặc bắt lỗi khóa thành `ConcurrentWrite` để
  vòng lập lại xử lý.
- **N6 (từ vòng 1, chưa làm).** Lỗi nhỏ 8 nhật ký thay đổi.

## 5. Kết quả chạy kiểm

- Mã của `a0f19273d`, container riêng: `test_gia_kho_theo_dmh_vong2_cr810.py` + `test_gia_kho_theo_dmh_cr810.py`: **22 đạt, 0 hỏng**.
- Mã của `a0f19273d`, 12 tệp liên quan (11 tệp vòng 1 + tệp vòng 2), `-n 3 --timeout=120`: **385 đạt, 0 hỏng** (362 giây).
- Gỡ bản vá (mã `af6c3d69c` + bài vòng 2): **10 đỏ, 3 xanh** (mục 2).
- Bài thử tay vòng 2 (7 ca, ngoài repo, không commit): nhiều công ty, giữ hộ, tồn lớn hơn số nhập kèm trả NCC, giảm giá có hàng
  tặng, giảm giá có tồn đầu giá thấp, chuỗi sáu lần đổi giá xen chuyển và xuất, giá 0 lúc nhập theo đơn vị giao dịch. Xác nhận C3,
  N1, N4; các ca còn lại đạt.
- Không chạy migration, không ghi DB; một câu đọc DB local để đếm ĐMH không công ty (N3).
