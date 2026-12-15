---
title: "P8 phần Sản phẩm: Giá nguyên vật liệu đọc định mức chung"
description: "Sáu hàm đọc định mức bao bì của cụm Giá nguyên vật liệu có bản thứ hai đọc tab_bom, chọn nguồn bằng một công tắc cấu hình mặc định tắt; công cụ đối chiếu hai nguồn trước khi bật"
status: pending
priority: P2
effort: 7d
branch: feature-product
tags: [san-xuat, san-pham, dinh-muc, gia-nvl, cong-tac]
created: 2026-12-15
---

# P8 phần Sản phẩm: Giá nguyên vật liệu đọc định mức chung

| Bản | Ngày | Người phụ trách | Trạng thái | CR liên quan |
|---|---|---|---|---|
| 0.1 | 15/12/2026 | anh Được (NSU231) | Nháp, chờ rà cổng 2 và chờ thống nhất với người giữ cụm (mục 6) | duoc-CR-825-san-pham-p8-gia-nvl-doc-dinh-muc-chung |

Trạng thái kế hoạch: **chưa làm** (nhánh `feature-product`; số CR đã giữ chỗ ở `change-log.md`, commit `7fe4e1208`).

Căn cứ: [tệp 01](../../san-pham/01-co-so-du-lieu.md) bản 1.4 mục 6.6 (chọn bản), 6.7, **11.2** (sáu hàm đọc, quy tắc đọc), 15.3 câu 2;
[tệp 02](../../san-pham/02-bao-cao-va-bo-loc.md) B14; [kế hoạch P4](../261212-san-pham-p4-dinh-muc-duoc-cr-814/plan.md) (hàm `pick_boms` chế độ
`exact` / `card`); [kế hoạch P7](../261214-san-pham-p7-script-nap-duoc-cr-822/plan.md) (P7b chờ câu SX-1); [đo tốc độ CR-823](../261214-toc-do-api-san-pham-duoc-cr-823/de-xuat.md);
tài liệu chức năng cụm Giá nguyên vật liệu [thu-mua 21](../../../thu-mua/chuc-nang/21-tac-dong-gia-bao-bi.md). Mã soát 15/12/2026: `backend/app/modules/packaging_cost/`,
`assistant/tools/packaging_cost_tool.py`, `bom/pick.py`, `core/app_settings.py`.

## 1. Mục đích

Cụm Giá nguyên vật liệu (Tác động giá, Tổng hợp theo sản phẩm, Bảng giá VTBB, Giá mua gần nhất, Lịch sử mua hàng, công cụ trợ lý) đang tính
chi phí bao bì từ bảng riêng `tab_packaging_bom` + `tab_packaging_bom_part`. Chủ dự án chốt 10/12: dữ liệu bảng đó **chưa chính thống**, định
mức chuẩn sẽ nằm ở bảng chung `tab_bom` / `tab_bom_line` (P4, nạp bằng P7b). P8 cho cụm này đọc bảng chung **mà không đổi hình dạng dữ liệu
người gọi nhận**, chọn nguồn bằng một công tắc, kèm công cụ so hai nguồn để chỉ bật khi số khớp hoặc mọi lệch đã giải thích.

Thay sheet nào: không thay sheet; bỏ được **một nguồn định mức trùng** (màn Định mức bao bì và tệp `DATA_CHAI.xlsx` nhập vào đó) sau bước 5 của mục 11.2.

## 2. Phạm vi

| Làm | Không làm (để sau hoặc thuộc phần khác) |
|---|---|
| Bộ chọn bản dạng SQL (một truy vấn con) tương đương `pick_boms` cho mục đích nội bộ, nơi làm dùng chung, kèm bài kiểm tương đương | Chép dữ liệu bảng cũ sang `tab_bom` (quyết 5) |
| Bản thứ hai của **sáu hàm đọc** (phase 02), cùng tên, cùng kiểu trả về | Đổi hợp đồng *mỗi vai một phần tử* sang nhiều dòng mỗi vai (việc riêng của người giữ cụm) |
| Công tắc `packaging_bom_source_shared` (toàn cục, mặc định TẮT) | Đọc vai 6 trở lên (hộp, vật tư khác, ruột, phí) |
| `cost_service` nhận hệ số lượng mỗi vai và vai do bên khác lo | Khóa màn Định mức bao bì cũ, bỏ hai bảng cũ (bước 5 mục 11.2) |
| Dịch vụ đối chiếu B14 + so số hai nguồn, script xuất tệp ngoài repo | Màn B14 trên giao diện (chỉ script; B14 là báo cáo tạm) |
| Dải báo trên màn Định mức bao bì cũ khi công tắc bật (hai giao diện) | Chỉ mục mới, migration (chỉ thêm nếu đo thấy cần, mục 7 phase 02) |
| Bộ dựng dữ liệu bài kiểm song sinh, chạy bài của cụm ở cả hai vị trí công tắc | Nạp định mức thật (P7b) |

