# ĐƯA PHẦN KHO (bao-CR-810) LÊN PROD

| | |
|---|---|
| Bản | 0.11 (25/12 đêm, Agent 3 theo A1: mục 3.4 Q-I2 `2a2c4b744` + `ea9814193` là ĐIỀU KIỆN trước khi lên; câu đếm lần giao ghi kho vật lý mà sổ kho thiếu ở mục 3.4, 8.1 dòng 11, 8.2 bước 6). 0.10 (25/12 đêm, Agent 3 theo A1: 36 migration ERP tới `stock829` (Ngày hóa đơn trên phiếu kho, `c42c11f30`); mục 6.2 thêm `9aad0e0c5`, `df3936f87`). 0.9 (25/12 đêm, Agent 3 theo A1: B2b dev đã gắn DEGO HOLDING sau `3b5145eaf`; mục 6.3 tài khoản demo đã seed trên dev). 0.8 (25/12 tối, Agent 3: 35 migration ERP tới `asoffer810` cộng `agent0018` của dịch vụ AI, mục 4 và bước 5b chạy migration dịch vụ AI TRƯỚC khi chạy mã mới; B2b ghi đúng là chưa làm trên dev, kèm ràng buộc thứ tự cho prod; mục 6.3 nhóm tài khoản demo mới đẩy mã; ba điểm chờ kiểm trước khi nạp dữ liệu thật ở mục 6.2); 0.7 (25/12, Agent 3 soát theo erp-v2 `e4f20b569`: 33 migration tới `attrsec895` của duoc-CR-895, mục 4; ba commit dọn bài kiểm đỏ, công ty theo tồn, thẻ Trợ lý dùng một lần, danh mục cẩm nang theo số dòng ở mục 3.2; trần câu hỏi Trợ lý ở mục 5; gắn công ty cho hai kho nhà máy ở B2b; nhóm tài khoản demo không lên prod ở mục 6.3; sửa số bản ghi phát hành ở mục 3.3 thành 2.35.0); 0.6 (24/12, Agent 3 soát cho khớp hôm nay: main mới `11e853908`, 32 migration tới `attrtpl890`, mục 4; đơn vị tồn theo id, màn *Mã chưa có đơn vị*, gỡ màn Số seri, công cụ AI Kho ở mục 3.2, 5, 8.1; bài HDSD Kho `seed_help_kho.py` 21 bài ở mục 6.1 bước 7; B8 thêm màn điền đơn vị); 0.5 (24/12: dựng lại dịch vụ AI agent-hub cùng đợt, mục 3.3, 6.1 bước 5b, 8.1 dòng 7, theo A1 phát hiện dev kẹt bản 21/11); 0.4 (24/12: mục 8.1 dòng 6 kiểm đơn vị tồn sau migration, plan `261224-don-vi-ton-theo-id`); 0.3 (23/12: bỏ số tồn cũ, thêm màn đồng bộ; 0.2: mục 10 theo kết quả đọc prod 21/12; thêm mục 10.1 mã kho có dấu) |
| Ngày | 21/12/2026 |
| Người phụ trách | Agent 2 soạn, A1 Điều phối chạy; chủ dự án duyệt |
| Trạng thái | Nháp |
| Trạng thái kế hoạch | chưa làm. Chưa chạy lệnh nào trên VPS; chờ chủ dự án gật theo mục 9 |
| CR liên quan | bao-CR-810 (Kho), kéo theo các CR ở mục 3.2 |
| Nguồn | `git log origin/main..origin/erp-v2` ngày 21/12/2026 (main `e88686999`, erp-v2 `f7a521fbb`), đọc lại 24/12/2026 (main `11e853908`, erp-v2 `b996d2686`) và 25/12/2026 (main `11e853908`, erp-v2 `e4f20b569`); [quy trình deploy mục B, D](../../../../tai-lieu-ky-thuat/van-hanh/quy-trinh-nhanh-va-deploy.md); [tài liệu 07 mục 3, 4](../../tai-lieu-ky-thuat/07-du-lieu-ban-dau-va-trien-khai.md); script mẫu đợt 2.33.1 (`D:/tmp/prod_2331.sh`, ngoài repo) |

## Mục lục

