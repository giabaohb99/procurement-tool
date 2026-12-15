# Nạp thử định mức bao bì cũ sang định mức chung (DB local, duoc-CR-825)

Ngày 15/12/2026. DB local `procurement` (compose). Dữ liệu THỬ, không phải định mức thật (P7b chờ SX-1). Công tắc `packaging_bom_source_shared` KHÔNG bật.

## Kết quả
- Nạp 995 bản / 3.064 dòng (mỗi mã hàng một bản nội bộ, hiệu lực, mặc định; mã `THU825_<mã hàng>`; ghi chú mang nhãn `[THU LOCAL CR-825]`), đi qua `create_bom` + `save_lines` + `activate_bom`.
- Bỏ 5 mã: HH0720, HH0721, HH0855, HH1096 (mã hàng ngưng dùng trong `tab_product`; dịch vụ định mức từ chối) và MAU3123 (chưa có trong `tab_product`). Không có dòng thành phần nào bị bỏ riêng.
- Lượng: vai 1 đến 3 lượng 1 theo đầu ra, vai 4 lượng 1 theo thùng, bên mình lo, không đơn vị riêng: hệ số 1 đúng nghĩa bảng cũ (bảng cũ không có lượng / đơn vị).
- Sao lưu (ngoài repo): `/Users/tmduoc/working/comapy/dego-holding/ket-qua-nap-p7/sao-luu-procurement-20261215-073755.sql` (262 MB, kết thúc `Dump completed`). Hai bản mới hơn (074042 trước thử dọn, 074052 trước nạp lại) cùng thư mục.
- Lệnh dọn: `docker compose exec -T -e P7_LOCAL_DB_HOSTNAME=<@@hostname db> api python -m scripts.nap_thu_dinh_muc_bao_bi_local_cr825 --xoa-lo --cho-ghi-local --xac-nhan-db procurement --xac-nhan-may <@@server_uuid> --thu-muc-sao-luu /tmp/p8-sao-luu` (xóa mã `THU825_%` có nhãn, dòng của chúng và nhật ký; đã thử trên MySQL thật: về lại 11 bản `ZZ-*`, 32 dòng, 77 nhật ký, rồi nạp lại 995). Chạy lại lệnh nạp không đẻ trùng (`đã nạp từ trước 995`).

## Đối chiếu sau nạp (`doi_chieu_dinh_muc_bao_bi`, tệp `doi-chieu-dinh-muc-p8-sau-nap-thu.xlsx` ngoài repo)
- Mã chưa phủ (`uncovered`): 5 (4 mã trên + MAU3123); đã phủ 995/1.000.
- Nhóm lệch còn lại: `only_legacy` 5 (chính 5 mã bỏ), `only_shared` 1 + `loss_pct` 1 + `role_beyond_five` 3 (đều do dữ liệu thử `ZZ-CR817-*` cũ).
- So số: usage_by_code 10, codes 6, pairs 16, options 6, count_bom_products 1 — tất cả quy về 5 mã bỏ và `ZZ-CR817`. **Không lệch chi phí, xu hướng, cảnh báo** ở 995 sản phẩm (`factor_not_one` và `unit_not_convertible` đều 0).
- `GET /bom-source` khi bật sẽ báo `uncovered = 5` nên cửa chặn bật công tắc vẫn chặn; muốn thử bật cần xử lý 5 mã (kích hoạt mã hàng, hoặc thêm MAU3123 vào danh mục).

## Cần biết
- Bài kiểm: `test/backend/test_nap_thu_dinh_muc_bao_bi_local_cr825.py` (SQLite, 1 ca); ca MySQL thật chạy trên chính DB local (nạp, dọn, nạp lại) thay cho DB tạm vì cần dữ liệu thật.
- Người tạo bản là tài khoản nạp liệu khóa `nap-p7@he-thong.local` (đã có từ P7a).