## 3. Các phase

| Phase | Việc | Làm trước P7b được không | Ước |
|---|---|---|---|
| [01 Đọc và đối chiếu](phase-01-doc-va-doi-chieu.md) | Bảng ánh xạ; bộ chọn bản SQL; bộ đọc bảng chung ra `BomRow`; dịch vụ đối chiếu B14 + so số; script | Có (chạy thật cần dữ liệu P7b) | 2,5 ngày |
| [02 Công tắc và sáu hàm đọc](phase-02-cong-tac-va-sau-ham-doc.md) | Công tắc; rẽ nhánh ở sáu hàm; hệ số lượng trong `cost_service`; cảnh báo mới; dải báo hai giao diện | Có, công tắc để TẮT | 2,5 ngày |
| [03 Kiểm thử và đổi số](phase-03-kiem-thu-va-doi-so.md) | Bộ dựng song sinh; bài kiểm hai vị trí; chạy bóng trên bản sao dev; bật dev; bật prod; diễn tập lùi | Phần bài kiểm có; phần chạy bóng và bật thì không | 2 ngày (+ lịch chờ) |

Phụ thuộc: P4 (đã có `tab_bom`, `pick_boms`), P3 (`legal_name_id`), P7b (dữ liệu thật, chặn ở SX-1). Không đụng tệp của agent đang làm CR-824 đợt 1a
(`bom/controller.py`, `bom/serializer.py`, `legal_name/`, `shared/crud`, `frontend-v2/src/modules/production`).

## 4. Điều kiện bắt đầu code

- **Làm ngay được, không chờ** (công tắc để TẮT nên không đổi gì cho người dùng): toàn bộ phase 01 trừ lượt chạy thật, toàn bộ phase 02, bài kiểm
  của phase 03. Gộp được vào `erp-v2` khi bài kiểm xanh ở cả hai vị trí.
- **Bật công tắc trên dev:** P7b đã nạp định mức thật lên bản sao dev + người giữ cụm gật bảng câu ở mục 6.
- **Bật trên prod:** điều kiện mục 11.2 tệp 01 (mọi mã hàng có định mức ở bảng cũ có bản hiệu lực ở bảng chung hoặc phòng xác nhận bỏ) + lượt
  chạy bóng cuối không còn lệch chưa giải thích + chủ dự án duyệt + anh ra lệnh deploy theo quy trình.

## 5. Xong khi

1. Bài kiểm của cụm (tám tệp chọn ở phase 03) xanh ở cả hai vị trí công tắc; bài tương đương bộ chọn SQL với `pick_boms` xanh.
2. Số truy vấn mỗi đường của cụm không đổi giữa hai vị trí (bài đếm truy vấn); thời gian trên bản sao dev trong ngưỡng phase 02 mục 7.
3. Script đối chiếu chạy trên bản sao dev sau P7b, mọi dòng lệch có lý do trong biên bản.
4. Công tắc bật trên dev một kỳ soát; tắt lại trả đúng số cũ (diễn tập lùi).

## 6. Thống nhất với người giữ cụm

Người giữ cụm theo lịch sử mã (`git log backend/app/modules/packaging_cost`): **anh Được** (duoc-CR-784, 27 commit, lõi tính và định mức bao
bì) và **người giữ dải `bao-CR`** (tài khoản git `giabaohb99`, 7 commit: bao-CR-791, 792, 793, 800, 801, tách quyền và nguyên liệu). Không có
`CODEOWNERS`. Ghi chú: số **CR-804** trong đề bài là `bao-CR-804-nstm-huy-don-chua-dat` (hủy đơn mua hàng), **không thuộc** cụm Giá NVL.