1. [Mục đích](#1-mục-đích)
2. [Hiện trạng](#2-hiện-trạng)
3. [Mã mang lên](#3-mã-mang-lên) (3.4 Điều kiện bắt buộc: Q-I2)
4. [Migration](#4-migration)
5. [Công tắc](#5-công-tắc)
6. [Các bước](#6-các-bước)
7. [Sao lưu và quay lui](#7-sao-lưu-và-quay-lui)
8. [Kịch bản thử sau khi lên](#8-kịch-bản-thử-sau-khi-lên)
9. [Tin xin duyệt](#9-tin-xin-duyệt)
10. [Chỗ chưa chắc](#10-chỗ-chưa-chắc)

## 1. Mục đích

Đưa phân hệ Kho sản xuất đang chạy trên dev (`c65473e1a`, 19/12/2026) lên prod mà **không làm đổi gì với Thu mua đang chạy** cho
tới khi từng kho được bật sổ. Tách hai lần duyệt:

- **Lần A, mã:** đẩy mã + migration. Mọi kho prod vẫn *chưa bật sổ* (`uses_stock_ledger` = 0), nên nhận hàng trên ĐMH vẫn cộng
  thẳng như cũ, không sinh phiếu kho. Quay lui được bằng dump.
- **Lần B, dữ liệu:** xếp kho ba cấp (bật sổ), rút gọn kho con, mã Misa, Loại mã, đơn vị, tồn ban đầu. Mỗi script chạy khô trước,
  in kết quả, chủ dự án gật rồi mới `--apply`.

Ví dụ: sau lần A, thủ kho nhận 300 thùng trên ĐMH ở kho Dego Cần Thơ thì tồn Thu mua tăng 300 như hôm nay. Sau lần B, cùng việc đó
sinh một phiếu nhập kho mã nguồn ĐMH và tồn tính theo sổ kho mới.

## 2. Hiện trạng

| | Prod | erp-v2 | Dev |
|---|---|---|---|
| Mã | main `11e853908` (2.34.0, 23/12/2026: bao-CR-821, không có migration) | `e4f20b569` (25/12) | A1 dựng theo erp-v2 từng nghiệp vụ |
| Alembic | `vpnreset805` (A1 đọc prod 21/12, khớp; 2.34.0 không thêm migration) | một đầu `stock829`; dịch vụ AI một đầu `agent0018` | theo erp-v2 |
| Kho | 20 kho phẳng, mã là tên có dấu, khoảng trắng (vd *Dego Cần Thơ*, *Kho F49 - Icare*); chưa có kho ba cấp, sổ kho mới trống | | đã xếp ba cấp, rút gọn kho con (16–17/12) |

erp-v2 hơn main **850 commit** (không tính merge, đọc 25/12; 24/12 là 771, 21/12 là 473). Nhánh `giang/quan-ly-san-xuat` **không** nằm trong erp-v2 (kiểm
`git merge-base --is-ancestor` ngày 21/12): không gộp, không đem lên.

## 3. Mã mang lên

### 3.1 Không tách riêng được phần Kho

Chuỗi migration của Kho và Sản phẩm **đan xen**: `sanpham809` nối sau `stock810`, `stock812` nối sau `sanpham811`, có bốn migration
gộp (`gopsp817`, `gopfv820`, `gopfv821`, `gopsp823`). Muốn đưa Kho thì phải đưa cả phần Sản phẩm P1 đến P5 và hợp đồng gia công.
Cách làm: **đưa nguyên erp-v2 lên main** (như đợt 2.22.0), không chép riêng (cherry-pick) như đợt 2.33.1.

### 3.2 Các nhóm thay đổi

| Nhóm | Số commit | Ai cần biết | Ghi chú |
|---|---|---|---|
| Kho: bao-CR-810 và `docs(kho)` | 276 | Phòng Sản xuất, thủ kho | Sổ kho, phiếu kho, kho ba cấp, nhận hàng theo ĐMH, báo cáo kho |
| Sản phẩm: duoc-CR-805..853 | 122 | Người phụ trách Sản phẩm | Màn Sản phẩm, tính chất, pháp lý, định mức, mã theo NCC, thời lượng xem công thức, Giá NVL đọc định mức chung (công tắc tắt) |
| Hợp đồng, giấy phép nơi gia công: bao-CR-818 | 27 | Thu mua, Sản xuất | Có bài trợ giúp `seed_help_hop_dong_giay_phep_gia_cong_cr818.py` |
| Vá phạm vi sửa hợp đồng: bao-CR-819 | 1 | Thu mua | Lỗi đang có trên prod; nên đi đợt này |
| Vá nút xác nhận trên thẻ Trợ lý web khi chạy tách: bao-CR-810 `3252d02dd` (bài kiểm `06e896889`) | 2 | Người dùng Trợ lý web | Lỗi có trong mã prod (prod chạy `AGENT_MODE=erp`): mọi nút xác nhận trên thẻ (sửa, xóa phiếu, duyệt, lập phiếu kho, lập bộ tài khoản) bị chuyển sang dịch vụ AI và trả 500. A1 đọc nhật ký prod 24/12: từ 30/11 chưa có lượt bấm nào, chưa ai gặp. Sửa một chỗ (`ERP_LOCAL_PATHS`), không migration: đi cùng đợt này, hoặc chép riêng lên main như bao-CR-819 nếu chủ dự án muốn sớm. Lần A dựng lại api ERP là có |
| Kho sau 21/12 (trong dòng Kho ở trên): đơn vị tồn đọc theo id (`stock_unit_id`, plan [261224](../261224-don-vi-ton-theo-id/plan.md)); màn **Kho ▸ Mã chưa có đơn vị** (plan [261224 gợi ý đơn vị](../261224-goi-y-don-vi-theo-dmh/plan.md), không migration); **gỡ màn Số seri** khỏi menu (tra seri ở ô tìm Tồn kho và khối Số seri của chi tiết mã; đường cũ `/inventory/serials` tự chuyển); lô, hạn dùng, số seri (`stock826`..`stock828`); quy đổi đơn vị | | Thủ kho, người phụ trách Sản phẩm | Mã chưa có đơn vị tồn bị chặn lập phiếu với câu *mã X chưa có đơn vị tồn; chọn đơn vị ở màn Sản phẩm* |
| Công cụ AI Kho (plan [261223](../261223-cong-cu-ai-kho/plan.md)): tra seri, chi tiết một mã, lập phiếu kho Nháp, xác nhận vào sổ, duyệt phiếu kho qua Trợ lý web và cổng MCP | | Thủ kho, quản trị cổng MCP | Chạy ở dịch vụ AI agent-hub (mục 3.3); nhóm G7 `stock`, `stock_write` tắt sẵn (mục 5) |
| Sản xuất sau 21/12: duoc-CR-876..890 (phí gia công định mức rồi gỡ, ô bắt buộc theo phân loại, mã vạch sản phẩm, mẫu thuộc tính) | | Người phụ trách Sản phẩm | Bốn migration `bomfee876`..`attrtpl890` (mục 4) |
| Sản xuất sau 24/12: duoc-CR-893..901 (nhóm thuộc tính, gom tab trang mã, bảng Định mức và Lịch sử mua có bộ lọc, làm lại thẻ Pháp lý, ô chọn tên pháp lý nạp sẵn; công cụ AI đọc thuộc tính sản phẩm duoc-CR-899) | | Người phụ trách Sản phẩm | Một migration `attrsec895` (mục 4). Công cụ AI mới chạy ở agent-hub (bước 5b) |
| Trợ lý kho sau 24/12 (bao-CR-810, sáu lượt kiểm trên dev, [tổng kết 24/12](../../kiem-thu/261224-tong-ket-kiem-thu.md)) | | Thủ kho, người dùng Trợ lý web | (1) **Công ty theo tồn** (L5-1): phiếu xuất chỉ nhận công ty đang có tồn mã đó ở kho; người dùng nói công ty không có tồn mà đúng một công ty khác có thì máy lấy công ty đó và nói rõ trên thẻ, nhiều công ty có tồn thì hỏi; công ty người dùng không nói thì bỏ. Dòng Công ty trên thẻ ghi nguồn *(người dùng nói / công ty quản kho / lấy theo tồn ở kho)*. (2) **Thẻ dùng một lần**: thẻ lập phiếu kho Nháp và thẻ xác nhận phiếu kho bấm lại thì trả kết quả lần đầu, không lập hay xác nhận lần hai (dấu trong nhật ký thao tác, không migration). Thẻ Lập bộ tài khoản và `confirm_draft` qua MCP chưa có chốt này (ghi sổ BM-037 và việc để sau, không chặn đợt này). (3) **Danh mục cẩm nang theo số dòng** (`ab8893dd6`): mỗi cẩm nang một dòng, tối đa 20 dòng, tóm tắt cắt 120 ký tự; trước đây cẩm nang mới làm tràn trần ký tự và mất cẩm nang hệ thống. Cả ba ở `assistant/`, dựng ở agent-hub (bước 5b) |
| Dọn bài kiểm đỏ: bao-CR-810 `ff6ef89e4`, `0bf71a886`, `319ea59b2` | 3 | Lập trình | Hai commit đầu chỉ sửa bài kiểm (tìm tệp theo repo hoặc container, theo kịp mã Sản phẩm, miễn trừ có lý do). `319ea59b2` có mã chạy nhưng không đổi luồng: khai mô tả hai việc nền (`vpn_app.reap_stale_sessions`, `formula_view.close_and_purge`) ở sổ việc chạy ngầm, sửa một câu cẩm nang `95-kho.md`. Rà chéo 25/12: đạt, còn hai điểm nhỏ ở bài kiểm (biên bản rà gộp 25/12) |
| Chuỗi migration chạy từ DB trống: bao-CR-820 | 1 | Lập trình | Sửa migration cũ `fac1da01ec6e` (chỉ nhánh DB trống; prod đã qua bản này nên không chạy lại) |
| Tài liệu, giữ chỗ số CR, hai commit gỡ và trả lại duoc-CR-811 | còn lại | | Không đổi mã chạy |

### 3.3 Dựng lại container

| Đổi | Dựng lại |
|---|---|
| `backend/` (447 tệp) | `api`, `celery-worker`, `celery-beat` |
| `frontend-v2/` (797 tệp) | `erp` |
| `frontend/` v1 (11 tệp, duoc-CR-825: dải báo nguồn định mức ở màn Giá NVL, hai màn YCMH / ĐMH) | `web` |
| `help-center/` | không đổi |
| `backend/app/modules/assistant/`, `agent_hub/`, `ai_skill/` (công cụ AI Kho, nhóm G7 `stock`, `stock_write`, cẩm nang 95-kho) | dịch vụ AI riêng **agent-hub**: `agent-api`, `agent-worker`, `agent-beat` (prod chạy `AGENT_MODE=erp`, dịch vụ AI ở cụm compose riêng). Lệnh dựng ERP không dựng cụm này: dev đã kẹt ở bản 21/11 vì vậy (A1 phát hiện 24/12) |

Trước khi đẩy main: thêm mục `release_notes.json` bản **2.35.0** (đang là 2.34.0 của bao-CR-821) liệt kê ba nhóm đầu bảng 3.2.

### 3.4 Điều kiện bắt buộc: Q-I2

Main đem lên PHẢI có hai commit Q-I2 (A1 chốt 25/12; kiểm bằng `git merge-base --is-ancestor <commit> <main mới>`). Thiếu thì
KHÔNG lên.

| Commit | Sửa gì |
|---|---|
| `2a2c4b744` | ĐMH ghi mã KHO VẬT LÝ (màn ĐMH cố ý cho chọn) thì số nhận sang ngăn Dùng được của kho đó, không còn bị bỏ qua im lặng; kho vật lý thiếu ngăn hay mã Kho tổng thì ghi dòng chờ kèm câu chỉ cách gỡ. Kèm nhãn *Lệch* có câu giải thích, câu *Không đủ tồn* nói tồn của công ty nào, Nhân bản đơn đặt thành tiền dòng 0 |
| `ea9814193` | Khuôn câu *Không đủ tồn* |

Không có bản sửa này thì mọi lần giao Thu mua ghi kho vật lý trên ĐMH sẽ không vào sổ kho mà không ai biết. Lần giao đã nhận
TRƯỚC bản sửa không tự bắt ngược: thủ kho gỡ từng lần bằng nút **Ghi vào sổ kho** ở lần giao có nhãn *Lệch* (màn Nhận hàng của
đơn). Câu đếm dưới đây (chỉ đọc) liệt kê các lần giao đó. Đã chạy thử trên bản chép dữ liệu local (`procurement_local_devdata`,
24/12): 0 dòng, vì bản chép có trước khi chia kho vật lý; không chạy trên dev, prod khi chưa duyệt.

```sql
-- Q-I2: lần giao ĐMH ghi mã KHO VẬT LÝ (cấp 1, không phải Đang vận chuyển, có ngăn đang dùng bật sổ), đã nhận > 0,
-- mã có quản tồn, mà sổ kho KHÔNG có gì của lần giao (không dòng phiếu nào trỏ lần giao, không dòng chờ). Chỉ đọc.
SELECT po.code AS dmh, po.status, d.id AS delivery_id, d.delivery_no AS lan_giao, i.product_code AS ma,
       w.code AS kho_vat_ly, d.received_qty AS da_nhan, d.received_date AS ngay_nhan
FROM tab_po_delivery d
JOIN tab_po_item i ON i.id = d.po_item_id
JOIN tab_purchase_order po ON po.id = d.po_id
JOIN tab_warehouse w ON w.code = COALESCE(NULLIF(TRIM(d.warehouse_code), ''), i.warehouse_code)
JOIN tab_product p ON p.code = i.product_code
WHERE d.received_qty > 0
  AND po.status IN ('approved', 'partial', 'received', 'processing', 'completed', 'cancelled')
  AND w.level = 1 AND w.warehouse_type <> 4 AND w.is_active = 1
  AND EXISTS (SELECT 1 FROM tab_warehouse s WHERE s.parent_id = w.id AND s.is_active = 1 AND s.uses_stock_ledger = 1)
  AND p.is_stock_item = 1 AND p.item_role <> 5
  AND NOT EXISTS (SELECT 1 FROM tab_stock_doc_line l JOIN tab_stock_doc sd ON sd.id = l.doc_id
                  WHERE l.source_line_id = d.id AND sd.source_id = d.po_id)
  AND NOT EXISTS (SELECT 1 FROM tab_po_receipt_delta r WHERE r.delivery_id = d.id)
ORDER BY po.code, d.delivery_no;
```

Lần giao có *Trước bật sổ* hay *Đã bỏ qua* nằm ở `tab_po_receipt_delta` nên không bị đếm. Câu không xét lần giao chỉ thiếu một
phần (đã có phiếu nhưng thiếu số): phần đó xem ở nhãn *Lệch* trên màn.

## 4. Migration

36 migration mới ở chuỗi ERP (đọc 25/12 đêm; bản 0.8 ghi 35, bản 0.7 ghi 33, bản 0.6 ghi 32, bản 0.5 ghi 24) và 1 migration ở chuỗi dịch vụ AI (cuối mục), chạy tự động khi `api` khởi động (`start.prod.sh`: `alembic upgrade head` rồi `python -m app.seed_prod`).

| Thứ tự | Migration | Phần | Việc |
|---|---|---|---|
| 1 | `stock810` | Kho | Bảng sổ kho, phiếu kho, loại nhập xuất; cột mới của danh mục kho |
| 2–4 | `sanpham809`, `sanpham811`, `phaply812` | Sản phẩm | P1, P2 tính chất, P3 pháp lý |
| 5–8 | `stock812`, `stock813`, `stock814`, `stock815` | Kho | Phiếu thay cho, kiểm kê nhẹ, thủ kho nhận hàng, kho ba cấp |
| 9–10 | `dinhmuc814`, `mancc815` | Sản phẩm | Định mức, mã theo NCC |
| 11 | `gopsp817` | gộp | |
| 12–14 | `stock818`, `stock819`, `stock820` | Kho | Kho Đang vận chuyển, kho con hệ thống, kiểu phiếu chuyển |
| 15–16 | `fvsess818`, `procgc818` | Sản phẩm, gia công | Thời lượng xem công thức; hợp đồng, giấy phép nơi gia công |
| 17–18 | `gopfv820`, `gopfv821` | gộp | |
| 19–21 | `cr823stxt`, `stock822`, `stock823` | Sản phẩm, Kho | Chữ tìm kiếm sản phẩm; chuyển hai bước; tình trạng nhận |
| 22 | `gopsp823` | gộp | |
| 23–24 | `stock824`, `stock825` | Kho | Nhóm phiếu nhập; ngăn đi, ngăn đến của loại nhập xuất |
| 25–27 | `stock826`, `stock827`, `stock828` | Kho | Cờ *Hỏi khoản mục chi phí* của loại nhập xuất; nguồn lô của dòng phiếu; sổ seri (hai bảng mới) |
| 28–29 | `bomfee876`, `bomfee880` | Sản xuất | Thêm bảng `tab_bom_fee` rồi gỡ ngay (bản sau xóa bảng và các dòng quyền khóa `bom_cost`). Prod chưa có hai thứ đó nên chạy liền hai bản thì không còn gì |
| 30–32 | `grpreq888`, `barcode889`, `attrtpl890` | Sản xuất | Cột ô bắt buộc theo phân loại; cột mã vạch sản phẩm (chỉ mục duy nhất, NULL là chưa có); bảng mẫu thuộc tính (rỗng) |
| 33 | `attrsec895` | Sản xuất | Bảng `tab_attribute_section` (nhóm hiển thị của thuộc tính) với bốn nhóm ban đầu, cột `tab_attribute.section_id`; xếp nhóm cho các thuộc tính chuẩn theo `code` (ghi vào dòng thuộc tính đang có). Chạy lại được: đã có bảng thì không dựng, không nạp lại nhóm |
| 34 | `asonce810` | Trợ lý AI | Bảng `tab_assistant_once`: dấu *bản nháp đã xác nhận* của `confirm_draft` qua cổng MCP, mỗi bản nháp một phiếu |
| 35 | `asoffer810` | Trợ lý AI | Cột `tab_assistant_message.offers` (MEDIUMTEXT, cho phép null): thẻ đề xuất còn sau khi tải lại trang |
| 36 | `stock829` | Kho | Ngày hóa đơn trên phiếu kho (`c42c11f30`): lọc *Chưa có số hóa đơn*, ô Ngày hóa đơn sửa được sau xác nhận |

**Chuỗi dịch vụ AI** (`migrations_agent`, DB `agent_hub`): `agent0018` thêm cùng cột `offers` vào `tab_assistant_message` (cặp với `asoffer810`). Phải chạy TRƯỚC khi dịch vụ AI chạy mã mới: mã mới ghi cột này mỗi câu trả lời, thiếu cột thì Trợ lý không lưu được tin (bước 5b).

Lưu ý:

- `stock825` điền ngăn cho loại nhập xuất **đang có**; trên prod lúc đó bảng loại còn trống nên không sửa dòng nào. Sau migration,
  `seed_prod` chèn 38 loại kèm sẵn ngăn (`ensure_stock_reasons`), cùng thương hiệu DEGO cho mã chưa có thương hiệu.
- Migration chỉ thêm bảng, thêm cột, trừ `bomfee880` (xóa bảng và dòng quyền chính `bomfee876` vừa thêm, xem bảng) và `attrsec895` (điền `section_id` cho thuộc tính chuẩn có sẵn, không đổi giá trị thuộc tính của mã nào). `stock815` thêm sáu dòng máy tạo vào danh mục kho: `KHOTONG` (Kho tổng), `VANCHUYEN` +
  `VANCHUYEN1` (Đang vận chuyển), `KHOCANG` + `KHOCANG1` + `KHOCANGQ` (Kho cảng). 20 kho có sẵn giữ cấp 2, chưa xếp. Nếu prod đã có
  một kho người dùng tự đặt trùng một trong sáu mã đó thì migration **dừng** kèm câu báo (không ghi đè): kiểm trước, mục 10.
- Đo thời gian chạy: chưa đo trên bản chép của DB prod (mục 10).
- Đơn vị tồn theo id **không có migration riêng**: `sanpham809` điền `stock_unit_id` cho mã có chữ đơn vị khớp danh mục; từ đó bộ đồng bộ Sản phẩm tự nối id khi thêm hay đổi tên đơn vị. Kiểm ở 8.1 dòng 6.

## 5. Công tắc

| Công tắc | Mặc định trong mã | Đợt này | Vì sao |
|---|---|---|---|
| `uses_stock_ledger` từng kho (danh mục kho) | 0 | **giữ 0 ở lần A**; lần B bật qua `kho_ba_cap_ghi.py` | Bật là nhận hàng ĐMH ở kho đó sinh phiếu kho, đồng bộ hai chiều |
| Duyệt phiếu kho (`ApprovalSwitch` của `stock_doc`) | tắt | **giữ tắt**; bật khi chủ dự án khai luồng duyệt phiếu kho trên prod | Chưa có luồng duyệt phiếu kho trên prod; dev cũng đang tắt. Bật thì duyệt phiếu kho qua Trợ lý / MCP (nhóm G7 `approve`) mới có việc |
| `STOCK_DISTINCT_CONFIRMER` (luật 21, người hủy khác người lập) | bật | giữ bật | |
| `STOCK_BACKDATE_DAYS` (luật 19) | 7 | giữ 7 | Lúc nạp tồn ban đầu ghi lùi ngày chốt thì cần người có `stock.approve` xác nhận |
| `STOCK_AGE_SLOW_DAYS` / `STOCK_AGE_DEAD_DAYS` / `STOCK_STORAGE_COST_PCT` | 90 / 180 / 0 | giữ | |
| `PACKAGING_BOM_SOURCE_SHARED` (duoc-CR-825) | tắt | **giữ tắt** | Bật là Giá NVL đọc định mức chung; người phụ trách Sản phẩm quyết riêng |
| `FORMULA_VIEW_TIMING_ENABLED` (duoc-CR-818) | bật | hỏi người phụ trách Sản phẩm | |
| `LEGAL_EXPIRY_WARN_DAYS` / `PROCESSOR_EXPIRY_WARN_DAYS` | 180 / 90 | giữ | |
| Nhóm công cụ AI `stock` (tra seri, chi tiết một mã) ở màn cấu hình cổng MCP (G7) | tắt | **bật lúc phát hành**, sau kịch bản 8.1 | [Công cụ AI Kho](../261223-cong-cu-ai-kho/plan.md) mục 9.1; dev đã bật cho chủ dự án thử |
| Nhóm công cụ AI `stock_write` (lập phiếu kho Nháp, xác nhận phiếu qua Trợ lý) ở G7 | tắt | **bật lúc phát hành** nếu chủ dự án gật | Có ghi sổ kho; chỉ bật khi đã có kho bật sổ (sau lần B) |
| Nhóm công cụ AI `approve` (duyệt phiếu qua AI) ở G7 | tùy prod | giữ như prod đang đặt | Nhóm này đang bật thì tự có duyệt phiếu kho, nhưng chỉ có việc để duyệt khi công tắc duyệt phiếu kho ở dòng trên bật |

| Trần câu hỏi Trợ lý mỗi người mỗi ngày (`ai_daily_msg_limit`, bảng `tab_setting`) | theo cấu hình | **giữ nguyên giá trị prod đang đặt** | Dev đang 500 để chạy nhiều lượt kiểm trong ngày (chủ dự án gật trong phiên A1); đó là dữ liệu cài đặt của DB dev, không đi theo mã nên đợt này không đổi gì trên prod |
| Màn **Kho ▸ Mã chưa có đơn vị** | không có công tắc | lên cùng lần A | Thấy màn: quyền sửa Sản phẩm **hoặc** quyền xem Kho; nút **Ghi đơn vị** cần quyền sửa Sản phẩm, **Nhập Excel** cần quyền nhập Sản phẩm (A1 chốt 24/12). Không migration, không ghi gì cho tới khi người dùng bấm Ghi |

Không cần thêm biến nào vào `.env` prod: các biến mới đều có mặc định trong `config.py`.

## 6. Các bước

### 6.1 Lần A: mã

1. **Local:** gộp erp-v2 vào main bằng merge (không rebase), thêm bản ghi 2.35.0 (2.34.0 đã dùng cho bao-CR-821 ngày 23/12/2026); chạy cổng: ruff, `alembic heads` một đầu, bài
   kiểm Kho và Sản phẩm theo thư mục, typecheck + vitest frontend-v2, `kiem_tai_lieu.py`. Đẩy main bằng lệnh riêng.
2. **Chỉ đọc trên prod, trước khi đẩy:** `alembic current` (phải là `vpnreset805`), `git status` cây prod rỗng; đếm số dòng
   `tab_warehouse`, `tab_inventory`; chạy `kho_dem_pham_vi_own.py` (chỉ đọc) để biết bao nhiêu tài khoản có `stock` phạm vi
   *của mình*. Dịch vụ AI: ghi lại HEAD của thư mục agent-hub trên prod, `alembic -c alembic_agent.ini current` trong
   `agent-api`, và các tệp compose cụm đang chạy (`docker compose ls`, nhãn `com.docker.compose.project.config_files`) để bước 5b
   dựng đúng bộ tệp.
3. **Dump** trước khi đụng: `~/deploy_prod_1910.sh dump`, ghi tên tệp.
4. Kéo mã theo mục B.2 của quy trình deploy; kiểm HEAD đúng mã main mới.
5. Dựng lại `api`, `celery-worker`, `celery-beat`, `erp`, `web` (luôn có `-f docker-compose.production.yml`). Chờ `api` chạy xong
   migration (lâu hơn đợt thường, xem log).
5b. **Dựng lại dịch vụ AI agent-hub** (A1 đã làm tay trên dev 24/12): ở thư mục agent-hub của prod, kéo đúng mã main mới (merge
   fast-forward, không rebase); `docker compose -f docker-compose.agent-hub.yml [tệp phụ như bước 2 đọc được, dev dùng
   docker-compose.agent-hub.nobot.yml] build agent-api agent-worker agent-beat`; rồi **chạy migration trước**:
   `docker compose ... run --rm --no-deps agent-api sh -c "cd /app && alembic -c alembic_agent.ini upgrade head"` (lần này có
   `agent0018`); kiểm `alembic -c alembic_agent.ini heads` = `agent0018`; rồi mới `up -d --no-deps agent-api agent-worker
   agent-beat`. Làm ngược (up trước, migration sau) thì trong khoảng giữa Trợ lý không lưu được tin. Không đụng bot, không đổi `.env.agent`. Kiểm nạp được: log `agent-api` 2 phút đầu không traceback.
6. Kiểm: `alembic current` = `stock829`; dịch vụ AI `agent0018`; số loại nhập xuất = 38; kịch bản 8.1.
7. **Bài trợ giúp:** các `seed_help_*` mới so với main: `hop_dong_giay_phep_gia_cong_cr818`, `san_pham_dinh_muc_ma_ncc_cr820`,
   `san_pham_man_hinh_cr824`, `gia_nvl_dinh_muc_chung_cr825`, `duyet_dau`, `ke_toan_vpn` (hai bài cuối kiểm xem prod đã có
   chưa, mục 10); và **`seed_help_kho.py`** (thẻ *Hướng dẫn sử dụng Kho*, 21 bài: chạy `--dry-run` trước để kiểm tiêu đề không trùng
   và đủ ảnh; chạy thật thì tải ảnh `scripts/help_kho/hinh/` lên kho tệp với key `{env}/help_center/kho/<tệp>`; bài 21 *Hỏi tồn, số
   seri và lập phiếu Nháp bằng Trợ lý AI* chưa có ảnh, không chặn); rồi `reindex_help_rag.py --purge-orphans --dry-run`, sau đó
   chạy thật.

### 6.2 Lần B: dữ liệu (mỗi dòng chạy khô, chủ dự án gật, rồi `--apply`)

**Chủ dự án chốt 23/12/2026:** số tồn cũ trên prod bỏ, không chuyển sang Kho mới. Tồn đầu và lần nhận sau ngày chốt đưa vào bằng
[màn đồng bộ dữ liệu kho](../261223-dong-bo-du-lieu-kho/plan.md); màn này đã gác 23/12/2026 (chưa làm), nên vẫn giữ bước B9.
[Quy đổi đơn vị](../261223-quy-doi-don-vi-tinh/plan.md) đợt 1 phải xong trước Lần B.

| # | Script | Việc | Ai cần biết | Điều kiện |
|---|---|---|---|---|
| B1 | `kho_ba_cap_xep_loai.py` | CHỈ IN bảng xếp loại 20 kho | Chủ dự án duyệt bảng | Sau lần A |
| B2 | `kho_ba_cap_ghi.py --apply` | Gán loại địa điểm, tạo kho vật lý + kho con, **bật sổ mọi kho con** | Thu mua (từ lúc này nhận hàng ĐMH sinh phiếu kho) | Bảng B1 đã duyệt. **Trước đó đặt loại địa điểm cho 12 kho** ở màn Danh mục kho (mục 10.1 ý 3); không thì script bỏ qua các kho đó. Chạy thử trên bản chép DB prod trước (mục 10.1) |
| B2b | Gắn công ty **DEGO HOLDING** cho kho vật lý **Dego Cần Thơ** và **Kho Lab Dego** ở màn chi tiết kho vật lý (ô công ty quản kho) | Chủ dự án chốt 25/12/2026. **Trên dev ĐÃ gắn** (25/12, qua màn, sau khi nới luật N3 cho ca gắn lần đầu ở `3b5145eaf`). **Ràng buộc cho prod:** gắn công ty TRƯỚC khi kho có phiếu hay dòng sổ đầu tiên (kể cả nạp tồn đầu B9), hoặc tạo kho vật lý kèm công ty ngay từ đầu. Từ đó phiếu kho lập ở hai kho này lấy sẵn công ty DEGO HOLDING (ĐMH không ghi công ty thì nhận hàng cũng lấy công ty của kho), Trợ lý ghi nguồn *(công ty quản kho)* | Thủ kho hai kho, kế toán | Sau B2 (kho vật lý mới có sau B2), TRƯỚC B9 và trước phiếu đầu tiên của hai kho. Làm tay trên màn, không script; ngăn con để trống, máy lấy công ty của kho cha |
| B3 | `kho_gop_ngan_dung_duoc.py --apply` | Rút gọn: mỗi kho vật lý một ngăn Dùng được; đổi tên Hủy thành Chờ hủy | | Có bước đầu sửa loại ngăn theo tên (bẫy gặp trên dev 17/12) |
| B4 | `kho_dien_ma_misa_kho_vat_ly.py --apply --set "Dego Cần Thơ=KHO DEGO CT"` | Một mã Misa cho một kho vật lý | Kế toán | Mã Misa của Dego Cần Thơ đã chốt 17/12 |
| B5 | `kho_dien_loai_ma_theo_phan_loai.py --apply` | Điền Loại mã (`tab_product.item_role`) theo Phân loại cho mã đang trống; có nhật ký từng mã | **Người phụ trách Sản phẩm** (cột thuộc phần Sản phẩm) | Báo trước khi chạy |
| B6 | Gán thủ kho trên màn chi tiết kho vật lý | Thủ kho chỉ nhận kho vật lý, nên làm sau B2 | Thủ kho | `kho_doi_thu_kho.py` chỉ cần nếu prod có dòng gán ở kho con (dự kiến không có) |
| B7 | Tick quyền cho vai trò | Vai trò mẫu Kho (`stock_coordinator`, `stock_manager`, `stock_accountant`...) được `seed_prod` tạo nếu chưa có; vai trò đã có không đổi; gán người làm tay | Quản trị | Không bật `SEED_FORCE_SYNC` |
| B8 | `fill_stock_item_master.py <tệp> --apply`, **hoặc** màn **Kho ▸ Mã chưa có đơn vị** | Điền đơn vị cho mã đang trống đơn vị (ghi chép 10/12: khoảng 94% mã trống), khai mã có tồn mà ERP chưa có. Màn gợi ý đơn vị theo các lần đã mua, người phụ trách Sản phẩm tự chọn rồi Ghi, hoặc xuất / nhập Excel; không cần lập trình chạy script | Người phụ trách Sản phẩm | Script chờ phòng Sản xuất gửi bản mới tệp sổ vật tư bao bì; màn dùng được ngay sau lần A |
| B9 | `import_stock_opening.py <tệp> --apply` | Phiếu NHÁP *Nhập tồn ban đầu*, mỗi kho + công ty một phiếu; người có quyền xác nhận | Điều phối kho | Sau B8; chọn ngày chốt từng kho (tài liệu 07 mục 3: một kho thử trước, chạy song song hai tuần) |

**Trước khi nạp dữ liệu thật (B8, B9): ba điểm chờ kiểm.** Nguồn: báo cáo đối chiếu vòng 2, nhóm A (25/12). Mã sửa đã có ở erp-v2,
Agent 5 chưa kiểm xong, nên ghi là *chưa kiểm*, không phải lỗi:

| Điểm | Mã sửa đã có | Kiểm gì |
|---|---|---|
| Script nạp tồn ban đầu không có cột đơn vị | `a1cdf3799` (Việc C: cột Đơn vị tùy chọn, giá theo đơn vị tồn, danh sách cần kiểm kê lại); `df3936f87` (danh sách kiểm kê lại chỉ gồm dòng số âm, số 0 đếm riêng) | Chạy khô B9 trên bản chép DB với tệp có cột Đơn vị khác đơn vị tồn; danh sách kiểm kê lại không lẫn dòng số 0 |
| Script nạp tồn tạo lại kho con theo loại hàng | `9aad0e0c5` (tên kho `*_DEGO` không tìm thấy thì gom về nhóm kho nhà máy Dego Cần Thơ; `--prepare` không còn tạo kho mới, không biến Dego Cần Thơ thành kho tổng) | Chạy khô B9: không sinh ngăn VTBB_DEGO, Dego Cần Thơ vẫn là kho vật lý |
| Luật chạy thử trước khi nạp thật (tài liệu 07, `405bb79bf`) | | Chạy thử B9 trên bản chép dữ liệu, đọc đủ bốn con số: nạp được · không nạp vì đơn vị · số âm cần kiểm kê lại · bỏ qua vì số 0; chủ dự án xem bốn số rồi mới `--apply` |
| Nhận hàng theo ĐMH tự điền đơn vị tồn cho mã chưa có đơn vị | `549875858` (Việc B: chỉ tự điền khi màn *Mã chưa có đơn vị* cũng chọn sẵn đúng một đơn vị) | Nhận một ĐMH có mã chưa có đơn vị, hai đơn vị ứng viên: không tự điền |
| Quy cách lần nhận trước áp không phân biệt nhà cung cấp | `c473d1f53` (Việc A), sửa rà `b3a10ab1c` | Hai nhà cung cấp cùng một mã, quy cách khác nhau: mỗi nhà nhớ quy cách của mình |

Không chạy: `kho_doi_ton_chua_thuong_hieu.py` (sổ kho prod trống), các script `kiem_*` và `nap_thu_*` (chỉ cho máy lập trình).

### 6.3 Không mang lên prod

- **Nhóm tài khoản demo Kho** trong menu *Đổi tài khoản nhanh* (mã đẩy 25/12 ở `86d4a7016`, bao-CR-822; **đã seed trên dev
  sáng 25/12**: KHO_TK, KHO_QL, KHO_KT, KHO_QL dùng ở chặng 1 luồng KHO-DEMO): không tạo tài khoản demo trên prod, không chạy script tạo tài khoản kiểm thử nào trên prod. Tệp
  `backend/app/seed_tai_khoan_kho.py` nằm trong ảnh `api` của prod nhưng tự từ chối khi `APP_ENV` là prod. Bước kiểm trước phát
  hành có chạy `kiem:bundle`, ba mã `KHO_*` đã nằm trong danh sách cấm. Menu *Đổi tài khoản nhanh* chỉ hiện khi build có
  `VITE_DEVELOPER_MODE=dev` (`demo-account-switcher.tsx`); bản build `erp` prod không khai biến này nên không có menu.
- Dữ liệu kiểm thử trên dev (phiếu *[DEMO]*, nhóm để dành demo, trần câu hỏi 500): ở DB dev, không đi theo mã.

## 7. Sao lưu và quay lui

| Lúc | Sao lưu | Quay lui | Mất gì |
|---|---|---|---|
| Trước lần A | Dump toàn DB (mục 6.1 bước 3); ghi main cũ `11e853908` (bản 0.5 ghi `e88686999`, nay main đã lên 2.34.0) | **Lỗi nặng:** main về `11e853908`, dựng lại năm container và cụm agent-hub, nạp lại dump. **Lỗi nhẹ:** sửa và đẩy bản vá | Nạp dump làm mất mọi dữ liệu ghi sau giờ đẩy (cả Thu mua), nên đẩy ngoài giờ làm và quyết nhanh trong 30 phút đầu |
| Trước mỗi bước B2..B9 | Dump riêng, ghi tên | Script không có lệnh lùi: nạp lại dump của bước đó | Dữ liệu ghi sau giờ chạy bước |
| Sau khi kho đã chạy sổ | | Thu quyền `stock_doc`, `stock` của các vai trò (tài liệu 07 mục 4): menu Kho biến mất, phòng quay lại sheet | Không mất sổ cũ của Thu mua |

Không dùng migration lùi (`alembic downgrade`) qua bốn migration gộp: chưa thử, mục 10.

## 8. Kịch bản thử sau khi lên

### 8.1 Sau lần A (chỉ đọc, không tạo dữ liệu)

| # | Làm | Phải thấy |
|---|---|---|
| 1 | Health và trang ERP | HTTP 200; log `api`, `celery-worker` 3 phút đầu không có traceback (vài `ClientDisconnect` phút đầu là bình thường) |
| 2 | `alembic current`; đếm `tab_stock_reason` | `stock829` (dịch vụ AI `agent0018`); 38 loại, ngăn đi / ngăn đến đã điền |
| 3 | Mở màn Kho tổng, Danh mục kho, Loại nhập xuất, Báo cáo kho | Mở được; danh mục có 20 kho cũ cộng sáu dòng máy tạo; Báo cáo kho tổng quan ra số 0 (sổ trống) |
| 4 | Mở một ĐMH đang giao hàng | Ba ô nhận hàng như cũ; không có báo lỗi đồng bộ sổ kho |
| 5 | Màn Sản phẩm, màn Giá NVL (v1 và v2) | Mở được; số Giá NVL như trước khi đẩy (công tắc nguồn định mức tắt) |
| 7 | Dịch vụ AI: `alembic -c alembic_agent.ini current` = head; màn cấu hình cổng MCP (G7, AI của tôi › quản trị) | Có nhóm **Kho** (`stock`) và **Kho ghi** (`stock_write`), cả hai tắt; nhãn nhóm duyệt có *phiếu kho*. Thiếu nhóm là agent-hub chưa dựng lại (làm lại bước 5b). Bật nhóm theo mục 5 |
| 8 | Màn **Kho ▸ Mã chưa có đơn vị** bằng tài khoản có quyền xem Kho mà không có quyền sửa Sản phẩm, rồi bằng người phụ trách Sản phẩm | Mở được, dòng đầu đếm số mã còn phải điền; tài khoản không có quyền sửa Sản phẩm không thấy nút Ghi đơn vị. Không bấm Ghi ở bước này |
| 9 | Menu Kho; dán đường cũ `/inventory/serials` | Không còn mục *Số seri*; đường cũ chuyển sang Tồn kho. Gõ một chuỗi vào ô tìm Tồn kho không báo lỗi (sổ seri prod trống) |
| 10 | Trợ lý web: hỏi *mã &lt;một mã có thật&gt; còn bao nhiêu* bằng tài khoản có quyền xem Kho; Trung tâm trợ giúp mở thẻ *Hướng dẫn sử dụng Kho* | Trợ lý trả tồn 0 theo sổ kho trống, không lỗi (công cụ chạy ở agent-hub, cần bước 5b); thẻ có 21 bài, bài 21 nói về Trợ lý |
| 11 | Câu đếm Q-I2 ở mục 3.4 | 0 dòng (prod chưa bật sổ kho nào trước lần B) |
| 6 | Đếm mã có chữ đơn vị khớp danh mục mà `stock_unit_id` trống (câu 1 ở [plan 261224](../261224-don-vi-ton-theo-id/plan.md) mục 4); kèm câu 3 đếm rộng không cần khớp | Câu 1 bằng 0. Câu 3 khác 0 thì xem từng mã. Kho đọc đơn vị tồn theo id; khác 0 thì các mã đó bị chặn lập phiếu, sửa dữ liệu theo plan 261224 (xin xác nhận riêng). A1 đọc prod 24/12: 825 mã có chữ khớp, `sanpham809` sẽ điền id. Mã còn thiếu id thì điền ở màn *Mã chưa có đơn vị* (dòng 8), không cần script |

### 8.2 Sau lần B, ở một kho thử

1. Màn Kho tổng: kho thử hiện là kho vật lý, có ngăn Dùng được ẩn, Lỗi, Chờ hủy.
2. Thủ kho kho thử nhận một lần giao ĐMH thật: sinh phiếu nhập, tồn kho thử tăng đúng số; ĐMH ghi đúng số nhận.
3. Lập phiếu xuất nháp: ô Kho chỉ kho vật lý; ô Lấy từ theo loại nhập xuất; xuất vượt tồn bị báo *Không đủ tồn* nêu công ty.
4. Người hủy khác người lập (luật 21): người lập bấm hủy bị chặn.
5. Báo cáo kho tổng quan ra số của kho thử; chi tiết mã có biểu đồ Hàng vào ra.
6. Thu mua ghi một lần giao trên ĐMH với mã KHO VẬT LÝ của kho thử (Q-I2): sổ kho ngăn Dùng được tăng đúng số, không có nhãn *Lệch*; chạy lại câu đếm mục 3.4 vẫn 0 dòng. Khác 0 thì thủ kho gỡ bằng nút **Ghi vào sổ kho** từng lần giao.

Phiếu thử ở bước 3 để nháp rồi xóa; không xác nhận phiếu giả trên prod.

## 9. Tin xin duyệt

Theo luật *xác nhận một lần trước khi đẩy prod*, mỗi lần một tin, gật xong chạy trọn:

- **Lần A:** đổi lớn (Kho, Sản phẩm, hợp đồng gia công, công cụ AI Kho lên prod cùng lúc, dựng lại cả agent-hub); 36 migration
  ERP và 1 migration dịch vụ AI chỉ thêm bảng / cột (trừ `bomfee880` gỡ đúng thứ `bomfee876` vừa thêm, `attrsec895` xếp nhóm cho thuộc tính chuẩn), có ghi vào danh mục kho; không đổi dữ liệu Thu mua; mọi
  kho chưa bật sổ; quay lui bằng dump + main `11e853908`, mất dữ liệu ghi sau giờ đẩy.
- **Lần B:** liệt kê từng script B1..B9 sẽ chạy, kết quả chạy khô (số kho, số mã, số dòng), ai đã được báo (Thu mua, người phụ
  trách Sản phẩm, kế toán); quay lui bằng dump của bước.

## 10. Chỗ chưa chắc

| # | Điểm | Cách gỡ |
|---|---|---|
| 1 | Alembic prod có đúng `vpnreset805` không | **Đã gỡ 21/12:** A1 đọc prod (chủ dự án cho phép), đúng `vpnreset805` |
| 2 | Bài `ke_toan_vpn`, `duyet_dau` có trên prod chưa: hai tệp seed có ở erp-v2 mà không có ở main, dù duoc-CR-805 đã lên prod | Hỏi người phụ trách Sản phẩm, hoặc tra bài trên Help Center prod |
| 3 | Prod có kho nào mang mã `KHOTONG`, `VANCHUYEN`, `VANCHUYEN1`, `KHOCANG`, `KHOCANG1`, `KHOCANGQ` không (có thì `stock815` dừng); thời gian chạy 32 migration | **Phần mã kho đã gỡ 21/12:** prod không có mã nào trong sáu mã, `stock815` không vướng. **Còn** thời gian chạy 33 migration | Đo thời gian bằng cách chạy thử trên bản chép DB prod ở máy riêng (như `procurement_rehearsal` trên VPS 2), chủ dự án gật trước vì chép DB prod |
| 4 | `alembic downgrade` qua bốn migration gộp chưa thử | Không dùng; quay lui bằng dump |
| 5 | Quy trình deploy mục B.4 ghi *prod không có service `erp`*, nhưng script 2.33.1 dựng `erp` | Xem `docker compose -f docker-compose.production.yml config --services` trên prod (chỉ đọc) |
| 6 | Tài liệu 07 mục 3 bước 5 ghi *prod không tự nạp vai trò mẫu*; mã `seed_prod` lại tạo vai trò chuẩn chưa có (gồm vai trò Kho) | Đọc danh sách vai trò prod sau lần A, sửa tài liệu 07 theo kết quả |
| 7 | Tài liệu 07 bước 3 (agent chấm 122 tình huống nghiệm thu trên mã thật) chưa thấy biên bản | A1 xác nhận trước lần A |
| 8 | Bản mới tệp sổ vật tư bao bì cho B8, B9 | Chờ phòng Sản xuất |
| 9 | Nhãn ô Kho nhận ở màn nhận hàng còn ghi *Kho tổng › Kho X*, ô lọc màn nhận hàng còn danh sách kho phẳng (hở nhỏ ghi 17/12) | Sửa trước lần B hoặc chấp nhận |

### 10.1 Mã kho có dấu, khoảng trắng, gạch ngang, dấu chấm

Prod có 20 kho, mã chính là tên: *Agama, Hà Long, Âu Việt, Basel, Dego Cần Thơ, Niềm Tin Việt, Đại Tâm, Pesticidex, Yamato, ATC,
Agrifuture, Thu Loan, Thái Nông, An Nông, Kho Dr. Xanh, Kho B18, Kho C1-2, Kho F49 - Icare, Kho Lab Dego, ADU*. Đọc mã các bước có
ghi (chỉ đọc mã, không chạy):

| # | Chỗ | Kết quả đọc mã | Rủi ro |
|---|---|---|---|
| 1 | `stock815` | Chỉ thêm sáu dòng máy tạo theo mã cố định, không dựng mã từ tên kho cũ | Không |
| 2 | Mã kho vật lý MỚI (`kho_ba_cap_ghi._free_site_code`) | Kho đã dùng ở ĐMH / YCMH / tồn mà không có cha thì tạo kho vật lý mới. Mã dựng bằng `to_plain_code`: bỏ dấu, bỏ mọi ký tự không phải chữ số, viết hoa, cắt 20 ký tự, thêm `VL` / `VL2`.. nếu trùng. Ví dụ *Dego Cần Thơ* thành `DEGOCANTHO`, *Kho F49 - Icare* thành `KHOF49ICARE`, *Kho Dr. Xanh* thành `KHODRXANH`, *ATC* trùng chính nó nên thành `ATCVL`, *Agama* trùng `AGAMA` khi so không phân biệt hoa thường nên thành `AGAMAVL` (như dev). 20 tên prod sau khi bỏ dấu không trùng nhau; dài nhất 13 ký tự, dưới trần `String(25)` | Thấp: mã luôn hợp luật, không vượt độ dài; trùng thì tự thêm đuôi |
| 3 | Loại địa điểm (`SITE_TYPE_GUESS`) | Bảng đoán chỉ có 8 tên: *Dego Cần Thơ, Kho Lab Dego, Agama, Pesticidex, Kho Dr. Xanh, Kho B18, Kho C1-2, Kho F49 - Icare*. So khớp đúng từng ký tự. 12 kho còn lại (*Hà Long, Âu Việt, Basel, Niềm Tin Việt, Đại Tâm, Yamato, ATC, Agrifuture, Thu Loan, Thái Nông, An Nông, ADU*) không có loại thì script in *BỎ QUA* và không xếp | **Trung bình:** phải đặt loại địa điểm cho 12 kho trên màn trước B2 (dev 16/12 gặp đúng việc này). Nếu chữ có dấu trên prod lưu khác dạng Unicode với bảng đoán thì cả 8 tên kia cũng bị bỏ qua: không hỏng gì, chỉ phải đặt tay |
| 4 | Mã kho con (`warehouse_admin.suggest_sub_code`) | Mã kho vật lý bỏ dấu, cắt 22 ký tự, thêm đuôi loại ngăn (`L`, `H`, `G`, `Q`) và số; kiểm trùng trên DB và trong lượt chạy; không vượt 25 | Thấp |
| 5 | Kho chưa dùng, không cha | Thành kho vật lý **giữ nguyên mã cũ** (có dấu, khoảng trắng). Luật mã mới `NewCode` chỉ áp khi TẠO kho; bản đọc ra khai `code: str`; `WarehouseUpdate` và `SiteUpdate` không có ô mã nên sửa kho không bị bắt gõ lại mã | Thấp |
| 6 | Bảng B1 in mã kho vật lý mới dạng `<mã cũ>VL` (vd *Dego Cần ThơVL*), còn B2 tạo mã bỏ dấu (`DEGOCANTHO`) | Chỉ khác chữ in; khóa nối nội bộ của script dùng cùng một chuỗi nên ghi đúng | Thấp, nhưng dễ làm người duyệt B1 hiểu sai: ghi chú khi gửi bảng |
| 7 | Nhận biết kho *đã dùng* (`_used_codes`) | So mã kho trên dòng ĐMH / YCMH / tồn với mã danh mục bằng so khớp đúng từng ký tự trong Python | Thấp: lệch hoa thường, khoảng trắng thừa thì kho bị coi là *chưa dùng*, đi nhánh ý 5 (giữ mã, không tạo kho vật lý mới). Không mất dữ liệu; bảng B1 cho thấy trước |
| 8 | `kho_dien_ma_misa_kho_vat_ly.py --set "Dego Cần Thơ=KHO DEGO CT"` | Bên trái so khớp đúng với tên hoặc mã kho vật lý; mã Misa có khoảng trắng nằm gọn trong `String(50)` | Thấp: không khớp thì in *Bỏ qua --set*, không ghi |
| 9 | `--site <mã>` của `kho_gop_ngan_dung_duoc.py` | Mã có khoảng trắng phải đặt trong nháy (`--site "Kho B18"`) | Thấp |

**Cách thử trước** (cần chủ dự án cho phép vì chép DB prod):

1. Chép DB prod sang một DB thử ở VPS 2 (như `procurement_rehearsal`), mã ở erp-v2 mới nhất (đầu `stock829`); khởi động api trỏ DB thử để chạy migration và
   `seed_prod`.
2. Chạy B1 rồi B2..B4 `--apply` trên DB thử. Soát: mọi kho có kho vật lý; danh sách mã mới; không có câu *BỎ QUA* ngoài 12 kho đã
   biết; `SELECT code, CHAR_LENGTH(code)` không quá 25; đếm trùng mã khi so không phân biệt hoa thường bằng 0.
3. Mở màn Danh mục kho và màn nhận hàng trên DB thử: kho giữ mã có dấu sửa được, ô Kho tìm được bằng tên có dấu và tên bỏ dấu; nhận
   thử một lần giao ĐMH vào một kho mã có khoảng trắng (vd *Kho B18*).
4. Xong thì xóa DB thử.