Quyết định của người giữ cụm: Q1 đến Q10 ở mục 8 (mỗi câu kèm mặc định áp khi chưa trả lời). Liên hệ: hỏi anh Được trực tiếp; phần quyền
(Q6) hỏi người giữ dải `bao-CR` qua sổ `change-log-bao.md` hoặc agent điều phối.

## 7. Khác với cách làm hiện tại

| Hiện tại | Sau khi bật | Ai cần xác nhận |
|---|---|---|
| Định mức bao bì sửa ở màn Định mức bao bì, nhập `DATA_CHAI.xlsx` | Sửa ở phần Sản phẩm (bản định mức); màn cũ còn sửa được nhưng không ảnh hưởng giá (có dải báo) | Người giữ cụm, phòng Sản xuất |
| Khoảng 1.000 mã hàng có định mức (dữ liệu local) | Mọi mã có bản nội bộ hiệu lực có ít nhất một dòng vai 1 đến 5 (P7 ước 4.547 mã): số sản phẩm bị ảnh hưởng, số đếm dùng tăng | Người giữ cụm (Q4) |
| Tên sản phẩm lấy cột `fg_name` của bảng cũ | Lấy `tab_product.name`; tên pháp lý lấy tên gắn qua `legal_name_id`, không có thì cột chữ | Người giữ cụm |
| Mỗi vai lượng 1, nhãn dán thùng và thùng chia quy cách thùng | Nhân lượng và quy về theo `qty_basis` (phase 01 mục 2) | Người giữ cụm |

## 8. Câu chờ chốt (kèm mặc định)

| # | Câu | Mặc định nếu chưa trả lời |
|---|---|---|
| Q1 | Ai ký bật công tắc trên prod: anh Được một mình hay cùng người giữ dải `bao-CR`? | Anh Được đề nghị, chủ dự án duyệt |
| Q2 | Dòng do khách hoặc nơi gia công lo: bỏ hẳn khỏi sáu hàm, hay giữ mã mà chi phí 0? | Bỏ khỏi chi phí và khỏi tập mã; không báo *thiếu mã* cho vai đó |
| Q3 | Vai có nhiều dòng: thêm mã cảnh báo 8 *vai có nhiều dòng* lên màn, hay chỉ ghi ở biên bản đối chiếu? | Thêm mã 8 (hai giao diện) |
| Q4 | Vũ trụ mã tăng (khoảng 1.000 lên vài nghìn): chấp nhận, hay chỉ lấy mã đã có ở bảng cũ? | Chấp nhận |
| Q5 | Mã chưa có bản ở bảng chung khi đã bật: rơi về bảng cũ từng mã, hay coi như không có định mức? | Không rơi về (chặn bằng điều kiện bật) |
| Q6 | Quyền: Giá NVL đọc dòng vai 1 đến 5 không cần `bom.read` (phase 02 mục 6). Đồng ý? | Đồng ý |
| Q7 | Ngưỡng lệch để bật prod | 0 dòng lệch chưa giải thích |
| Q8 | SX-1 kéo dài: cho P7b lấy bảng cũ làm nguồn tạm? | Không (dữ liệu bảng cũ chưa chính thống) |
| Q9 | Vai hộp (6) và vật tư khác (7) có tính vào chi phí bao bì không? | Không trong P8; ghi ở biên bản |
| Q10 | Dải báo trên màn Định mức bao bì cũ làm cả ở giao diện cũ (`frontend/`, đóng băng nhưng cụm này đang chạy prod ở `thumua`)? | Có, cả hai giao diện |

## 9. Nợ

- Bước 5 mục 11.2 (khóa màn cũ, bỏ hai bảng, ba đường ghi, công tắc, dịch vụ đối chiếu, script): CR riêng sau một kỳ chạy ổn.
- Hợp đồng nhiều dòng mỗi vai (màn, Excel, xếp, lọc của cụm Giá NVL): việc riêng của người giữ cụm.
- Tệp chưa theo dõi `frontend-v2/src/modules/procurement/components/packaging-bom-import-button.tsx` và
  `frontend/src/components/packaging/PackagingBomImportButton.tsx` còn gác khóa cũ `packaging_cost.create` (đã nghỉ ở bao-CR-792): P8 không đụng, báo người giữ cụm.
- Cập nhật tài liệu chức năng thu-mua 21, HDSD cụm giá, sổ nhật ký task khi bật.
