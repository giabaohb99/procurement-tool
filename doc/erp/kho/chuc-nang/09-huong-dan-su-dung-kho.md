# 09 — HƯỚNG DẪN SỬ DỤNG PHÂN HỆ KHO TRÊN TRUNG TÂM TRỢ GIÚP

| | |
|---|---|
| Bản | 3.4 |
| Ngày | 29/12/2026 |
| Người viết | Agent 5 (A1 Điều phối giao) |
| Trạng thái | Nháp. Bản 3.4: thêm mục 22 màn Lô hàng và trang một lô (Agent 2, Agent 5); mục 18 phiếu nhập gõ thẳng số lô; mục 12 thẻ Các lô của mã này, đổi trang, sắp xếp, lọc theo ngày; mục 11 ô Nhập gần nhất ([plan 261229](../plans/261229-man-lo-hang-dot-1/plan.md); bốn ảnh chụp trên máy thử cùng mã với dev 6db8f3f17, dữ liệu mẫu LHDEMO; Agent 6). Bản 3.3: bỏ câu về tồn các ngày đã qua ở mục 13, máy đã ghi đúng từng ngày (d218767af, Agent 3; đo trên máy thử; Agent 6). Bản 3.2: tồn của các ngày ở giữa khi Sản xuất sửa, bỏ lần nhập, mục 13 (đo trên máy thử; Agent 6). Bản 3.1: phiếu nhận do Đơn hàng sản xuất sinh cũng không hủy tay được, sửa câu đổi số lô, mục 10 (2e5cdcb4d, Agent 3; đã xem trên máy thử; Agent 6). Bản 3.0: phiếu tự sinh từ Đơn hàng sản xuất và phiếu chuyển ngược phần giảm ở mục 10, cách đọc KB03 ở mục 13, một câu hỏi ở mục 17 (e258d2967, 6d3907877, Agent 3; chữ và số đã xem trên máy thử, chưa xem trên dev; Agent 6). Bản 2.9: đơn ghi kho vật lý thì hàng vào ngăn Dùng được, hai câu báo mới ở mục 2, chữ rê chuột của nhãn *Lệch* ở mục 3, câu *Không đủ tồn* khuôn mới ở mục 6 và 17 (2a2c4b744, ea9814193, Agent 5; Agent 6). Bản 2.8: thiếu quy cách thì bấm *Chọn quy cách* trên dòng chờ, ở mục 2 và 21 (máy chủ 9961460a3, Agent 5; nút trên màn a5c43552b, Agent 2; chữ đã đối chiếu với mã, chưa xem trên dev; Agent 6). Bản 2.7: nhờ Trợ lý xuất Excel lọc thêm được theo số lô và phân loại hàng ở mục 21 (d1fcfb4a1, Agent 3; Agent 6). Bản 2.6: cảnh báo thiếu đơn giá bán ở mục 6 (ec9e7017a); gắn công ty cho kho và điều kiện tắt kho ở mục 15 (3b5145eaf, 854286976; Agent 6). Bản 2.5: mục 21 thêm cách ghi lần nhận theo ĐMH qua ChatGPT, Claude và câu báo hai nửa khi sổ kho chưa ghi (7acbe8ddb, Agent 3; Agent 6). Bản 2.4: theo câu báo Kho mới (e993f70c1, f7165b23d, 5ca1284c6; [bảng soát](../kiem-thu/261225-soat-cau-bao-kho.md)): thiếu quy cách ở mục 2, sửa số nhận và phần chờ ở mục 3, *Không đủ tồn* nêu lô và chủ hàng ở mục 6 (Agent 6). Bản 2.3: mục 21 thêm mục con *Nhờ xuất Excel báo cáo Kho* (năm báo cáo KB03, KB05, KB06, KB08, KB16; Agent 3 8616449ca, plan [261225](../plans/261225-tro-ly-xuat-bao-cao-kho/plan.md); chưa có ảnh; Agent 6). Bản 2.2: mục 20 trích câu kết quả Ghi đơn vị kèm phần nhận đã sang sổ / còn chờ, khung vàng khi còn chờ (máy chủ f41d10c21, Agent 5; giao diện 30dbc7bed, Agent 2). Bản 2.1: ghi đơn vị xong máy tự ghi phần nhận đang chờ vào sổ kho (f41d10c21), mục 2 và mục 20 (Agent 6). Bản 2.0: mục 4 thêm câu phiếu nhập máy sinh theo ĐMH sửa được Số hóa đơn, Ngày hóa đơn (máy chủ ad2602470, Agent 5; giao diện Agent 2). Bản 1.9: câu báo mã chưa có đơn vị tách hai trường hợp theo 09f6b18be (thủ kho ghi: chưa lưu; Thu mua gõ trên đơn: đã lưu, chờ sang sổ), mục 2 và mục 20 (Agent 6). Bản 1.8: trang tổng quan Báo cáo kho thêm ô *Lô sắp hết hạn* mở KB05 lọc sẵn 30 ngày (đối chiếu vòng 2 mục B11; máy chủ 354b01e48, Agent 5; giao diện Agent 2). Bản 1.7: mục 4 thêm ô Ngày hóa đơn (sửa được sau xác nhận) và nút lọc *Chưa có số hóa đơn* ở danh sách phiếu (đối chiếu vòng 2 mục B5; máy chủ c42c11f30, Agent 5; giao diện Agent 2). Bản 1.6: chụp lại ảnh thẻ Lập phiếu nháp ở mục 21 trên dev 0d26c2c6a (dữ liệu DEMO, bấm Bỏ qua, không lập phiếu): thẻ giữ số lô người dùng nói, không còn câu máy bỏ số lô (3c686e4ac; Agent 2). Bản 1.5: máy chỉ tự điền đơn vị lúc nhận hàng khi có đúng một đơn vị chắc chắn (Việc B, 549875858): thêm một dòng *Lỗi hay gặp* ở mục 2, mục con *Nhận hàng khi mã chưa có đơn vị* ở mục 20 (Agent 6). Bản 1.4 thêm ba dòng *Tìm theo số lô* ở mục 18: ô lọc Số lô của KB05, KB02 và nút *Xem mọi phiếu của lô* (hợp đồng [quản theo lô đợt 1](../plans/261225-quan-theo-lo/hop-dong-dot-1.md) M1, M2, G2, G3; máy chủ 2b3684ce7; Agent 2). Bản 1.3 thêm mục con *Tải lại trang, thẻ vẫn còn* ở mục 21 (plan [261225 thẻ còn sau khi tải lại](../plans/261225-the-de-xuat-con-sau-khi-tai-lai/plan.md), giao diện 6b849c5b5; Agent 2). Bản 1.2 sửa mục 2: máy nhớ quy cách riêng theo từng nhà cung cấp (plan [261223](../plans/261223-quy-doi-don-vi-tinh/plan.md) bản 0.5; Agent 6), chữ gợi ý ở ô Quy cách theo hộp Ghi lần nhận c2adaa069 (Agent 2). Bản 1.1 thêm câu ô ký Bộ phận liên quan, Người nhận hàng để trống ký tay ở mục 9 (ý C4 vòng 2 phòng Sản xuất), đổi chữ *Kết quả kiểm* thành *Kiểm lúc giao* ở mục 2 và mục 3, thêm câu ô này không phải kết quả kiểm nghiệm của Lab (hợp đồng [quản theo lô đợt 1](../plans/261225-quan-theo-lo/hop-dong-dot-1.md) G1, G3; Agent 2). Bản 1.0 thêm sáu ảnh mục 21 (ảnh thẻ sau khi bấm Lập phiếu nháp do Agent 4 chụp ở lượt kiểm 6, dev dee0a6022, phiếu DEMO PX00083) (Agent 2, chụp trên dev 7bcf457d9 với dữ liệu DEMO, chỉ hiện thẻ, không bấm nút ghi; tên người và giá đã che) và sửa lưu ý mỗi thẻ chỉ lập một phiếu theo chốt dùng một lần ở máy chủ. Bản 0.9 thêm mục 21 (Hỏi tồn, số seri và lập phiếu Nháp bằng Trợ lý AI; Agent 3, công cụ AI Kho plan [261223](../plans/261223-cong-cu-ai-kho/plan.md), nhãn thẻ theo `frontend-v2/src/modules/assistant/components/stock-*-proposal-card.tsx`); chưa có ảnh, năm chỗ ảnh ghi *chưa có*, chụp trên dev sau. Bản 0.8 thêm mục 20 (Điền đơn vị cho mã chưa có đơn vị, plan [261224 gợi ý đơn vị](../plans/261224-goi-y-don-vi-theo-dmh/plan.md)); năm ảnh chụp trên dev 5c146f647 với mã thật của dev, tên nhà cung cấp đã che, chưa bấm Ghi. Bản 0.7 bỏ màn *Kho ▸ Số seri* (chủ dự án chốt 24/12/2026): mục 19 tra seri qua ô tìm Tồn kho và khối Số seri ở chi tiết mã, bỏ ảnh màn cũ; link ở dòng báo seri đã ra (mục 11) mở trang chi tiết mã; đường cũ `/inventory/serials` chuyển sang chi tiết mã hoặc Tồn kho. Bản 0.6 thêm tìm theo số seri ở ô tìm Tồn kho, Kho tổng (mục 11), ô Thương hiệu và các chỗ seri ở Chi tiết một mã (mục 12), hai lối tra seri mới (mục 19), theo plan [261223 quét seri](../plans/261223-quet-seri-tim-ton/plan.md) bản 0.4; bốn ảnh chụp trên dev b99b1dfe0 với seri DEMO-IT004 (mã HH00005); ảnh cột Có seri và ảnh seri đã ra DEMO-IT001 chụp trên dev 71e8beee4. Dòng báo seri đã ra ở Tồn kho chưa có ảnh vì dev chưa có mã nào hết tồn mà còn seri đã ra. Bản 0.5 sửa theo rà lượt 2 ([ra-dot-2](../plans/261223-quy-doi-don-vi-tinh/ra-dot-2.md)): câu sửa tay thành *Thiếu 2 Chai so với 10 Thùng × 24 = 240*, mục 3 sửa số nhận nhiều lô theo quy cách bằng đơn vị kho kèm ô số kiện; hai ảnh mục 2 chụp lại trên dev 285c8a807. Bản 0.4 sửa mục 2 (nhận hàng: Nhập theo quy cách), mục 3 (Sửa số nhận theo quy cách), mục 5 (dòng phiếu: ô Quy cách thay Hệ số) theo quy đổi đơn vị đợt 2 (Agent 2, plan [261223](../plans/261223-quy-doi-don-vi-tinh/plan.md)); mục 2 có hai ảnh chụp trên dev e0a5331f9, đơn DEMO-DMH-TM02, không ghi lần nhận. Bản 0.3 thêm mục 19 (Số seri; Agent 2, theo màn dev 65013bd0e, bốn ảnh dữ liệu DEMO). Bản 0.2 thêm mục 18 (ô Lô, hộp Chi tiết lô, Số ngày hạn dùng; Agent 3, theo màn lô cụm D c0d11d925). Seed đã chạy thử ở local (19 bài); chưa chạy trên dev. Mục 16 (Loại nhập xuất) viết theo màn bản mới (Agent 4, 3c4fe1410; dev cc13022db) |
| CR liên quan | bao-CR-810 |

| Mục | Nội dung |
|---|---|
| Giao diện | `frontend-v2/src/modules/inventory`: `pages/receiving-*.tsx`, `stock-doc-*.tsx`, `total-stock-page.tsx`, `stock-lookup-page.tsx`, `stock-item-page.tsx`, `warehouse-site-*.tsx`, `stock-report-*.tsx`, `stock-reason-list-page.tsx`; `components/receipt-*.tsx`, `stock-fill-dialog.tsx`, `stock-doc-line-*.tsx`, `stock-confirm-dialog.tsx`, `stock-cancel-dialog.tsx`, `stock-doc-review-card.tsx`, `transit-*.tsx`, `scrap-draft-dialog.tsx`, `internal-move-dialog.tsx`, `site-*.tsx`, `stock-item-flow-card.tsx`, `stock-report-picker.tsx`, `stock-report-summary.tsx`, `stock-reason-dialog.tsx`, `serial-*.tsx`, `stock-doc-serial-cell.tsx` (trạng thái dev c65473e1a, 19/12/2026) |
| Bài Help Center | Thẻ **Hướng dẫn sử dụng Kho: nhận hàng, phiếu kho, tồn và báo cáo** (`backend/scripts/seed_help_kho.py`, 22 bài con). Mỗi mục dưới đây là một bài, đúng thứ tự trên Trung tâm trợ giúp |
| Hợp đồng kỹ thuật | [`../tai-lieu-ky-thuat/api.md`](../tai-lieu-ky-thuat/api.md) |
| Nguồn | [07 Hướng dẫn cho người mới](07-hdsd-kho-cho-nguoi-moi.md) · [08 Cách thực hiện tổng hợp](08-cach-thuc-hien-tong-hop.md) · [05](05-hdsd-vai-thu-kho.md) · [06](06-hdsd-chuyen-kho-chuyen-huy-in-phieu.md) · [03](03-thu-kho-nhan-hang-theo-dmh.md) · plan [261219 ô chọn kho](../plans/261219-o-chon-kho-theo-kho-vat-ly/plan.md) · [hợp đồng API cụm seri](../plans/261221-lo-han-dung-so-seri/hop-dong-api-seri.md) |

> Nội dung ở đây và ở seed phải khớp nhau. Sửa nhãn nút hay luồng ở màn thì sửa cả bài trong seed lẫn tệp này trong cùng đợt.
> Phần thân tệp sinh từ seed (chuyển HTML sang markdown); liên kết chéo giữa các bài ghi thành *(mục N)*.

**Ví dụ trong bài là giả:** kho *Kho Nhà máy A*, *Kho B*; công ty *Công ty A*, *Công ty B*; mã *NAP-01*, *NHAN-05*, *MAY-01*; seri *SN-24001*. Không dùng tên
người thật, khách hay giá thật.

**Phạm vi chưa có (không hứa trong bài):** chốt sổ tháng, giá tạm khi chưa có hóa đơn, bán nội bộ giữa hai công ty, trả hàng giữ hộ,
ô đặt mức tối thiểu trên màn (hiện quản trị nạp từ tệp).

## Trang đầu: Hướng dẫn sử dụng Kho: nhận hàng, phiếu kho, tồn và báo cáo

### Phân hệ Kho dùng để làm gì?

Phân hệ **Kho** trả lời ba câu hỏi:

1. **Đang có bao nhiêu hàng, nằm ở kho nào?** Ví dụ: nắp chai NAP-01 còn 2.000 cái ở Kho Nhà máy A.
2. **Hàng vào ra lúc nào, theo chứng từ nào?** Mỗi lần hàng vào hay ra đều có một **phiếu kho**. Từ số tồn lần ra được phiếu, từ phiếu lần ra được đơn mua hàng.
3. **Hàng tồn đáng bao nhiêu tiền?** Phiếu nhập mang giá; phiếu xuất tự lấy giá bình quân lúc xuất. Kế toán lấy bảng kê để nhập phần mềm kế toán.

### Ba luật phải nhớ

1. **Tồn chỉ đổi khi phiếu được xác nhận.** Phiếu còn **Nháp** chưa làm đổi số nào.
2. **Không sửa tay số tồn, không xóa phiếu đã xác nhận.** Ghi sai thì hủy phiếu (máy lập phiếu hủy ngược số) rồi lập lại. Xem bài sửa sai (mục 10).
3. **Không cho tồn âm, và tồn tính riêng từng công ty.** Hàng của Công ty A không xuất được trên phiếu của Công ty B, dù nằm cùng kho.

### Các màn trong menu Kho

| Nhóm menu | Màn | Dùng để |
|---|---|---|
| Việc hằng ngày | **Nhận hàng theo ĐMH** | Ghi hàng về theo đơn mua hàng; máy lập phiếu nhập |
| Việc hằng ngày | **Phiếu kho** | Lập phiếu nhập, xuất, chuyển, điều chỉnh; mở phiếu để xác nhận, hủy, in |
| Tồn kho | **Kho tổng** | Tồn cả công ty theo từng mã, mỗi kho vật lý một cột |
| Tồn kho | **Tồn kho** | Tra một mã đang ở đâu, bao nhiêu; chọn dòng để chuyển hủy. Bấm mã để mở **Chi tiết một mã** |
| Tồn kho | **Lô hàng** | Mỗi lô một dòng: còn bao nhiêu, ở kho nào, hạn dùng tới khi nào |
| Tồn kho | **Mã chưa có đơn vị** | Điền đơn vị tồn cho các mã chưa có, theo gợi ý từ các lần đã mua |
| Kiểm soát | **Báo cáo kho** | Tổng quan kho và các mẫu báo cáo KB02 đến KB16, xuất Excel |
| Thiết lập | **Danh mục kho** | Kho vật lý, ngăn riêng, thủ kho, mã kho kế toán, mức tối thiểu |
| Thiết lập | **Loại nhập xuất** | Danh mục lý do nhập xuất và ngăn đi, ngăn đến của từng loại |

Bấm một dòng ở danh sách là mở màn chi tiết; sửa trong màn chi tiết. Bạn chỉ thấy các màn mình có quyền.

### Đọc theo việc bạn cần làm

**Mới dùng:** các chữ cần biết (mục 1) · lỗi thường gặp và câu hay hỏi (mục 17).

**Thủ kho, việc hằng ngày:** nhận hàng theo ĐMH (mục 2) · sửa số nhận, ghi phần lệch (mục 3) · lập phiếu (mục 4) · dòng hàng và đơn vị giao dịch (mục 5) · xác nhận, thiếu tồn, duyệt (mục 6) · chuyển giữa hai kho (mục 7) · chuyển ngăn trong kho (mục 8) · in phiếu (mục 9) · ô Lô, hạn dùng (mục 18) · số seri (mục 19).

**Hỏi Trợ lý AI:** hỏi seri, tồn, lô và nhờ lập phiếu Nháp, xác nhận, duyệt qua Trợ lý (mục 21).

**Sửa sai:** xóa nháp, hủy phiếu, kiểm kê (mục 10).

**Xem số:** xem tồn (mục 11) · chi tiết một mã, biểu đồ Hàng vào ra (mục 12) · màn Lô hàng (mục 22) · màn Báo cáo kho (mục 13) · báo cáo cuối kỳ cho kế toán (mục 14).

**Quản lý kho, quản trị:** thêm kho, ngăn, thủ kho, mức tối thiểu (mục 15) · màn Loại nhập xuất (mục 16) · điền đơn vị cho mã chưa có đơn vị (mục 20).

## 1. Kho — Các chữ cần biết: kho vật lý, ngăn, tình trạng hàng, phiếu kho

*Tóm tắt:* Kho vật lý, Kho tổng, ngăn Dùng được / Chờ kiểm / Lỗi / Chờ hủy / Giữ hộ, Loại mã, phiếu kho và ba trạng thái

### Các chữ trên màn Kho

| Chữ | Nghĩa | Ví dụ |
|---|---|---|
| **Kho vật lý** | Một chỗ để hàng có thật: nhà máy, kho thương mại, nơi gia công, kho cảng | Kho Nhà máy A, Kho B |
| **Kho tổng** | Cộng tồn của mọi kho vật lý, Kho cảng và hàng đang đi đường. Chỉ để xem, không lập phiếu vào Kho tổng | Tổng nắp NAP-01 của cả công ty |
| **Ngăn** | Phần chia trong một kho vật lý theo tình trạng hàng. Mỗi kho có ngăn **Dùng được**; thêm **Chờ kiểm**, **Lỗi**, **Chờ hủy**, **Giữ hộ** nếu cần | 50 chai móp ở ngăn Lỗi của Kho Nhà máy A |
| **Dùng được** | Hàng bình thường, lấy ra dùng ngay được | 3.000 nắp |
| **Chờ kiểm** | Hàng đã về nhưng chưa kiểm xong; tính vào kho tổng, chưa dùng được |  |
| **Lỗi** | Hàng hỏng, móp, sai quy cách; tính vào kho tổng và có giá trị, nhưng không xuất cho sản xuất được |  |
| **Chờ hủy** | Hàng chờ tiêu hủy; **không** tính vào kho tổng nhưng vẫn giữ giá trị để biết mất bao nhiêu |  |
| **Giữ hộ** | Hàng của người khác gửi ở kho mình; không tính vào tồn của mình, không có giá |  |
| **Đang vận chuyển** | Hàng đã rời kho đi, chưa tới kho đến | 100 thùng đang trên xe |
| **Loại mã** | Mã hàng thuộc nhóm lớn nào: Vật tư bao bì, Nguyên liệu, Bán thành phẩm, Thành phẩm, Phí, dịch vụ. Gắn với **mã hàng**, không gắn với kho | Nhãn NHAN-05 là Vật tư bao bì |
| **Phân loại hàng** | Nhóm nhỏ trong Loại mã, đặt ở màn Sản phẩm | Nhãn, Nắp, Chai, Thùng |
| **Phiếu kho** | Chứng từ ghi hàng vào ra. Bốn kiểu: **Phiếu nhập**, **Phiếu xuất**, **Phiếu chuyển**, **Phiếu điều chỉnh** |  |
| **Loại nhập xuất** | Lý do của phiếu. Loại quyết định lấy hàng ở ngăn nào và đưa vào ngăn nào | Xuất sản xuất theo đơn, Phát hiện lỗi |
| **Nháp / Đã xác nhận / Đã hủy** | Ba trạng thái của phiếu. Nháp chưa đổi tồn; bấm xác nhận thì tồn mới đổi; phiếu đã hủy được gỡ bằng một phiếu hủy ngược số |  |
| **Mức tối thiểu** | Số tồn thấp nhất muốn giữ của một mã ở một kho. Xuống dưới mức thì báo thiếu | NAP-01 ở Kho Nhà máy A tối thiểu 1.000 |
| **Mã kho kế toán** | Mã của kho bên phần mềm kế toán. Một kho vật lý một mã |  |

### Vì sao không còn ngăn Bao bì, Nguyên liệu, Thành phẩm?

Trước đây mỗi kho chia ngăn theo loại hàng (bao bì, nguyên liệu, thành phẩm). Đó chỉ là cách gom số chứ không phải chỗ để hàng riêng. Nay đó là **Loại mã** của mã hàng: muốn xem riêng bao bì thì lọc theo Loại mã, muốn hẹp hơn (chỉ nắp, chỉ nhãn) thì lọc **Phân loại hàng**.

### Người lập phiếu chỉ trả lời hai câu

**Hàng ở kho nào** (chọn kho vật lý) và **làm việc gì** (chọn loại nhập xuất). Máy tự biết lấy hàng ở ngăn nào và đưa vào ngăn nào. Một phiếu chỉ đi từ một ngăn: muốn trả nhà cung cấp cả hàng tốt lẫn hàng lỗi thì lập hai phiếu. Xem bài lập phiếu (mục 4).

## 2. Kho — Nhận hàng theo đơn mua hàng (ĐMH)

*Tóm tắt:* Mở đơn, Ghi lần nhận: lần giao, kho nhận, tình trạng hàng, số lượng, nhập theo quy cách (số thùng, quy cách), ngày nhận, lô, kiểm lúc giao; các lỗi hay gặp

### Ai làm, khi nào

Thủ kho của kho nhận, khi xe hàng của nhà cung cấp tới. Danh sách chỉ hiện đơn mua hàng đã duyệt có hàng về kho bạn được giao.

### Tìm đơn

1. Vào **Kho ▸ Nhận hàng theo ĐMH**.
2. Gõ vào ô tìm số ĐMH, mã MISA, nhà cung cấp hoặc mã hàng. Lọc thêm theo **Kho nhận**, **Công ty**, **Thương hiệu**, **Tiến độ nhận** và ngày hẹn giao.
3. Bấm dòng đơn để mở trang **Nhận hàng** của đơn đó.

Ô **Tiến độ nhận** có: *Chưa nhận đủ* (gộp Chờ nhận và Nhận một phần, để xem mọi đơn còn treo), *Chờ nhận*, *Nhận một phần*, *Đã nhận đủ*, và *Lệch sổ kho* (đơn có lần giao đã nhận bên Thu mua mà sổ kho chưa có, tức lần giao có nút **Ghi vào sổ kho**).

Ô ngày hẹn giao: *Hẹn hôm nay*, *Hẹn tuần này* (thứ Hai tới Chủ nhật), *Quá hẹn* (hẹn tới hôm qua mà chưa nhận đủ), *Chọn khoảng ngày…*. Máy chỉ tính lần giao chưa nhận đủ. Ví dụ sáng thứ Hai chọn *Hẹn tuần này* để biết tuần này đơn nào sẽ về mà chuẩn bị chỗ; chọn *Quá hẹn* để báo thu mua đôn đốc nhà cung cấp.

Bấm tiêu đề cột **Hẹn giao gần nhất** để xếp theo ngày hẹn; đơn không có ngày hẹn luôn nằm cuối.

### Đọc trang một đơn

Mỗi mã hàng là một thẻ: dòng số **Đặt**, **Đã nhận**, **Còn lại**, và bảng các lần giao (**Lần**, **Kho**, **SL giao**, **Ngày hẹn**, **Đã nhận**, **Số lần nhận**, **Đối chiếu**, **Kiểm lúc giao**...). Cột Kho ghi tên kho, cùng tên ở các lần nhận. **Số lần nhận** là số phiếu nhập kho của lần giao; ghi *0* khi lần giao đã nhận bên Thu mua mà chưa có phiếu kho (ví dụ nhận trước khi dùng sổ kho). Bấm một dòng lần giao để mở phần chi tiết: các lần nhận đã ghi, nút **Nhật ký**.

### Ghi một lần nhận

1. Ở thẻ mã hàng bấm **Ghi lần nhận** (hoặc **Ghi lần nhận cho lần giao này** trong phần chi tiết lần giao).
2. **Lần giao**: chọn lần đang tới, ví dụ *Lần 1 (Kế hoạch) · còn thiếu 500 cái*. Hàng tới ngoài kế hoạch thì chọn *Lần nhận ngoài kế hoạch (thêm mới)*.
3. **Kho nhận**: chọn kho vật lý nhận hàng. Máy điền sẵn kho của lần nhận trước của dòng đó (hoặc của dòng khác cùng đơn), không thì kho ghi trên đơn. Đơn ghi kho chưa phải kho vật lý (ví dụ tên kho chưa có trong danh mục *Kho*) thì ô để trống, kèm câu *ĐMH ghi kho …, chưa phải kho vật lý; chọn kho nhận thật*: chọn đúng kho hàng về.
4. **Tình trạng hàng**: *Dùng được* (mặc định) hoặc *Lỗi* nếu hàng móp, rách. Ô **Vào ngăn** cho biết máy sẽ để hàng vào ngăn nào, chỉ để xem.
5. **Số lượng** theo đơn vị trên đơn mua hàng và **Ngày nhận** (không được là ngày tương lai). Mở hộp ra là nhập thẳng: đơn đặt theo Chai thì gõ số chai. Hàng tới theo thùng, kiện thì dùng **Nhập theo quy cách**, xem mục dưới.
6. **Lô** (tùy chọn): hàng có số lô, hạn dùng thì bấm **Thêm lô**, điền **Số lô**, **Ngày sản xuất**, **Hạn dùng**, **Số lượng**. Gõ số lô thì máy gợi ý các lô đã có của mã (cùng nhà cung cấp trên đơn); chọn lô cũ thì hai ngày tự điền. Gõ trùng lô cũ mà ngày khác thì dưới dòng ghi *lô … đã có, ngày cũ là …; máy giữ ngày cũ*. Một lần nhận có nhiều lô thì bấm **Thêm lô** lần nữa. Mã đã khai số ngày hạn dùng thì chọn ngày sản xuất là máy tự điền hạn dùng, sửa lại được. Tổng các lô nhỏ hơn số nhận thì hộp ghi *Còn … chưa gán lô*: phần đó máy ghi thành hàng không lô. Ví dụ nhận 40 thùng, lô L01 25 thùng, lô L02 10 thùng: còn 5 thùng không lô. Không cần lô thì bỏ qua bước này. Kho chưa dùng sổ kho thì không có nút **Thêm lô**.
7. **Số seri** (tùy chọn): hàng có số riêng từng cái thì bấm **Số seri**, hoặc nút **Seri** ở dòng lô, rồi dán, quét hay gõ dải số; xem bài Số seri (mục 19).
8. **Kiểm lúc giao** (tùy chọn): bấm *Đạt*, *Thiếu*, *Lỗi* hoặc ghi ngắn tối đa 20 ký tự. Ô này chỉ nói về số lượng và bao bì khi hàng tới, không phải kết quả kiểm nghiệm của Lab.
9. Bấm **Xác nhận**.

### Nhập theo quy cách (đếm theo thùng)

Ví dụ đơn đặt 480 Chai, xe chở tới 10 thùng, mỗi thùng 24 chai:

1. Dưới ô **Số lượng** bấm **Nhập theo quy cách (Thùng, Hộp, Kiện...)**. Hộp hiện ba ô **Số kiện hàng**, **Đơn vị đóng gói**, **Quy cách** và ô **Số vào kho**.
2. Gõ **Số kiện hàng** 10, chọn **Đơn vị đóng gói** *Thùng*.
3. Ô **Quy cách** chỉ có các quy cách của Thùng. Nhà cung cấp trên đơn đã giao mã này lần nào thì quy cách lần trước của họ chọn sẵn (ghi *lần trước của nhà cung cấp này*). Chưa có thì gõ số, ví dụ 36, rồi chọn dòng *Dùng 1 Thùng = 36 Chai*; lần sau số này tự có trong danh sách.
4. **Số vào kho** tự điền 10 × 24 = 240 Chai. Thùng cuối thiếu 2 chai thì sửa thành 238: dưới ô ghi *Thiếu 2 Chai so với 10 Thùng × 24 = 240*, nút **Tính lại** trả về số máy tính. Đổi số thùng hay quy cách thì máy tính lại, số sửa tay không giữ.
5. Bấm **Xác nhận**: kho cộng 238 Chai, đơn còn 242 Chai.

![Ô Quy cách: mã chưa có quy cách Hộp nào, gõ 50 rồi chọn Dùng 1 Hộp = 50 Cái; chưa chọn thì dưới ô nhắc chọn quy cách](../du-lieu/261223-quy-doi-don-vi/quy-cach-o-chon.png)

![Hộp Ghi lần nhận theo quy cách: 40 Bao × 50 = 2.000 Cái, đếm thực tế 1.990 nên sửa tay, dưới ô ghi Thiếu 10 Cái so với 40 Bao × 50 = 2.000](../du-lieu/261223-quy-doi-don-vi/quy-cach-nhan-hang.png)

- **Máy nhớ quy cách riêng cho từng nhà cung cấp.** Ví dụ cùng một mã, nhà A giao thùng 24, nhà B giao thùng 20. Lần đầu nhận 10 thùng của nhà B, máy không chọn sẵn số nào; số 24 vẫn có trong danh sách nhưng ghi là của nhà A. Đếm đúng 20 thì gõ 20, kho cộng 200 Chai. Từ lần sau máy chọn sẵn 20 cho đơn của nhà B, 24 cho đơn của nhà A.
- **Không bắt buộc quy cách.** Kiện mỗi kiện một số khác nhau: chọn *Kiện*, ở ô **Quy cách** chọn *Không có quy cách*, gõ tổng (ví dụ 2.150) vào **Số vào kho**.
- Muốn quay lại gõ số chai thì bấm **Nhập thẳng số Chai** (theo tên đơn vị của mã); số vừa tính được giữ.
- **Đơn đặt theo Thùng** (đơn vị trên đơn khác đơn vị tồn): hộp mở sẵn phần quy cách, đơn vị đóng gói khóa theo đơn. Đơn ghi đã nhận theo số thùng, kho ghi số vào kho. Ví dụ đặt 20 Thùng, nhận 10 Thùng, sửa còn 238 Chai: đơn đã nhận 10 Thùng, kho cộng 238 Chai.
- Kg với Gram, Lít với ML: máy tự đổi theo hệ số chung, không có nút quy cách. Kho chưa dùng sổ kho cũng không có nút này.
- Có quy cách thì **lô** và **seri** chia theo **Số vào kho** (đơn vị tồn), vì số này sửa tay được.

Sau khi ghi, mục **Các lần nhận** ghi *10 Thùng × 24, vào kho 238 Chai* kèm câu *Thiếu 2 Chai so với 10 Thùng × 24*; cột **Đối chiếu** của lần giao ghi *Kho thực nhập 238 Chai, thiếu 2*, Thu mua thấy cùng câu ở đơn mua hàng. Bản in phiếu nhập ghi câu thiếu, thừa ở ghi chú dòng.

**Kết quả:** máy lập phiếu nhập đã xác nhận mang giá theo đơn (thủ kho không thấy giá), tồn tăng ngay, đơn mua hàng cập nhật số đã nhận. Thông báo *Đã ghi lần nhận, phiếu PN…*. Bấm số phiếu ở mục **Các lần nhận** để mở phiếu kho. Lần nhận có lô thì dưới số phiếu liệt kê từng lô kèm ngày sản xuất, hạn dùng và số lượng; phần không lô ghi *Không lô*. Lần nhận theo quy cách thì số từng lô theo đơn vị kho.

Một lần giao có cả hàng tốt và hàng lỗi: ghi hai lần nhận, một lần *Dùng được*, một lần *Lỗi*. Ví dụ giao 1.000 nhãn, 980 tốt, 20 rách: lần đầu 980 Dùng được, lần hai 20 Lỗi.

### Cảnh báo không chặn

- *Tổng nhận … vượt SL đặt …; vẫn ghi được.* Nhận dư vẫn ghi; thu mua xử lý phần chênh.
- *Dòng của đơn chưa tới bước Đã đặt hàng; vẫn ghi được.* Thẻ mã hàng có nhãn *Đơn chưa tới bước Đã đặt hàng*: đơn đã duyệt nhưng Thu mua chưa chuyển dòng sang Đã đặt hàng. Hàng tới thì cứ ghi lần nhận.

### Lỗi hay gặp

| Hiện tượng | Nghĩa là | Làm gì |
|---|---|---|
| *Chưa được giao kho nào. Liên hệ quản lý kho để được giao.* | Tài khoản có vai thủ kho nhưng chưa được gán vào kho | Quản trị gán ở Danh mục kho, tab thủ kho (mục 15) |
| Không thấy đơn trong danh sách | Đơn về kho khác, đơn chưa duyệt, hoặc đã nhận đủ | Hỏi thu mua kho nhận trên đơn; bỏ bớt bộ lọc |
| Nút **Ghi lần nhận** mờ, dưới nút ghi lý do | Ví dụ *Đơn đã hoàn thành*, *Dòng không thuộc kho bạn được giao*, *Bạn chỉ có quyền xem* | Đọc lý do; cần thì báo quản lý kho |
| *… chưa có ngăn Lỗi …; thêm ở màn Danh mục kho hoặc chọn tình trạng hàng khác* | Kho chưa có ngăn Lỗi | Nhờ quản lý kho thêm ngăn, xem bài thiết lập (mục 15) |
| *Phiếu nháp … nằm lại; sửa chỗ vướng rồi bấm Thử ghi lại sổ kho ở đầu màn* | Phiếu nhập chưa xác nhận được (ví dụ thiếu quy cách) | Sửa chỗ vướng rồi bấm **Thử ghi lại sổ kho**; đừng ghi lại lần nhận |
| *Số nhận trên đơn đã lưu nhưng chưa biết 1 Thùng bằng bao nhiêu Chai của mã … với nhà cung cấp này, nên chưa sang sổ kho …* (ở mục **Phần chờ ghi sang bên kia**) | Thu mua đã ghi số nhận theo Thùng trên đơn, mà kho chưa nhận mã này theo Thùng của nhà cung cấp đó lần nào, nên máy không biết một thùng có bao nhiêu | Mở màn Nhận hàng của đơn, ở dòng chờ bấm **Chọn quy cách**, chọn gợi ý hoặc gõ 1 Thùng bằng bao nhiêu Chai rồi bấm **Ghi vào sổ kho**. Ví dụ đơn ghi 10 Thùng, chọn 1 Thùng = 24 Chai: kho cộng 240 Chai, số đã nhận trên đơn vẫn là 10. Máy nhớ số này cho nhà cung cấp đó, lần sau tự đổi. **Đừng ghi thêm lần nhận**: đơn đang ghi 10 Thùng, ghi thêm 10 là thành 20. Chưa thấy nút thì nhờ Thu mua đưa số nhận của lần giao về như cũ, rồi thủ kho ghi lần nhận kèm quy cách |
| *Mã … chưa có đơn vị tồn … Lần nhận này chưa được lưu …* | Thủ kho bấm Ghi lần nhận cho mã chưa có đơn vị Kho đếm, mà máy chưa chắc chọn đơn vị nào: đơn ghi Chai, Hộp, Thùng... (có thể chỉ là cách mua), hoặc các lần mua ghi nhiều đơn vị khác nhau | Vào **Kho ▸ Mã chưa có đơn vị** chọn đơn vị tồn cho mã (hoặc nhờ người khai mã), xem bài điền đơn vị (mục 20), rồi ghi lại lần nhận |
| *Mã … chưa có đơn vị tồn … Số nhận trên đơn đã lưu, chỉ phần sang sổ kho đang chờ …* | Thu mua đã gõ số nhận trên đơn. Số trên đơn đã lưu, tồn kho chưa tăng | Chọn đơn vị ở **Kho ▸ Mã chưa có đơn vị** rồi bấm **Ghi đơn vị**: máy tự ghi phần đang chờ vào sổ kho. **Không ghi lại lần nhận**: đơn đã nhận 10, ghi thêm 10 nữa là thành 20 |
| *Kho … là kho vật lý chưa có ngăn Dùng được đang dùng, máy không biết xếp hàng vào ngăn nào …* (ở mục **Phần chờ ghi sang bên kia**) | Đơn ghi một kho vật lý chưa có ngăn Dùng được. Số trên đơn đã lưu, tồn kho chưa tăng | Người quản lý kho thêm ngăn Dùng được ở màn **Danh mục kho**, rồi bấm **Thử ghi lại sổ kho**. Không ghi lại lần nhận |
| *Kho tổng là Kho tổng (chỉ cộng số, không giữ hàng) …* (ở mục **Phần chờ ghi sang bên kia**) | Lần giao trên đơn ghi Kho tổng, mà Kho tổng chỉ cộng số của các kho | Thu mua đổi kho của lần giao trên đơn sang một kho vật lý hoặc một ngăn, rồi bấm **Thử ghi lại sổ kho** |
| *Đơn đặt theo Thùng: đếm theo Thùng, số vào kho sửa được* | Đơn đặt theo đơn vị đóng gói mà đếm theo đơn vị khác | Đếm theo đúng đơn vị trên đơn; lệch thì sửa ô **Số vào kho** |
| *Không quy cách: gõ tổng số vào kho* | Chọn *Không có quy cách* mà chưa gõ tổng | Gõ tổng vào **Số vào kho** |
| Ghi sai số đã lưu |  | Bấm **Sửa số nhận**, xem bài sửa số nhận (mục 3) |

## 3. Kho — Sửa số đã nhận và ghi phần lệch vào sổ kho

*Tóm tắt:* Sửa số nhận, Hủy lần nhận, Ghi vào sổ kho phần lệch, Sửa kiểm lúc giao, Thử ghi lại sổ kho, Bỏ qua phần chờ

### Sửa số đã nhận

Ví dụ đếm được 980 nhưng gõ nhầm 890.

1. Mở đơn ở **Nhận hàng theo ĐMH**, bấm dòng lần giao, tìm lần nhận ở mục **Các lần nhận**.
2. Bấm **Sửa số nhận**. Hộp ghi: máy hủy phiếu này rồi ghi lần nhận mới cùng kho, cùng ngày với số mới; đơn mua hàng tự cập nhật.
3. Gõ **Số nhận mới** (980) và **Lý do sửa** (bắt buộc), bấm **Sửa số nhận**.

Kết quả: phiếu cũ thành *Đã hủy*, có phiếu nhập mới với số 980. Lý do ghi vào nhật ký lần giao (nút **Nhật ký**).

**Lần nhận theo quy cách**: hộp mở lại **Số kiện hàng**, **Đơn vị đóng gói**, **Quy cách** và **Số vào kho** của lần cũ; sửa ô nào cần rồi ghi lý do. Ví dụ lần cũ 10 Thùng × 24, vào kho 238 Chai, đếm lại được 239: sửa **Số vào kho** thành 239. Bấm **Nhập thẳng số Chai** thì lần mới ghi kiểu nhập thẳng, máy bỏ quy cách của lần cũ.

**Lần nhận nhiều lô**: hộp hiện từng lô (ví dụ *Lô L01 · NSX 01/12/2026*, *Không lô*) kèm số đang ghi. Gõ số mới vào đúng lô cần sửa, lô không đổi để nguyên; gõ 0 là bỏ lô đó. Không để mọi lô về 0: muốn bỏ cả lần nhận thì bấm **Hủy lần nhận**. Lần nhận một lô sửa một ô như trên, lô giữ nguyên.

**Lần nhận nhiều lô theo quy cách**: số từng lô ghi theo đơn vị kho (ví dụ 100 Chai, 138 Chai), kể cả đơn đặt theo Thùng. Ô **Số Thùng** (theo tên đơn vị đóng gói của lần cũ) điền sẵn số cũ, sửa được khi trả lại thùng nguyên. Ví dụ lần cũ 10 Thùng × 24, lô L01 100 Chai, lô L02 138 Chai, trả 1 thùng của lô L02: gõ **Số Thùng** 9, lô L02 114. Dưới bảng ghi *Thiếu 2 Chai so với 9 Thùng × 24 = 216*. Đơn ghi đã nhận 9 Thùng, kho còn 214 Chai.

Có phiếu không sửa số ở đây được, ví dụ các dòng của phiếu không cùng một lần giao. Máy báo *… nên không sửa số ở đây được: hủy phiếu ở màn Phiếu kho rồi ghi lần nhận mới*: làm đúng hai việc đó theo thứ tự, xem bài sửa sai (mục 10).

### Hủy hẳn một lần nhận

Bấm **Hủy lần nhận**, ghi **Lý do hủy**, bấm **Hủy lần nhận**. Máy lập phiếu hủy ngược lại và trừ số nhận trên đơn mua hàng.

### Ghi phần lệch vào sổ kho

Cột **Đối chiếu** có nhãn đỏ **Lệch** khi đơn mua hàng ghi đã nhận nhiều hơn sổ kho. Ví dụ đơn ghi đã nhận 1.000, sổ kho mới có 800. Rê chuột lên nhãn để đọc lệch bao nhiêu, vì sao và phải làm gì, ví dụ *Đơn đã nhận nhiều hơn sổ kho 200 Cái, phần này chưa vào sổ kho: bấm Ghi vào sổ kho để ghi bù*. Chưa ghi bù được thì câu nêu lý do, ví dụ kho chưa bật sổ kho hoặc mã không quản tồn. Sổ kho nhiều hơn đơn thì cũng hiện *Lệch*: xem lại các lần nhận, lần nào thừa thì hủy.

1. Bấm dòng lần giao đó, bấm **Ghi vào sổ kho 200 cái**.
2. Ô **Số ghi vào sổ kho** điền sẵn phần lệch (200), sửa nhỏ hơn được, không vượt.
3. Bấm **Ghi vào sổ kho**. Máy lập phiếu nhập cho phần còn thiếu; số đã nhận trên đơn giữ nguyên.

Số đã nhận trên đơn sai thì nhờ Thu mua sửa đơn trước, đừng ghi vào sổ kho.

Đơn ghi **kho vật lý** (không ghi ngăn) thì số Thu mua gõ trên đơn vào ngăn **Dùng được** của kho đó; Thu mua giảm số thì trừ ở đúng ngăn ấy. Ví dụ đơn ghi Kho Nhà máy A, đã nhận 20: ngăn Dùng được của Kho Nhà máy A cộng 20. Đơn đã nhận từ trước mà còn nhãn **Lệch** thì bấm **Ghi vào sổ kho** ở lần giao để ghi bù.

### Sửa kiểm lúc giao

Bấm bút chì ở cột **Kiểm lúc giao** (chú thích *Sửa kiểm lúc giao (không đổi số lượng)*), chọn *Đạt*, *Thiếu*, *Lỗi* hoặc ghi ngắn, bấm **Lưu**. Việc này không đổi số lượng.

### Khi đơn còn phần chưa ghi

Đầu trang báo *Đơn còn phần chưa ghi xong giữa đơn mua hàng và sổ kho* và có nút **Thử ghi lại sổ kho**. Mở từng lần giao, đọc mục **Phần chờ ghi sang bên kia** để biết lý do. Câu lý do nói rõ ai làm gì (Thu mua, thủ kho hay người quản lý kho): làm xong thì bấm nút. Có hai trường hợp bấm nút không giải quyết được: đơn vị phiếu kho khác đơn vị trên đơn, và lần giao hoặc đơn đã bị xóa; câu lý do sẽ chỉ tới **Bỏ qua**. Người có quyền duyệt phiếu kho có thêm nút **Bỏ qua** (bắt ghi lý do) khi đã xử lý tay xong.

## 4. Kho — Lập phiếu nhập, xuất, chuyển, điều chỉnh

*Tóm tắt:* Tạo phiếu, chọn Loại nhập xuất, Kho, Lấy từ / Đưa vào, Kho đến, thêm dòng, Theo ĐMH, Lưu nháp, Kiểm tồn

### Các bước chung

1. Vào **Kho ▸ Phiếu kho**, bấm **Tạo phiếu**, chọn **Phiếu nhập**, **Phiếu xuất**, **Phiếu chuyển** hoặc **Phiếu điều chỉnh**.
2. Chọn **Loại nhập xuất** trước (ví dụ *Xuất sản xuất theo đơn*), rồi **Ngày phiếu**, **Công ty**.
3. **Kho** (phiếu chuyển là **Kho giao**): chọn kho vật lý. Danh sách chia nhóm *Nhà máy*, *Nơi gia công*, *Thương mại*, *Kho cảng*. Thủ kho chỉ thấy kho mình.
4. Xem ô **Lấy từ** (mọi phiếu trừ phiếu nhập), và ô **Kho đến** hoặc **Đưa vào** (phiếu chuyển). Cách đọc ở mục dưới.
5. Bấm **Thêm dòng**, chọn mã hàng, gõ **Số thực**. Hàng có lô, có số seri thì xem bài ô Lô (mục 18) và bài Số seri (mục 19); không có thì bỏ qua. Phiếu *Nhập mua* và *Xuất trả nhà cung cấp* có nút **Theo ĐMH**: chọn dòng đơn mua hàng, bấm **Thêm vào phiếu**, không phải gõ giá.
6. Bấm **Lưu nháp**. Phiếu có số tạm, có số chính thức khi xác nhận.
7. Bấm **Kiểm tồn** để xem tồn trước, tồn sau của từng dòng. Sửa phiếu xong màn nhắc *bấm Kiểm tồn để tính lại*.
8. Xác nhận, xem bài xác nhận (mục 6).

### Ô Lấy từ và Đưa vào

Loại nhập xuất quyết định ngăn. Một phiếu chỉ lấy hàng từ **một** ngăn.

| Loại nhập xuất | Ô Lấy từ | Ô Kho đến / Đưa vào |
|---|---|---|
| Xuất sản xuất theo đơn, Xuất cho tặng, Xuất mẫu thử, Xuất đưa vào chi phí, Xuất bán nội bộ, Xuất bán cho nơi gia công | Chỉ xem: *Dùng được · Kho …* | (hàng ra khỏi kho) |
| Xuất xử lý hàng lỗi | Chỉ xem: *Lỗi* | (ra) |
| Xuất hủy | Chỉ xem: *Chờ hủy* | (ra) |
| Xuất trả nhà cung cấp, Xuất hao hụt, đổ bỏ, Xuất khác | Bạn chọn: *Dùng được*, *Chờ kiểm* hoặc *Lỗi* | (ra) |
| Chuyển kho, Chuyển thương hiệu, Đổi lô, gộp lô | Bạn chọn | **Kho đến**: chọn kho vật lý khác |
| Kiểm đạt, Phát hiện lỗi, Xử lý xong, Chuyển chờ hủy | Chỉ xem (Chuyển chờ hủy: bạn chọn) | **Đưa vào** chỉ xem, cùng kho; xem bài chuyển ngăn (mục 8) |
| Điều chỉnh (kiểm kê, khác...) | Bạn chọn, có cả *Chờ hủy* |  |

Ví dụ: trả nhà cung cấp 50 chai lỗi và 100 chai tốt ở Kho Nhà máy A. Lập phiếu thứ nhất *Xuất trả nhà cung cấp*, Lấy từ *Lỗi*, 50 chai; phiếu thứ hai cùng loại, Lấy từ *Dùng được*, 100 chai.

Kho chưa có ngăn cần dùng thì dưới ô báo *Kho … chưa có ngăn …; thêm ở Danh mục kho.*

Ngăn của bảng trên là cài đặt sẵn; quản trị đổi được ở màn Loại nhập xuất (mục 16), nên kho bạn có thể khác đôi chút. Ô chỉ xem luôn ghi đúng ngăn máy sẽ dùng.

### Phiếu nhập: Tình trạng hàng chọn ở từng dòng

Phiếu nhập không có ô Lấy từ. Mỗi dòng chọn **Tình trạng hàng** *Dùng được* hoặc *Lỗi*; cột **Vào ngăn** cho biết máy xếp dòng vào đâu. Dòng gom phía dưới đọc ví dụ *Máy sẽ xếp: 3 dòng vào Kho Nhà máy A · 1 dòng vào Lỗi*. Có cả dòng tốt và dòng lỗi thì khi xác nhận máy tách thành nhiều phiếu, mỗi nơi vào một phiếu (xem nhóm phiếu ở bài sửa sai (mục 10)).

Không nhập thẳng vào ngăn Chờ hủy được: hàng muốn hủy đi bằng *Chuyển chờ hủy*.

### Các ô khác theo loại phiếu

- **Phiếu nhập, phiếu xuất:** Nhà cung cấp, nơi gia công; Chứng từ gốc; Số hóa đơn; Ngày hóa đơn; Mã đơn kế toán; Mã đơn Kinh doanh; thông tin giao nhận (Người giao, Người nhận, Địa chỉ giao, Tài xế, Số xe). Loại nhập xuất bắt buộc chứng từ gốc (ví dụ *Nhập mua*, *Xuất sản xuất theo đơn*) thì ô **Chứng từ gốc** có dấu *, gõ số chứng từ là đủ.
- **Phiếu xuất:** thêm **Khoản mục chi phí** và **Công ty mua** (chỉ loại xuất bán nội bộ). Ô Khoản mục chi phí chỉ hiện ở loại có bật *Hỏi khoản mục chi phí* (nạp sẵn: *Xuất đưa vào chi phí*, *Xuất hao hụt, đổ bỏ*, *Xuất hủy*, và phiếu điều chỉnh *Thiếu hụt khi đối chiếu*); ví dụ *Xuất sản xuất theo đơn* không có ô này. Phiếu cũ đã ghi chữ ở ô này thì ô vẫn hiện.
- **Mọi phiếu:** Nhân sự yêu cầu, Ghi chú, Ghi chú in trên phiếu.

Phiếu đã xác nhận vẫn sửa được ghi chú, số hóa đơn, ngày hóa đơn, mã đơn, khoản mục chi phí và thông tin giao nhận (nút **Lưu thay đổi**); số lượng thì không. Hóa đơn về sau ngày nhận hàng thì mở phiếu nhập, điền **Số hóa đơn** và **Ngày hóa đơn** rồi bấm **Lưu thay đổi**; ngày phiếu giữ nguyên. Phiếu nhập do hệ thống sinh theo ĐMH cũng điền được hai ô này, các ô khác vẫn khóa (số lượng, giá đổi ở ĐMH).

Tìm phiếu nhập mua đã xác nhận mà chưa có số hóa đơn: ở danh sách phiếu kho bấm nút **Chưa có số hóa đơn** (bấm lại để bỏ lọc). Phiếu đã hủy và phiếu nháp không hiện trong lọc này.

Muốn lập phiếu giống một phiếu cũ: mở phiếu cũ, bấm **Sao chép**, máy tạo phiếu nháp mới.

## 5. Kho — Dòng hàng của phiếu: hộp chi tiết dòng và đơn vị giao dịch

*Tóm tắt:* Các cột dòng hàng, hộp chi tiết dòng, nhập theo đơn vị khác, (?) đơn vị giao dịch, quy cách, số thùng; Tình trạng hàng chỉ xem

### Bảng Dòng hàng

Bảng ngoài màn phiếu chỉ hiện các cột chính. Bấm **Chi tiết dòng** ở cuối dòng để mở hộp có **đủ mọi cột** của dòng: mã, tên, đơn vị, thương hiệu, tình trạng hàng, lô, số yêu cầu, số thực, đơn vị giao dịch, quy cách, giá, thành tiền, số thùng, quy cách thùng, tồn trước, tồn sau, ghi chú, tệp đính kèm của dòng.

Phiếu còn nháp thì sửa trong hộp, sửa tới đâu ghi vào phiếu tới đó, bấm **Xong**; phiếu chỉ lưu khi bấm **Lưu nháp** của trang. Phiếu đã xác nhận thì hộp chỉ để xem, nút **Đóng**. Ô tồn chưa có số ghi *Chưa tính* (bấm **Kiểm tồn**).

Ô **Lô** của dòng: phiếu xuất, chuyển thì máy chọn lô hạn gần trước, bấm để đổi; phiếu nhập thì gõ thẳng số lô; xem bài ô Lô (mục 18). Ô **Số seri** không bắt buộc, xem bài Số seri (mục 19).

### Nhập theo đơn vị khác (đơn vị giao dịch)

Dùng khi chứng từ giao nhận ghi đơn vị khác đơn vị kho. Ví dụ nhận 2 thùng, mỗi thùng 24 chai, kho tính chai:

1. Bấm **Nhập theo đơn vị khác**, chọn **Thùng**.
2. **Số theo đơn vị giao dịch**: 2. Ô **Quy cách** chọn sẵn quy cách lần trước của mã (ví dụ *1 Thùng = 24 Chai*); gõ số để tìm, chưa có thì chọn dòng *Dùng 1 Thùng = 24 Chai*.
3. Ô **Số thực** tự ra 48 chai. Đếm thực tế lệch thì sửa ô này, ví dụ đếm được 47: dưới ô ghi *Thiếu 1 Chai so với 2 Thùng × 24 = 48*, nút **Tính lại** trả về số máy tính.

Kiện mỗi kiện một số khác nhau thì chọn *Không có quy cách* rồi gõ tổng vào **Số thực**. Kg với Gram máy tự đổi, ô Quy cách chỉ ghi hệ số chung. Phiếu đã lưu có số thực lệch quy cách thì dòng ghi câu, ví dụ *Thiếu 2 Chai so với 10 Thùng × 24*; dòng đó khi xác nhận phiếu xuất thì ô **Thực xuất** hỏi theo đơn vị kho.

Không cần thì bỏ qua, gõ thẳng số theo đơn vị kho. Muốn bỏ thì bấm **Quay lại nhập theo đơn vị kho**. Dấu **(?)** cạnh mỗi ô và tiêu đề cột giải thích kèm ví dụ số.

**Số thùng** và **Quy cách thùng** chỉ để in lên phiếu cho người bốc xếp đếm, không đổi số tồn. Hai ô này máy điền khi đơn vị giao dịch là Thùng (ví dụ 2 thùng × 24: Số thùng 2, Quy cách thùng 24), không gõ tay.

### Cột Tình trạng hàng và Ngăn nhận

- **Phiếu nhập:** chọn *Dùng được* hoặc *Lỗi* ở từng dòng.
- **Phiếu xuất, chuyển, điều chỉnh:** cột **Tình trạng hàng** chỉ xem. Dòng mới ghi *Theo ô Lấy từ*; lưu xong máy ghi tình trạng hàng theo ngăn của ô Lấy từ.
- **Phiếu chuyển:** thêm cột **Ngăn nhận**, chỉ xem, dòng mới ghi *Theo ngăn đến*. Khác bên giao thì tô sáng.

### Giá

Ô giá luôn chỉ xem với dòng theo ĐMH (*Giá ĐMH, máy điền lúc xác nhận*). Phiếu xuất không ghi giá: máy lấy giá bình quân lúc xuất. Người không có quyền xem giá thì không thấy cột giá, thành tiền.

Tồn sau bị âm hiện đỏ dạng *-20 (thiếu 20)*: phiếu này chưa xác nhận được.

## 6. Kho — Xác nhận phiếu, báo không đủ tồn và duyệt phiếu

*Tóm tắt:* Xác nhận, Lưu và xác nhận, Thực xuất, câu Không đủ tồn theo công ty, người xác nhận khác người lập, Duyệt không hỏi lại

### Xác nhận phiếu

1. Mở phiếu nháp đã lưu, bấm **Xác nhận** (phiếu chuyển sang kho khác là **Xác nhận xuất**).
2. Hộp **Xác nhận phiếu kho** hiện từng dòng: Kho, Tồn trước, Thay đổi, Tồn sau, kèm cảnh báo.
3. Phiếu xuất và phiếu chuyển có cột **Thực xuất**, điền sẵn bằng số trên phiếu. Bốc được ít hơn thì sửa: lớn hơn 0, không lớn hơn số trên phiếu, không vượt tồn. Ví dụ phiếu ghi 100, bốc được 96: gõ 96, dòng ghi *Bốc thiếu 4*.
4. Bấm **Đồng ý xác nhận**. Phiếu có số chính thức, tồn đổi ngay. Hộp đổi tên thành **Chưa xác nhận được phiếu** khi có lỗi chặn (ví dụ thiếu chứng từ gốc, không đủ tồn): hộp chỉ còn nút **Đóng**, sửa phiếu rồi bấm xác nhận lại. Chỉ có cảnh báo thì vẫn đồng ý được. Ví dụ phiếu *Xuất bán nội bộ* có dòng 2 chưa điền giá: máy ghi *Dòng 2, mã NAP-01: chưa có đơn giá bán; phiếu in ra để trống giá của dòng này*; đọc xong vẫn xác nhận được.

Phiếu chuyển lỗi / hủy trong cùng kho có nút **Lưu và xác nhận**: một lần bấm thay cho Lưu nháp rồi Xác nhận.

Phiếu đã xác nhận vẫn có cột **Tồn trước**, **Tồn sau** ở bảng dòng và trong hộp chi tiết dòng: máy tính lại từ sổ kho theo đúng thứ tự vào sổ, nên phiếu ghi lùi ngày cũng ra đúng số lúc bấm xác nhận. Ví dụ kho có 10, xác nhận phiếu xuất 4: dòng ghi Tồn trước 10, Tồn sau 6. Phiếu đã hủy giữ số tại lúc xác nhận, có câu ghi chú trên bảng dòng. Kho mình không được xem tồn thì hai ô để gạch ngang.

### Khi máy báo không đủ tồn

Hộp đổi thành **Chưa xác nhận được phiếu**, phiếu vẫn là nháp. Câu báo có dạng:

*Dòng 2: Không đủ tồn: mã NAP-01, Kho Nhà máy A, thương hiệu DEGO, của Công ty A: tồn 0, cần 322; kho còn 240 của công ty khác (Công ty B), tồn tính riêng từng công ty*

Nghĩa là: **tồn tính riêng từng công ty**. Hàng đang nằm ở kho, nhưng là hàng của công ty khác. Cách xử lý:

- Phiếu chọn nhầm công ty: sửa ô **Công ty** của phiếu.
- Đúng là cần lấy hàng của công ty kia: làm thủ tục bán hoặc chuyển giữa hai công ty trước, không xuất thẳng.

Câu báo có thêm *, lô L001* thì chỉ lô đó thiếu, lô khác của mã có thể vẫn còn: đổi ở ô **Lô** của dòng. Có thêm *, hàng của nơi gia công* hoặc *, hàng của khách* thì máy đang xét phần hàng giữ hộ, không tính chung với hàng của mình.

Bạn không được xem tồn của công ty kia thì câu chỉ ghi *kho còn hàng của công ty khác (Công ty B), tồn tính riêng từng công ty*, không ghi số. Không công ty nào khác có hàng thì câu dừng ở *tồn 0, cần 322*: kho thật sự thiếu.

### Người xác nhận phải khác người lập

Khi quản trị bật ô **Kho sản xuất: người xác nhận phải khác người lập** (bật sẵn), phiếu điều chỉnh, phiếu xuất hủy và phiếu chuyển vào ngăn Chờ hủy phải do người khác người lập xác nhận; hủy phiếu đã xác nhận cũng vậy (*Người hủy phiếu phải khác người lập phiếu*). Ví dụ quản lý kho lập phiếu xuất hủy thì thủ kho bấm xác nhận. Người lập mở phiếu của mình thì nút **Xác nhận** (hay **Hủy phiếu**) hiện mờ, kèm câu *Người lập không tự xác nhận phiếu điều chỉnh; nhờ người khác có quyền xác nhận* ở đầu phiếu.

### Duyệt phiếu kho (nếu công ty bật)

Phiếu kho **xác nhận trước, duyệt sau**: duyệt không chặn hàng đi, không đổi tồn. Kết quả duyệt ghi vào thẻ **Lịch sử duyệt** của phiếu và lên ô ký của bản in. Phiếu không vào luồng duyệt thì thẻ ghi *Phiếu này chưa vào luồng duyệt. Ô kế toán, trưởng bộ phận trên bản in để trống để ký tay.*

- Người duyệt mở phiếu từ chuông, bấm **Duyệt**: **duyệt ngay, không bật hộp hỏi lại**, hiện *Đã duyệt*.
- Bấm **Từ chối** thì mở hộp, phải ghi **Lý do** (cần sửa gì), bấm **Từ chối phiếu**. Phiếu kho giữ nguyên; người lập và quản lý kho được báo.
- Người trình muốn rút khi chưa ai duyệt: bấm **Rút phiên duyệt**, ghi lý do, bấm **Rút phiên**. Phiên đã dừng thì có nút **Gửi kiểm duyệt lại**.

## 7. Kho — Chuyển hàng giữa hai kho vật lý

*Tóm tắt:* Bốn bước: lập phiếu chuyển, Xác nhận xuất, Đang vận chuyển, Nhận hàng (Đủ như phiếu, Vẫn còn đang đi, Hao hụt)

### Bốn bước của một chuyến

Ví dụ chuyển 100 thùng từ Kho Nhà máy A sang Kho B. Trên phiếu có dải bốn bước:

1. **Nháp**: phiếu mới lập, tồn chưa đổi.
2. **Đã xuất khỏi Kho Nhà máy A**: thủ kho kho đi đã xác nhận, hàng rời kho.
3. **Đang vận chuyển** · số ngày đã đi (quá 7 ngày thì nhãn đỏ).
4. **Kho B đã nhận** (nhận dần thì ghi *đã nhận 1 lần, còn 20*).

Dưới dải là dòng **Phiếu của chuyến**: các phiếu nhận, phiếu hao hụt máy đã lập; bấm số phiếu để mở.

### 1. Lập phiếu (người lập)

**Tạo phiếu ▸ Phiếu chuyển**, Loại nhập xuất *Chuyển kho*, **Kho giao**: Kho Nhà máy A, **Lấy từ**: *Dùng được* (hoặc *Lỗi* nếu chuyển hàng lỗi), **Kho đến**: Kho B. Thêm dòng, **Lưu nháp**. Dưới ô Kho đến ghi *Đi hai bước: hàng sang Đang vận chuyển khi xác nhận xuất, vào kho đến khi thủ kho kho đến nhận.*

### 2. Xác nhận xuất (thủ kho kho đi)

Mở phiếu, bấm **Xác nhận xuất**, sửa **Thực xuất** nếu bốc thiếu, bấm **Đồng ý xác nhận**. Hàng sang Đang vận chuyển; thủ kho Kho B được báo chuông.

### 3. Nhận hàng (thủ kho kho đến)

1. Mở phiếu từ chuông (hoặc danh sách Phiếu kho, bật **Đang vận chuyển**), bấm **Nhận hàng**.
2. Hộp **Nhận hàng tại Kho B**: **Ngày nhận**, **Ngăn nhận hàng dùng được**, **Ghi chú lúc nhận** (ví dụ biển số xe, 2 thùng móp).
3. Từng dòng gõ **Nhận dùng được** và **Nhận lỗi**. Nhận đủ hết thì bấm **Đủ như phiếu** rồi sửa dòng khác thực tế.
4. Còn thiếu thì chọn ở cột **Phần còn thiếu**: *Vẫn còn đang đi* (hàng tới sau, lần sau nhận tiếp) hoặc *Hao hụt* (mất trên đường, máy lập phiếu xuất hao hụt).
5. Đọc khung **Máy sẽ lập khi bấm Xác nhận nhận hàng**, rồi bấm **Xác nhận nhận hàng**. Chưa chắc thì bấm **Để sau**, chưa có gì được ghi.

Ví dụ gửi 96, nhận 90 tốt, 4 lỗi, 2 chọn Hao hụt: máy lập phiếu nhận 90 vào Kho B, phiếu nhận 4 vào ngăn Lỗi của Kho B, phiếu xuất hao hụt 2.

### Hủy trong một chuyến

| Muốn hủy | Làm thế nào |
|---|---|
| Phiếu gửi chưa ai nhận | Mở phiếu gửi, **Hủy phiếu**. Hàng về lại kho đi |
| Phiếu gửi đã có phiếu nhận | Hủy từng phiếu nhận trước (mở từ **Phiếu của chuyến**), rồi mới hủy phiếu gửi |
| Một lần nhận ghi sai số | Hủy phiếu nhận đó; chuyến mở lại, bấm **Nhận hàng** ghi lại |

Thủ kho không hủy được phiếu đã xác nhận; quản lý kho làm, xem bài sửa sai (mục 10).

## 8. Kho — Chuyển ngăn trong cùng kho: Kiểm đạt, Phát hiện lỗi, Xử lý xong, chờ hủy

*Tóm tắt:* Phiếu chuyển cùng kho: Kiểm đạt, Phát hiện lỗi, Xử lý xong, Chuyển chờ hủy; ghi lý do; chọn dòng để chuyển hủy

### Bốn loại chuyển ngăn trong cùng kho

| Loại nhập xuất | Lấy từ | Đưa vào | Khi nào dùng |
|---|---|---|---|
| **Kiểm đạt** | Chờ kiểm | Dùng được | Hàng chờ kiểm đã kiểm xong, đạt. Chỉ dùng ở kho cũ còn ngăn Chờ kiểm (kho mới không tạo ngăn này nữa) |
| **Phát hiện lỗi** | Dùng được | Lỗi | Phát hiện hàng hỏng khi đang nằm trong kho |
| **Xử lý xong** | Lỗi | Dùng được | Hàng lỗi đã sửa được, dùng lại |
| **Chuyển chờ hủy** | Bạn chọn: Dùng được, Chờ kiểm hoặc Lỗi | Chờ hủy | Hàng phải tiêu hủy |

### Cách lập

1. **Tạo phiếu ▸ Phiếu chuyển**, chọn một trong bốn loại trên.
2. Chọn **Kho**. Ô Kho đến ẩn đi, thay bằng ô chỉ xem **Đưa vào**, ví dụ *Lỗi · Kho Nhà máy A* (*Cùng kho vật lý, theo loại nhập xuất*).
3. Thêm dòng, số lượng.
4. Phiếu vào hoặc ra ngăn Lỗi, Chờ hủy: ô **Ghi chú (lý do chuyển lỗi / hủy)** bắt buộc, ví dụ *Chai móp khi bốc xếp*. Thiếu thì báo *Phiếu chuyển lỗi / hủy phải ghi lý do (ô Ghi chú)*.
5. Bấm **Lưu và xác nhận**. Một lần là xong, không qua Đang vận chuyển.

### Chuyển hủy nhiều dòng một lúc từ màn Tồn kho

Ở màn **Tồn kho** có nút chọn dòng để chuyển hủy: tick các dòng của cùng một kho và cùng một công ty, bấm chuyển hủy, kiểm số chuyển hủy (mặc định hết tồn của dòng, sửa nếu hủy một phần), ghi **Lý do**, bấm **Lập phiếu**. Máy lập phiếu nháp và mở luôn; bấm **Lưu và xác nhận**. Chi tiết nút ở bài xem tồn (mục 11).

### Sau khi vào Chờ hủy

- Tiêu hủy thật (có biên bản): lập **Phiếu xuất**, loại *Xuất hủy* (Lấy từ tự là *Chờ hủy*), đính kèm biên bản, người khác người lập xác nhận.
- Hàng đã vào Chờ hủy chỉ ra bằng phiếu xuất hủy kèm biên bản. Đưa nhầm thì báo quản lý kho hủy phiếu chuyển đó (cần quyền riêng hủy phiếu đưa vào Chờ hủy); hàng về lại ngăn cũ.
- Hàng Chờ hủy không tính vào kho tổng nhưng vẫn giữ giá trị, xem báo cáo **KB15 Hàng lỗi và chờ tiêu hủy**.

## 9. Kho — In phiếu kho

*Tóm tắt:* In phiếu, Mẫu in, có chữ ký / không chữ ký / mẫu thuế, In giá, In cả bộ của chuyến, phiếu nháp in được

### In một phiếu

1. Mở phiếu, bấm **In phiếu**. Trang in mở ở tab mới.
2. Ô **Mẫu in**: máy chọn sẵn mẫu hợp loại phiếu (Phiếu đề nghị xuất kho, nhập kho, chuyển kho, đưa vào chi phí, xuất bán hàng nội bộ; Bộ phiếu xuất kho và phiếu nhập kho; Phiếu chuyển hàng chờ hủy / hàng lỗi; Phiếu kho mẫu chung). Đổi được sang mẫu khác máy cho phép.
3. Chọn cách in: **Mẫu thường – có chữ ký** (in tên, ảnh chữ ký người đã bấm), **Mẫu thường – không chữ ký** (ký tay), **Mẫu thuế**.
4. Người được xem giá thấy ô tick **In giá**.
5. Bấm **In / Lưu PDF**.

Phiếu nháp in được, có chữ *NHÁP*; cột số thực để trống cho thủ kho ghi tay khi bốc. Phiếu nhận, phiếu hao hụt của một chuyến có nút **In cả bộ của chuyến**. Phiếu ghi nhận nội bộ không in.

Ô ký của kế toán, trưởng bộ phận chỉ in tên khi phiếu đã duyệt xong; chưa có luồng duyệt thì để trống để ký tay. Ô **Bộ phận liên quan** (đề nghị xuất kho, xuất bán hàng nội bộ) và ô **Người nhận hàng** (đề nghị chuyển kho, bộ hai tờ, xuất bán hàng nội bộ) luôn để trống để ký tay.

## 10. Kho — Sửa sai: xóa nháp, hủy phiếu, kiểm kê

*Tóm tắt:* Sửa và Xóa phiếu nháp, Hủy phiếu đã xác nhận, nhóm phiếu nhập, Lập lại từ phiếu này, phiếu tự sinh từ Đơn hàng sản xuất, kiểm kê bằng phiếu điều chỉnh

### Phiếu còn nháp

Mở phiếu, sửa thẳng, **Lưu nháp**. Không dùng nữa thì bấm **Xóa**, hộp hỏi *Xóa hẳn phiếu nháp …? Phiếu nháp chưa đổi tồn nên xóa không ảnh hưởng số tồn*, bấm **Xóa phiếu**.

### Phiếu đã xác nhận: hủy rồi lập lại

Người làm: quản lý kho (thủ kho không có quyền hủy). Khi bật luật hai người, người hủy phải khác người lập.

1. Mở phiếu sai, bấm **Hủy phiếu**.
2. Ghi **Lý do hủy**. Chọn **Ngày của phiếu hủy**: *Hôm nay* (mặc định) hoặc *Ngày phiếu gốc* nếu tháng đó còn mở.
3. Bấm **Hủy phiếu**. Máy lập một phiếu hủy ngược lại và xác nhận ngay; tồn về như trước khi có phiếu; phiếu gốc ghi *Đã hủy*.
4. Mở phiếu đã hủy, bấm **Lập lại từ phiếu này**: máy tạo phiếu nháp chép từ phiếu cũ, sửa chỗ sai rồi xác nhận.

Phiếu có số seri thì hủy xong seri về đâu, xem bài Số seri (mục 19). Phiếu lập lại không chép số seri, phải ghi lại.

| Ca đặc biệt | Làm thế nào |
|---|---|
| Phiếu thuộc **nhóm phiếu nhập** (đầu phiếu ghi *Lần nhập này gồm 2 phiếu (máy tách theo ngăn)*) | Hủy một phiếu là cả nhóm cùng hủy. Duyệt và in đi theo cả lần nhập, ở phiếu gốc |
| Phiếu gửi giữa hai kho đã có phiếu nhận | Hủy các phiếu nhận trước, rồi mới hủy phiếu gửi |
| Phiếu nhập do Nhận hàng theo ĐMH lập | Sửa ở màn Nhận hàng bằng **Sửa số nhận**, xem bài sửa số nhận (mục 3) |
| Phiếu do hệ thống sinh từ chứng từ khác | Không sửa ở phiếu kho; đổi ở chứng từ gốc. Phiếu của Đơn hàng sản xuất xem mục ngay dưới |
| Phiếu đưa hàng vào Chờ hủy | Cần quyền riêng hủy phiếu đưa vào Chờ hủy; hàng về lại ngăn cũ |

### Phiếu tự sinh từ Đơn hàng sản xuất

Bên Sản xuất ghi lần nhập trong Đơn hàng sản xuất thì máy tự lập phiếu kho và xác nhận ngay, người kho không lập lại. Nhận ra bằng ô **Ghi chú** của phiếu, mở đầu là *Tự sinh từ đơn DHSX…*

| Sản xuất ghi | Kho thấy |
|---|---|
| Nhập thành phẩm, Nhập mẫu, Nhập dư | Một phiếu nhập vào kho nơi gia công |
| Nhận về kho | Hai phiếu chuyển liền nhau từ kho nơi gia công về kho công ty: *Gửi đi (hai bước)* và *Nhận chuyển tới* |
| Trả hàng | Cũng hai phiếu như trên, chiều từ kho công ty về kho nơi gia công |

**Tìm phiếu của một đơn:** vào **Phiếu kho**, gõ số đơn (ví dụ *DHSX00082*) vào ô tìm.

**Sản xuất giảm số Nhận về thì phiếu cũ giữ nguyên.** Máy lập thêm phiếu chuyển ngược đúng phần giảm, cùng ngày với lần nhận về. Ví dụ đã nhận về 2.000, Sản xuất sửa còn 1.500:

- Phiếu cũ 2.000 vẫn *Đã xác nhận*.
- Có thêm phiếu chuyển 500 từ kho công ty về kho nơi gia công. Ghi chú: *Tự sinh từ đơn DHSX00082 dòng 1 lần nhập 2: chuyển ngược phần giảm 500 (sửa số nhận về kho 2.000 -> 1.500)*.
- Kho công ty còn 1.500, đúng số mới. Đây không phải hàng bị trả lại.

Giảm số Trả hàng cũng làm như vậy, theo chiều ngược lại. Còn giảm số Nhập thành phẩm, Nhập mẫu, Nhập dư thì máy hủy phiếu cũ và lập phiếu mới theo số mới. Đổi ngày, hoặc đổi số lô của mã quản theo lô, cũng vậy. Bỏ hẳn lần nhập thì máy hủy phiếu và không lập phiếu mới. Mỗi phiếu bị hủy có thêm một phiếu ghi chú *Hủy phiếu …*, cũng do máy lập.

**Thấy số sai thì báo bên Sản xuất sửa ở đơn, không sửa ở phiếu kho.** Không ai hủy tay được các phiếu này:

- Phiếu nhập và phiếu gửi: không có nút **Hủy phiếu**, đầu phiếu ghi *Phiếu do hệ thống sinh từ chứng từ khác; muốn đổi thì đổi ở chứng từ gốc.*
- Phiếu *Nhận chuyển tới*: nút **Hủy phiếu** mờ, đầu phiếu ghi *Phiếu do Đơn hàng sản xuất DHSX… sinh ra, muốn sửa thì sửa ở đơn.*

### Kiểm kê: tồn thực tế lệch số trên máy

1. **Tạo phiếu ▸ Phiếu điều chỉnh**, loại *Điều chỉnh theo kiểm kê*, chọn Kho và ô **Lấy từ** (ngăn cần kiểm), **Lưu nháp**.
2. Bấm **Lấy tồn sổ của kho**: máy thêm mọi dòng đang có hàng ở ngăn đó, kèm **Tồn sổ** tại ngày của phiếu.
3. Gõ **Số đếm** từng dòng; máy tính **Số chênh**. Bật **Ẩn tồn sổ** nếu muốn người đếm không nhìn số máy.
4. Lưu, rồi người khác người lập xác nhận.

Ví dụ: tồn sổ 1.200 nắp, đếm được 1.185: số chênh -15, xác nhận xong tồn còn 1.185.

### Một mã ghi sai Loại mã

Ví dụ nhãn bị ghi *Nguyên liệu*. Sửa Loại mã ở màn Sản phẩm (phân hệ Sản xuất). Không lập phiếu kho: tồn tự hiện đúng nhóm.

## 11. Kho — Xem tồn: Kho tổng, Tồn kho và màn một kho

*Tóm tắt:* Kho tổng mỗi kho một cột, Tồn kho năm cách xem và Chọn để chuyển hủy, tìm theo số seri, màn một kho: ô số, dải Đang có, bảng Tồn tại kho này

### Muốn biết gì thì vào đâu

| Muốn biết | Vào đâu | Làm gì |
|---|---|---|
| Tồn cả công ty, mỗi kho bao nhiêu | **Kho tổng** | Mỗi kho vật lý một cột, cộng ra cột Kho tổng |
| Một mã có ở những kho nào, giá trị bao nhiêu | **Tồn kho** | Gõ mã vào ô tìm; chọn cách xem **Theo kho** |
| Kho X đang có gì, riêng bao bì | **Danh mục kho** ▸ bấm kho X | Bảng **Tồn tại kho này**, lọc **Loại mã: Vật tư bao bì** |
| Hàng nào sắp thiếu | Màn kho, tick **Chỉ mã thiếu**; hoặc báo cáo KB06 | Cần có mức tối thiểu trước |
| Hàng nào đang tới | Màn kho, cột **Đang tới** và **ĐMH đang về** | Tick **Chỉ mã đang có hàng về** |
| Kho X có những lô nào, lô nào sắp hết hạn | **Lô hàng** | Chọn kho; xem bài Màn Lô hàng (mục 22) |
| Hàng mới về, hoặc nằm lâu chưa nhập thêm | **Tồn kho** | Chọn khoảng ngày ở ô **Nhập gần nhất từ… đến…**; ngày ghi ở cột **Nhập gần nhất** (xem theo kho thì tên cột là **Lần nhập gần nhất**) |
| Mọi lần vào ra của một mã | Bấm mã ở bất kỳ màn tồn nào | Mở Chi tiết một mã (mục 12) |

### Màn Kho tổng

Kho tổng = mọi kho vật lý + Kho cảng + hàng đang vận chuyển. Hàng lỗi và hàng chờ kiểm vẫn tính; ngăn Chờ hủy và Giữ hộ không tính. **ĐMH đang về** chỉ ghi để theo dõi, chưa cộng.

- Ô số đầu màn: **Mã còn hàng trong kho tổng**, **Giá trị tồn (không gồm Chờ hủy)**, **Mã dưới mức tối thiểu của kho tổng** (so với mức đặt cho Kho tổng, nên khác số ở màn từng kho), **Phiếu đang vận chuyển** (kèm số phiếu quá 7 ngày).
- Bảng **Tồn theo kho**: bấm mũi tên ở cột Mã để thấy số theo từng ngăn, ví dụ *Kho Nhà máy A › Dùng được 8.400 · Lỗi 150*, và phiếu đang chuyển.
- Lọc: ô tìm, công ty, **Loại mã**, **Phân loại hàng**, **Thương hiệu**, **Có hàng ở kho**, tick **Chỉ mã thiếu**, **Chỉ mã có lỗi**.
- Bảng **Đang vận chuyển** ở cuối: phiếu chuyển chưa nhận, số ngày đã đi; tick **Chỉ quá 7 ngày**.

### Màn Tồn kho

Ô **Xem theo** có năm cách: **Theo mã** (mỗi mã một dòng, cột Dùng được, Lỗi, Đang vận chuyển, Kho cảng, Kho tổng, Giá bình quân, Giá trị...), **Theo kho** (mỗi mã mỗi kho mỗi ngăn một dòng), **Chỉ Lỗi**, **Chỉ Chờ hủy**, **Chỉ Giữ hộ**.

**Chuyển hủy nhiều dòng:** ở các cách xem theo kho, bấm **Chọn để chuyển hủy**. Tick các dòng của cùng một kho, một ngăn và một công ty; thanh trên ghi *Đã chọn 3 dòng · Kho Nhà máy A › Lỗi · Công ty A*. Bấm **Chuyển hủy**, hộp **Lập phiếu chuyển hủy**: kiểm **Số chuyển hủy** (mặc định hết tồn của dòng), ghi **Lý do**, bấm **Lập phiếu**. Máy lập phiếu nháp và mở luôn; bấm **Lưu và xác nhận**. Không chọn được: hàng giữ hộ, hàng ở kho hệ thống, hàng đã ở Chờ hủy, dòng tồn 0 (rê chuột vào ô mờ để xem lý do). Kho chưa bật ngăn Chờ hủy thì nút mờ.

### Màn Quét mã

Vào **Kho ▸ Quét mã**, hoặc bấm **Quét mã** ở đầu màn **Tồn kho**. Cần quyền xem tồn kho và quyền xem sản phẩm.

1. Bấm nút lớn **Bấm để quét** để bật máy ảnh, đưa mã QR hoặc mã vạch vào giữa khung. Trên máy tính, bấm cò máy quét cầm tay, hoặc gõ mã rồi bấm **Xem**. Tem rách không quét được thì trên điện thoại bấm **Gõ mã bằng tay**.
2. Quét trúng thì hiện ngay: ảnh, mã, tên, phân loại, thương hiệu, quy cách, mã vạch (ô nào chưa khai thì không hiện); **Tổng tồn** kèm **Dùng được**, **Chờ kiểm**, **Lỗi**, **Đang vận chuyển**, **Đơn mua đang về**, **Mức tối thiểu**; khối **Đang nằm ở** ghi từng kho, từng ngăn, thương hiệu, công ty và lần nhập gần nhất; khối **Lô và hạn dùng** nếu hàng có lô; ba lần nhập xuất gần nhất trong tháng, ghi rõ nhập hay xuất bao nhiêu và tồn kho sau lần đó. Bấm vào dòng nhập xuất hoặc số phiếu để mở phiếu kho, bấm Quay lại thì kết quả quét vẫn còn.
3. Bấm **Xem toàn bộ** để mở Chi tiết một mã, hoặc bấm vào tên hàng ở đầu thẻ để mở trang sản phẩm. Trên điện thoại bấm **Quét tiếp** để quét tiếp.

- Nhận mã hàng, mã vạch nhà sản xuất đã khai ở trang sản phẩm, và số seri.
- Mã không có trong hệ thống thì máy báo rõ, kèm lại đúng mã vừa quét.
- **Vừa quét** giữ mười mã gần nhất, bấm để xem lại; đóng trình duyệt là hết.
- Màn này chỉ để xem, chưa ghi số đếm vào phiếu kiểm kê.

### Tìm theo số seri

Ô tìm của **Tồn kho** và **Kho tổng** (*Tìm mã, tên hàng, số seri...*) nhận cả số seri. Đặt con trỏ vào ô rồi quét tem bằng máy quét, hoặc gõ đúng số seri. Không phân biệt chữ hoa, chữ thường.

- Bảng chỉ còn mã và thương hiệu của seri đó. Còn đúng một dòng thì máy mở luôn Chi tiết một mã (mục 12), đã lọc thương hiệu của seri, đầu trang ghi số seri vừa quét. Ví dụ quét *DEMO-IT004* thì mở chi tiết mã HH00005, lọc sẵn thương hiệu của seri.
- Cùng một số có ở hai mã hay hai thương hiệu thì bảng còn hai dòng, máy không tự mở: bấm dòng cần xem.
- Gõ mã hay tên hàng thì vẫn lọc như cũ, ra một dòng cũng không tự mở.
- Seri đã ra khỏi kho mà mã đó không còn tồn thì bảng trống, phía trên ghi *Seri DEMO-IT001 đã ra khỏi kho.* kèm link **Xem seri ở trang mã HH00005**: trang đó ghim seri lên đầu khối Số seri, bấm dòng để xem lịch sử.
- Bấm Quay lại từ trang chi tiết mã thì về bảng, máy không tự mở lần nữa. Muốn quét lại thì xóa ô rồi quét.

![Ô tìm màn Tồn kho có số seri DEMO-IT004: bảng chỉ còn mã HH00005 của seri đó](../du-lieu/261223-quet-seri/seri-quet-o-tim.png)

Thủ kho chỉ được xem kho mình giữ thì chỉ tìm được seri đang nằm trong kho đó. Seri đã ra khỏi kho không còn thuộc kho nào nên thủ kho không tìm thấy; người xem được mọi kho mới tra được, xem bài Số seri (mục 19).

### Màn một kho

Vào **Danh mục kho**, bấm dòng kho.

- Ba thẻ: **Thông tin chung** (mã, công ty, mã kho kế toán, thủ kho), **Địa chỉ và liên hệ**, **Ngăn riêng của kho**.
- Ô số: mỗi ngăn một ô (bấm để xem riêng ngăn đó), **Mã dưới mức tối thiểu của kho này**, **Phiếu chuyển đang tới kho này**, **Giá trị tồn tại kho (không gồm Chờ hủy)**.
- Dải **Đang có (dùng được), bấm để lọc**: gom theo Loại mã, ví dụ *Vật tư bao bì 26.700 (Nhãn 19.400, Nắp 3.000…)*.
- Bảng **Tồn tại kho này**: cột Tồn dùng được, Lỗi, Giá trị tồn, Chờ hủy, Giữ hộ, Đang tới, ĐMH đang về, Mức tối thiểu, Đủ / thiếu (*Thiếu 200*, *Đủ*, *Chưa đặt mức*). Bấm vào một số để mở sổ giao dịch của ô đó.
- Xem riêng ngăn Lỗi có nút **Lấy ra**; ngăn Chờ hủy có nút **Lập phiếu xuất hủy**; mỗi dòng có nút **Sổ giao dịch**.
- Nút **Chuyển giữa ngăn**: chuyển nhanh giữa hai ngăn của kho. Đầu kia là Lỗi hay Chờ hủy thì hộp đổi nút thành **Mở phiếu chuyển lỗi / hủy** để mở phiếu điền sẵn loại (Phát hiện lỗi, Xử lý xong hoặc Chuyển chờ hủy), xem bài chuyển ngăn (mục 8).

Thủ kho chỉ thấy kho mình được giao. Cột giá, giá trị chỉ hiện với người có quyền xem giá.

## 12. Kho — Chi tiết một mã và biểu đồ Hàng vào ra

*Tóm tắt:* Đang xem tại một kho hoặc Kho tổng, ô Thương hiệu, ô số, thẻ Hàng vào ra, các lô của mã, bảng phiếu và ĐMH, đổi trang, sắp xếp, lọc theo ngày; mã có số seri: ô seri, cột Có seri, khối Số seri của mã này, lọc phiếu theo seri

### Mở chi tiết một mã

Bấm mã hàng ở Kho tổng, Tồn kho, màn một kho hoặc trong báo cáo kho. Đầu trang ghi mã, tên, thương hiệu, phân loại, đơn vị.

- Ô **Đang xem tại**: một kho, hoặc *Kho tổng (mọi kho)*. Ô công ty mặc định *Mọi công ty*. Ô **Thương hiệu** mặc định *Mọi thương hiệu*, chọn *Chưa có thương hiệu* để xem hàng chưa gắn thương hiệu; ô này lọc mọi khối trừ bảng ĐMH.
- Ô số: tồn (dùng được, lỗi, đang vận chuyển), **Giá bình quân**, giá trị tồn, mức tối thiểu (*Thiếu so với mức tối thiểu …*, *Đủ* hoặc *Chưa đặt mức tối thiểu*), **ĐMH đang về**.
- Đang xem một kho và có quyền thì có nút **Lập phiếu**.

### Thẻ Hàng vào ra

Hai biểu đồ xếp dọc, cùng trục thời gian: trên là **Tồn cuối mỗi tuần** (hoặc mỗi tháng khi khoảng dài), dưới là **Nhập (lên) và xuất (xuống)**.

- Khoảng xem mặc định **90 ngày** gần nhất, chia theo tuần. Đổi sang **Quý này**, **6 tháng**, **Năm nay** hoặc **Tự chọn** (chọn khoảng ngày). Khoảng dài hơn khoảng ba tháng thì chia theo tháng.
- Câu dưới biểu đồ tóm tắt, ví dụ *Nhập 1.200, xuất 950, tồn đầu 400, tồn cuối 650 cái.*
- Rê chuột lên một cột: khoảng ngày, nhập, xuất, tồn cuối, số phiếu.
- **Bấm một cột** để mở Sổ giao dịch lọc sẵn mã này, khoảng ngày của cột và kho đang xem: thấy từng phiếu.
- Không tính hàng ở ngăn Chờ hủy, Giữ hộ, như ô tồn đầu trang. Chuyển giữa các ngăn của cùng một kho không tính là nhập hay xuất. Phiếu hủy trừ ngược vào nhập hoặc xuất của phiếu gốc.

Mã không vào ra trong khoảng đã chọn thì thẻ ghi *Mã này không vào ra trong khoảng đã chọn; tồn giữ ở …*.

### Các bảng bên dưới

- **Số lượng ở … và các ngăn riêng**: số theo ngăn và theo công ty, cột **Vào gần nhất**. Xem Kho tổng thì mỗi kho một dòng, bấm tên kho để xem riêng kho đó.
- **Các lô của mã này**: mỗi lô ở mỗi kho một dòng, ghi số lô, nơi làm ra, hạn dùng, kho, tồn. Đầu thẻ ghi số lô còn hàng, ví dụ *2 lô còn hàng*. Dòng **Chưa ghi lô** là phần tồn không gắn lô nào, nên dòng **Tổng** luôn bằng tồn của mã: lô L01 còn 300, lô L02 còn 100, chưa ghi lô 50 thì tổng 450. Bấm một dòng để mở trang của lô. Mã chưa có lô thì ghi *Mã này chưa ghi lô nào.*
- **Tiền trong kỳ** (người xem được giá): giá trị đầu kỳ, nhập vào, xuất ra, điều chỉnh giá trị, giá trị cuối kỳ. Phiếu đã hủy được trừ khỏi đúng dòng của nó: nhập 475.000 đ rồi hủy trong cùng kỳ thì *Nhập vào* không còn 475.000 đ đó. Hủy phiếu nhập của kỳ trước thì *Nhập vào* có thể ghi số âm. Hủy phiếu nhập lấy hàng ra theo giá bình quân lúc hủy, nên khi các lần nhập khác giá thì *Nhập vào* còn lại phần chênh: nhập 50 cái giá 16 đ, lúc hủy giá bình quân là 12 đ thì *Nhập vào* còn 200 đ. Người chỉ được xem một kho thì hàng chuyển sang kho khác tính vào *Xuất ra*. Hàng ở ngăn Chờ hủy, Giữ hộ không tính vào các số này (dòng *Hàng Chờ hủy* ghi riêng), nên đưa hàng sang Chờ hủy là *Xuất ra*, và *Giá trị cuối kỳ* đến hôm nay bằng giá trị tồn ở đầu trang.
- **Phiếu kho của mã này**: ngày, số phiếu, lý do, nhập, xuất, tồn sau, phiếu mới nhất ở trên. Ô ngày ngay trên bảng chọn kỳ cần xem, để trống là từ đầu tháng tới hôm nay. Dòng **Tồn đầu kỳ** nằm cuối trang cuối. **Tồn sau** không gồm hàng ở ngăn Chờ hủy, Giữ hộ, nên dòng mới nhất bằng ô tồn đầu trang. Phiếu ở hai ngăn đó vẫn hiện, ghi *không tính vào tồn* và không làm đổi Tồn sau: đang có 50, chuyển 5 sang Chờ hủy thì dòng ở ngăn Dùng được ghi xuất 5, dòng ở ngăn Chờ hủy ghi nhập 5 chữ xám, Tồn sau là 45. Báo cáo **Sổ giao dịch** (KB02) thì khác: cột **Tồn sau giao dịch** tính riêng cho từng ô hàng (kho con, công ty, thương hiệu, lô, chủ hàng), kể cả ngăn Chờ hủy, Giữ hộ. Ở ví dụ trên, KB02 ghi dòng Dùng được còn 45 và dòng Chờ hủy có 5, nên không so được với Tồn sau của trang này, vốn là tồn của cả mã.
- **Đơn mua hàng có mã này** (người có quyền xem ĐMH): đặt, đã nhận, còn về, phiếu nhập kho. Đơn đã đóng có nhãn *Hoàn thành*, *Tạm ngưng* hoặc *Hủy đơn* và **Còn về** là 0. Xem tại một kho thì **Còn về** chỉ tính phần giao về kho đó; đơn giao nhiều kho có dòng nhỏ như *40 về kho khác*. Hàng nhận trước khi kho dùng sổ kho thì ghi *đã nhận, chưa có phiếu kho*.

![Chi tiết mã LHDEMO04: thẻ Các lô của mã này có dòng Chưa ghi lô 7 và Tổng 89; bảng Phiếu kho 10 dòng một trang, ô ngày ngay trên bảng](../du-lieu/261229-lo-hang/lo-cua-ma-va-phieu.png)

### Đổi trang, sắp xếp, lọc theo ngày ở các bảng

- **Đổi trang:** mỗi bảng hiện 10 dòng một trang. Dưới bảng ghi *1–10 trong 247* kèm nút số trang; chọn 20 hoặc 50 dòng ở ô **Hiển thị**. Đổi trang chỉ tải lại bảng đó. Bảng từ 10 dòng trở xuống thì không có thanh này. Dòng tổng luôn là tổng của mọi trang.
- **Sắp xếp:** bấm tên cột có mũi tên. Bấm lần hai thì đảo chiều, lần ba thì về như cũ. Máy xếp trên toàn bộ chứ không riêng trang đang xem. Ví dụ bấm **Nhập** ở bảng Phiếu kho để thấy lần nhập nhiều nhất. Khi đó cột **Tồn sau** vẫn là số tồn ngay sau phiếu ấy theo thứ tự ngày, và dòng Tồn đầu kỳ tạm ẩn.
- **Lọc theo ngày:** ô ngày nằm ngay trên bảng. Phiếu kho lọc theo ngày phiếu; Đơn mua hàng lọc theo ngày đặt; Số seri lọc theo ngày của lần đi gần nhất. Có sẵn *Tháng này*, *Tháng trước*, *90 ngày qua*, *Năm nay*. Ô ngày của bảng nào chỉ lọc bảng đó, riêng ô ở bảng Phiếu kho đổi luôn kỳ của thẻ Tiền trong kỳ.

Trang, cách xếp và khoảng ngày chỉ là cách xem, không làm đổi số nào.

### Mã có số seri

Mã đã từng ghi seri thì trang có thêm các chỗ dưới đây, theo đúng ô Đang xem tại, Công ty, Thương hiệu đang chọn. Mã chưa ghi seri bao giờ thì trang như cũ.

- **Ô seri đầu trang**: mở trang nhờ quét seri ở Tồn kho (mục 11) thì đầu trang có ô *Seri DEMO-IT004*. Bấm x để bỏ, thương hiệu vẫn giữ.
- Ô số **Có seri trong kho**: *7 / 247* là 7 seri đang trong kho trên 247 tồn. Xem Kho tổng thì có dòng nhỏ *3 đã ra*. Xem một kho thì không có dòng này: seri đã ra không còn thuộc kho nào. Số seri ít hơn tồn là do có lần nhập không ghi seri.
- Bảng **Số lượng ở …** có cột **Có seri**: số seri đang ở ngăn đó và dải gọn, ví dụ *7* và *DEMO-IT004 → DEMO-IT010*. Ngăn không có seri nào ghi *0 (chưa ghi)*.
- Khối **Số seri của mã này**: cột Seri, Lô, Đang ở, Lần đi gần nhất (bấm số phiếu để mở phiếu). Lọc bằng ô tìm seri (đúng số hoặc mấy ký tự đầu) và ô trạng thái. Đang xem một kho thì chỉ còn seri *Trong kho*. Seri ở ô đầu trang đứng đầu bảng, có viền; quét một seri đã ra khỏi kho như *DEMO-IT001* thì trang vẫn mở, dòng đứng đầu ghi *Đã ra khỏi kho* kèm phiếu xuất. Bấm một dòng để xem mọi phiếu đã ghi số đó, ngay trên trang.
- Bảng **Phiếu kho của mã này** có cột **Số seri**: seri của mã trên dòng phiếu, số liền nhau gộp thành dải, ví dụ *IT001 → IT010 và 5 seri khác*. Bấm dải để mở hộp xem đủ seri của dòng phiếu đó.
- Ô **Lọc theo số seri** trên bảng Phiếu kho: gõ một số thì bảng chỉ còn các phiếu có seri đó, không giới hạn kỳ, không có dòng Tồn đầu kỳ. Đó là lịch sử vào ra của một cái. Ô này đi cùng ô seri đầu trang: gõ số khác là đổi seri đang xem.

![Chi tiết mã HH00005 mở từ ô quét: ô Thương hiệu đã lọc, ô Seri DEMO-IT004 có nút x, ô Có seri trong kho 7 / 247 kèm 3 đã ra](../du-lieu/261223-quet-seri/seri-chi-tiet-ma-dau-trang.png)

![Bảng Số lượng ở các kho có cột Có seri: Kho Lab Dego có 7 seri DEMO-IT004 → DEMO-IT010, Kho Dr. Xanh ghi 0 (chưa ghi)](../du-lieu/261223-quet-seri/seri-cot-co-seri.png)

![Khối Số seri của mã này: seri đang xem DEMO-IT004 đứng đầu, có viền; bấm một dòng để xem lịch sử](../du-lieu/261223-quet-seri/seri-khoi-so-seri-cua-ma.png)

![Quét seri đã ra khỏi kho DEMO-IT001: dòng đó đứng đầu khối Số seri, có viền, ghi Đã ra khỏi kho và phiếu xuất PX00070](../du-lieu/261223-quet-seri/seri-da-ra-ghim-dau.png)

![Bảng Phiếu kho lọc theo seri DEMO-IT004: chỉ còn phiếu nhập PN00069, cột Số seri ghi dải DEMO-IT001 → DEMO-IT010](../du-lieu/261223-quet-seri/seri-loc-phieu-kho.png)

## 13. Kho — Màn Báo cáo kho và ô chọn mẫu báo cáo

*Tóm tắt:* Tổng quan năm ô số và ba biểu đồ, ô Chọn mẫu báo cáo có tìm, nhóm và ghim, khối Tóm tắt, lọc và Xuất Excel

### Màn tổng quan

Vào **Kho ▸ Báo cáo kho**. Màn mở ra là tổng quan kho, giống trang chủ:

- Năm ô số: **Mã đang tồn** (ở bao nhiêu kho vật lý), **Cần đặt thêm**, **Lô sắp hết hạn** (số lô còn hàng hết hạn trong 30 ngày tới, kể cả lô đã quá hạn; bấm vào mở KB05 lọc sẵn 30 ngày), **Lỗi và chờ hủy** (người không xem được tiền thấy **Mã lỗi và chờ hủy**), **Phiếu 90 ngày**. Bấm một ô để mở báo cáo tương ứng.
- Ba biểu đồ: **Tồn theo kho vật lý** (giá trị tồn, không gồm hàng chờ hủy, giữ hộ và hàng đang vận chuyển; bấm tên kho để mở kho đó), **Nhập xuất 90 ngày** (số phiếu nhập, xuất mỗi tuần, không tính phiếu chuyển kho; bấm cột một tuần để mở KB03 Xuất nhập tồn của tuần đó), **Hàng lỗi và chờ hủy** theo kho. Dưới mỗi biểu đồ có **Mở báo cáo KB…**.

Người không có quyền xem giá thấy số mã, số dòng thay cho tiền.

### Chọn một mẫu báo cáo

1. Bấm ô **Chọn mẫu báo cáo...** ở góc trên.
2. Gõ tên, mã hay việc cần xem vào ô *Tìm tên, mã, việc cần xem...*. Ví dụ gõ *misa* ra KB03 và KB14; gõ *hết hạn* ra KB05.
3. Báo cáo chia nhóm: **Đã ghim**, **Tồn**, **Nhập xuất**, **Tiền**, **Kiểm soát**, **Gửi kế toán**. Bấm ngôi sao để ghim báo cáo hay dùng lên đầu; ghim lưu theo tài khoản, đổi máy vẫn còn.
4. Bấm tên báo cáo để mở.

### Trang một báo cáo

- Khối **Tóm tắt** mở sẵn ở trên: vài ô số và, khi có ích, một biểu đồ. KB03 có Đầu kỳ, Nhập, Xuất, Cuối kỳ và biểu đồ cột **Nhập** cạnh **Xuất** (giá trị) theo ngày khi kỳ tới 14 ngày, theo tuần khi kỳ tới 92 ngày, theo tháng khi dài hơn. KB16 có Tổng sổ sách, Dùng được, Chờ kiểm, Lỗi, Chờ hủy và thanh ngang theo kho vật lý, mỗi phần một màu, cuối thanh ghi tổng. KB15 chỉ vẽ thanh khi có từ hai kho. Thanh xếp lớn tới nhỏ, tối đa 10 thanh, các kho còn lại gom vào **Khác**. Biểu đồ KB07 ghi mốc ngày của từng nhóm tuổi tồn. Số trên trục và nhãn ghi gọn (*286 tr đ*); rê chuột vào cột hay thanh để xem số đủ. Bấm ô hay thanh biểu đồ để lọc bảng; bấm mũi tên để gập.
- Thanh lọc: khoảng ngày, kho, công ty, Loại mã, thương hiệu... tùy báo cáo. Ô có chữ *(bắt buộc)* phải chọn mới ra số; chưa chọn thì bảng ghi *Chọn ... để xem báo cáo*. Ô **Kho vật lý** (KB13, KB16) chỉ liệt kê kho vật lý và Kho tổng, không liệt kê ngăn.
- KB16 có ô **Tính đến ngày**: để trống là hôm nay; chọn ngày trước thì giá trị tính tới hết ngày đó theo ngày phiếu. Ví dụ chọn 30/11 để có số cuối tháng 11; phiếu ngày 28/11 mà 02/12 mới xác nhận vẫn được tính.
- Mục **Cách tính** (gập sẵn, trên thanh lọc) giải thích số của báo cáo, ví dụ KB03 tính phiếu tồn ban đầu vào đầu kỳ. Bấm chữ **Cách tính** để mở.
- Bảng: bấm mã hàng để mở chi tiết mã, bấm tên kho để mở kho. Tên kho dài tự xuống dòng. Kho chỉ có một ngăn ghi gọn tên kho, ví dụ *Đang vận chuyển*.
- **Xuất Excel** lấy đúng bộ lọc và thứ tự đang xem. Đầu tệp ghi tên báo cáo, kỳ, bộ lọc đã chọn (ghi bằng tên), người xuất và giờ xuất (KB16 ghi *Tính đến ngày* thay cho kỳ); cuối bảng có dòng **Tổng** cộng các cột số lượng và tiền (đơn giá, số ngày không cộng). Người không có quyền xuất không thấy nút.
- Nút **Tổng quan** để quay lại màn tổng quan; ô chọn mẫu báo cáo có cả ở đây để đổi nhanh.

### Các mẫu báo cáo

| Mã | Tên | Nhóm | Trả lời câu hỏi |
|---|---|---|---|
| KB02 | Sổ giao dịch | Nhập xuất | Một mã ở một kho đã vào, ra những lần nào, mỗi lần xong còn bao nhiêu |
| KB03 | Xuất nhập tồn theo kỳ | Nhập xuất | Đầu kỳ, nhập, xuất, cuối kỳ của từng mã. Ô **Một dòng là**: Kho + thương hiệu + mã, Gộp theo mã, Gộp theo kho vật lý, Gộp theo mã kho Misa. Hàng chỉ đi ngang kho Đang vận chuyển trong kỳ (đầu kỳ, cuối kỳ bằng 0) không hiện dòng; chuyến có hao hụt trên đường vẫn hiện, hao hụt ở cột **Trong đó hao hụt** |
| KB05 | Tồn theo lô và hạn dùng | Tồn | Lô nào sắp hết hạn; bấm dòng mở hộp Chi tiết lô, xem bài ô Lô (mục 18) |
| KB06 | Cần đặt thêm | Kiểm soát | Mã nào dưới mức tối thiểu sau khi tính hàng đang tới và ĐMH đang về, nên đặt thêm bao nhiêu |
| KB07 | Tuổi tồn và chi phí lưu kho | Tồn | Hàng nằm kho bao lâu, hàng chậm luân chuyển |
| KB08 | Tồn tại nơi gia công | Tồn | Hàng của mình đang nằm ở nơi gia công nào |
| KB12 | So phiếu nhập kho với đơn mua hàng | Kiểm soát | Hàng Thu mua đã nhận có nhập đủ vào kho chưa |
| KB13 | Sổ tổng theo kho tổng | Kiểm soát | Vào ra của cả công ty, hàng đang đi đường |
| KB14 | Bảng kê gửi kế toán | Gửi kế toán | Phiếu đã xác nhận theo công ty và khoảng ngày, kèm tài khoản gợi ý |
| KB15 | Hàng lỗi và chờ tiêu hủy | Kiểm soát | Đang có bao nhiêu hàng lỗi, chờ hủy, ở đâu, nằm bao lâu. Cột **Ngăn** ghi Lỗi hoặc Chờ hủy; ô lọc **Ngăn** chọn một trong hai |
| KB16 | Giá trị tồn theo kho | Tiền | Mỗi kho đang giữ bao nhiêu tiền hàng |

### KB03 khi Sản xuất giảm số Nhận về

Sản xuất sửa một lần nhận về từ 2.000 còn 1.500 thì máy giữ phiếu 2.000 và lập thêm phiếu chuyển ngược 500. Vì vậy báo cáo KB03 ghi cả hai chiều. Ví dụ nơi gia công làm 3.000, đầu kỳ hai kho đều chưa có hàng:

| Kho | Nhập khác | Chuyển đến | Chuyển đi | Cuối kỳ |
|---|---|---|---|---|
| Kho công ty | 0 | 2.000 | 500 | **1.500** |
| Kho nơi gia công | 3.000 | 500 | 2.000 | **1.500** |

Số này đúng, không phải nhập trùng. Muốn biết số nhận về thật thì lấy **Chuyển đến** trừ **Chuyển đi**: 2.000 - 500 = 1.500 (khi kho công ty không chuyển hàng đó đi đâu khác). Muốn xem từng phiếu thì mở **KB02 Sổ giao dịch**, chọn mã hàng và kho công ty; gõ số đơn vào ô tìm của KB02 chỉ ra phiếu nhập và phiếu gửi, không ra phiếu nhận. Cách máy lập các phiếu này xem bài sửa sai (mục 10).

## 14. Kho — Báo cáo cuối kỳ gửi kế toán

*Tóm tắt:* Thứ tự gợi ý KB14, KB03, KB16, KB15, KB12 và bộ lọc nên chọn, Xuất Excel; việc chưa có

### Ai làm

Kế toán kho (cần quyền xem giá trị tồn mới thấy tiền).

### Thứ tự gợi ý

| Bước | Báo cáo | Để làm gì | Bộ lọc nên chọn |
|---|---|---|---|
| 1 | **KB14 Bảng kê gửi kế toán** | Danh sách chứng từ trong kỳ kèm mã kho kế toán, để gửi kế toán | Khoảng ngày (tháng), Công ty; Loại nhập xuất nếu chỉ cần một nghiệp vụ. Mặc định bỏ phiếu chuyển trong cùng một kho vật lý; tick **Hiện cả chuyển trong cùng kho vật lý** nếu cần |
| 2 | **KB03 Xuất nhập tồn theo kỳ** | Đầu kỳ, nhập, xuất, cuối kỳ để đối chiếu | Khoảng ngày; **Một dòng là**: *Gộp theo mã kho Misa* |
| 3 | **KB16 Giá trị tồn theo kho** | Mỗi kho đang giữ bao nhiêu tiền | Tính đến ngày (ngày cuối kỳ), Công ty, Kho vật lý |
| 4 | **KB15 Hàng lỗi và chờ tiêu hủy** | Giá trị hàng lỗi, chờ hủy để xử lý | Công ty, Ngăn (Lỗi / Chờ hủy) |
| 5 | **KB12 So phiếu nhập kho với đơn mua hàng** | Nhận có khớp đơn không, trước khi thanh toán | Khoảng ngày, Công ty, Nhà cung cấp, Loại lệch |

Bấm **Xuất Excel** ở mỗi báo cáo để lưu. Ở KB14, ô Tóm tắt có Số phiếu, Số dòng, Tổng tiền để soát nhanh trước khi gửi. Ví dụ tháng 11 có 120 phiếu, 860 dòng: so với số dòng bên phần mềm kế toán sau khi nhập.

Mã kho kế toán phải điền ở Danh mục kho (mục 15) trước; kho chưa có mã thì cột mã để trống và KB03 ghi *(chưa có mã Misa)*.

### Chưa có

Chốt sổ tháng (khóa không cho sửa tháng cũ) và giá tạm khi chưa có hóa đơn chưa làm.

## 15. Kho — Thêm kho, ngăn riêng, giao thủ kho, mức tối thiểu

*Tóm tắt:* Thêm kho, Sửa kho, ngăn riêng Lỗi / Chờ hủy / Giữ hộ, mã kho kế toán, Gán thủ kho, người xác nhận khác người lập, mức tối thiểu

### Thêm một kho vật lý

Người làm: quản lý kho hoặc quản trị (quyền thêm kho).

1. Vào **Kho ▸ Danh mục kho**, bấm **Thêm kho**.
2. **Mã kho**: chữ không dấu và số viết liền, khóa sau khi tạo (ví dụ KHOB19). **Tên kho**. **Loại địa điểm**: Nhà máy, Nơi gia công hoặc Thương mại (khóa khi sửa). **Công ty**.
3. **Mã kho kế toán (Misa)**: một mã cho cả kho vật lý. **Mã liên kết**: mã cũ, tên gọi khác, cách nhau dấu phẩy. Nơi gia công phải chọn **Nhà cung cấp gia công**.
4. **Địa chỉ và liên hệ**: địa chỉ, người nhận hàng, điện thoại, giờ nhận hàng, ghi chú giao hàng (hiện cho nhà cung cấp và tài xế).
5. **Ngăn riêng của kho**: hàng dùng được không cần khai. Bật ngăn cần dùng: **Lỗi** (hàng hỏng, chờ xử lý), **Chờ hủy** (không tính vào tồn), **Giữ hộ** (hàng của nơi khác gửi). Máy bật sẵn theo loại địa điểm: Nhà máy có Lỗi, Chờ hủy; Nơi gia công có thêm Giữ hộ; Thương mại có Hàng khách trả lỗi, Chờ hủy. Tên ngăn đổi được.
6. Bấm **Lưu**.

Kho đã có phiếu thì không xóa, chỉ tắt công tắc **Đang dùng** ở hộp sửa. Tắt kho là tắt luôn các ngăn của kho. Kho còn hàng, còn phiếu nháp hoặc còn phiếu chuyển đang trên đường tới thì máy chưa cho tắt và nói rõ còn vướng gì. Kho cảng và Đang vận chuyển là kho hệ thống do máy tạo.

### Sửa kho, sửa ngăn riêng

Mở kho, bấm **Sửa kho** hoặc **Sửa ngăn riêng** (cùng một hộp). Tắt một ngăn chỉ được khi ngăn đó hết hàng: máy báo *Còn 3 mã ở ngăn Lỗi, chuyển hết ra trước khi tắt*. Kho chưa có ngăn Chờ hủy thì nút chuyển hủy ở màn tồn bị mờ; chưa có ngăn Lỗi thì không nhận hàng lỗi vào kho đó được.

**Công ty** của kho: kho chưa có công ty thì gắn lúc nào cũng được, kể cả khi đã có phiếu; tồn và sổ cũ giữ nguyên. Kho đã có công ty mà ngăn đã có phiếu thì không đổi, không bỏ công ty được nữa, nên chọn cho đúng ngay lần đầu.

**Mã kho kế toán** cần cho báo cáo KB14 và KB03 gộp theo mã kho Misa; để trống thì cột mã trống.

### Giao một người làm thủ kho: hai bước

1. **Gán vai:** *Quản trị ▸ Phân quyền tài khoản*, mở tài khoản, thêm vai **Kho sản xuất — Thủ kho**.
2. **Gán kho:** mở kho ở Danh mục kho, ô **Thủ kho** bấm **Gán thủ kho**. Chọn **Tài khoản thủ kho**, **Nhận hàng của công ty** (*Mọi công ty* hoặc một công ty), ghi chú, bấm **Gán thủ kho**. Gán ở kho vật lý là gồm mọi ngăn.

Thiếu bước 2 thì thủ kho thấy *Chưa được giao kho nào*. Gỡ: bấm dòng thủ kho trong bảng, bấm **Gỡ khỏi kho**. Bước 2 cần quyền sửa phân quyền.

Thủ kho không thấy giá, không hủy được phiếu đã xác nhận, không xuất Excel. Người vừa giữ kho vừa quản lý thì gán thêm vai **Kho sản xuất — Quản lý sản xuất**, không sửa vai thủ kho (vai dùng chung cho mọi thủ kho). Kế toán dùng vai **Kho sản xuất — Kế toán kho**.

### Người xác nhận phải khác người lập

*Quản trị ▸ Cấu hình hệ thống*, ô **Kho sản xuất: người xác nhận phải khác người lập** (bật sẵn). Áp cho mọi kho; chỉ tắt khi không kho nào cần hai người. Xem bài xác nhận (mục 6).

### Mức tối thiểu

Mức tối thiểu của một mã ở một kho (và lượng đặt tối thiểu) hiện ở cột **Mức tối thiểu** các màn tồn và dùng cho cảnh báo thiếu, báo cáo KB06. Ví dụ nắp NAP-01 ở Kho Nhà máy A tối thiểu 1.000, đang có 700 dùng được và 100 đang tới: cột Đủ / thiếu ghi *Thiếu 200*.

**Màn chưa có ô để đặt hay sửa mức.** Mức do quản trị nạp từ tệp; cần đặt mới hay đổi thì gửi danh sách (mã, kho, mức, lượng đặt tối thiểu) cho quản trị hệ thống. Mã chưa có mức thì ghi *Chưa đặt mức*. Mức chung cho mọi thương hiệu ghi kèm *(mức chung)*.

## 16. Kho — Màn Loại nhập xuất

*Tóm tắt:* Cột Hàng đi thế nào, lọc, hộp chi tiết có câu ví dụ, sửa tên / mô tả / ngăn, Ngừng dùng và Dùng lại, loại Hệ thống chỉ xem

### Màn này dùng để làm gì

Mỗi **loại nhập xuất** (lý do của phiếu, ví dụ *Xuất mẫu thử*, *Kiểm đạt*) quyết định phiếu lấy hàng ở ngăn nào và đưa vào ngăn nào của cùng kho vật lý. Màn ở **Kho ▸ Thiết lập ▸ Loại nhập xuất**. Ai cũng xem được danh sách; người có quyền sửa kho (quản lý kho, quản trị) mới sửa được.

Màn không có nút thêm loại mới và không xóa loại. Loại không dùng nữa thì bấm **Ngừng dùng**.

### Đọc danh sách

| Cột | Ý nghĩa |
|---|---|
| **Mã** | Mã loại, ví dụ XUAT_MAU |
| **Tên** | Tên hiện ở ô chọn khi lập phiếu. Nhãn **Hệ thống** cạnh tên: loại máy dựa vào (phiếu nhận hàng theo đơn mua, in phiếu, báo cáo), chỉ xem |
| **Loại phiếu** | Nhập, xuất, chuyển hay điều chỉnh |
| **Hàng đi thế nào** | Ngăn đi → ngăn đến trên một dòng, cùng màu nhãn ngăn ở Danh mục kho |
| **Trạng thái** | *Đang dùng* (xanh) hoặc *Ngừng dùng* (xám) |

Đọc cột **Hàng đi thế nào** như sau:

- *Chờ kiểm → Dùng được*: phiếu loại này trừ ở ngăn Chờ kiểm, cộng vào ngăn Dùng được của cùng kho (loại *Kiểm đạt*).
- *Chờ hủy → Ra khỏi kho*: lấy ở ngăn Chờ hủy rồi hàng ra khỏi kho (loại *Xuất hủy*).
- *Vào từ ngoài → Theo tình trạng hàng của dòng*: loại nhập; hàng vào ngăn theo tình trạng hàng của từng dòng.
- *Người lập chọn*: loại không cố định ngăn đi; người lập chọn ở ô **Lấy từ** của phiếu.
- *Kho đến người lập chọn*: loại chuyển sang kho khác; người lập chọn kho đến trên phiếu.

### Tìm và lọc

- Ô **Tìm mã, tên loại…**: gõ không dấu thì tìm bỏ dấu (*xuat huy* ra *Xuất hủy*); gõ có dấu thì so đúng dấu (*hủy* không ra *Chuyển kho*).
- **Loại phiếu**: Tất cả, hoặc một loại phiếu. Ô ghi kèm tên ô khi đã chọn, ví dụ *Loại phiếu: Phiếu xuất*.
- **Trạng thái**: *Trạng thái: Đang dùng* / *Trạng thái: Ngừng dùng*.
- **Đổi ngăn**: *Đổi ngăn: Hệ thống, khóa* (loại máy dựa vào, chỉ xem) / *Đổi ngăn: Sửa được* (loại có ít nhất một ô ngăn sửa được). Loại phiếu nhập không nằm trong nhóm Sửa được vì không có ô ngăn nào để sửa (hàng vào ngăn theo tình trạng hàng của từng dòng).

Cuối thanh lọc ghi số loại đang hiện, ví dụ *38 loại*. Trên điện thoại, ba ô lọc gom vào nút lọc cạnh ô tìm.

### Xem chi tiết một loại

Bấm dòng để mở hộp chi tiết. Tiêu đề hộp là tên loại (ví dụ *Xuất mẫu thử*), dòng dưới ghi *Loại nhập xuất, mã XUAT_MAU*. Hộp bày ra ngoài: **Tên**, **Loại phiếu**, **Cần chứng từ gốc**, **Mô tả**, **Ngăn đi**, **Ngăn đến** và câu ví dụ. Các thông tin ít cần nằm trong mục thu gọn **Thông tin kỹ thuật** (bấm để mở): **Mã**, **Nhóm báo cáo**, **Tính vào hao hụt**, **Hàng vào tính giá 0**, **Máy nạp sẵn**, **Thứ tự trong ô chọn**, và công tắc **Hỏi khoản mục chi phí**: bật thì phiếu loại này có ô Khoản mục chi phí. Người có quyền sửa danh mục kho đổi được công tắc này, kể cả ở loại hệ thống; bấm **Lưu**.

Dưới hai ô ngăn có một **câu ví dụ** đổi ngay khi chọn ngăn khác, để biết trước phiếu sẽ trừ, cộng ở đâu. Ví dụ loại xuất có Ngăn đi = Lỗi: hộp ghi *lập phiếu 10 chai ở kho … thì trừ 10 ở ngăn Lỗi, 10 chai ra khỏi kho*. Đổi Ngăn đi về trống thì câu đổi thành *trừ 10 ở ngăn người lập chọn (chưa chọn là Dùng được)*.

### Sửa tên, mô tả, ngăn

Chỉ loại **không** mang nhãn Hệ thống, và chỉ người có quyền sửa kho.

1. Bấm dòng loại cần sửa.
2. Sửa **Tên** (bắt buộc, tối đa 100 ký tự, không trùng tên loại khác) và **Mô tả** (tối đa 255 ký tự) nếu cần.
3. Chọn **Ngăn đi**, **Ngăn đến**. Chọn *Người lập chọn* để bỏ cố định ngăn đi. Luật: loại phiếu nhập không có ngăn đi; chỉ loại phiếu chuyển mới có ngăn đến; hai ngăn không được trùng nhau.
4. Đọc lại câu ví dụ, rồi bấm **Lưu**. Nút Lưu chỉ sáng khi có thay đổi.

Lỡ bấm **Đóng** (hoặc Esc, bấm ra ngoài) khi còn thay đổi chưa lưu: hộp hỏi lại, chọn **Ở lại sửa tiếp** để quay lại, hoặc **Bỏ thay đổi** để đóng mà không lưu.

Ví dụ: muốn *Xuất khác* luôn lấy từ ngăn Lỗi thì đặt Ngăn đi = Lỗi; từ đó ô Lấy từ của phiếu loại này thành chỉ xem và ghi Lỗi.

**Đổi ngăn chỉ áp cho lần lưu phiếu sau**; phiếu đã lưu giữ nguyên ngăn cũ. Đổi tên thì ô chọn khi lập phiếu hiện tên mới; phiếu cũ vẫn là loại đó.

### Ngừng dùng, Dùng lại

- Bấm **Ngừng dùng** trong hộp chi tiết: máy báo *Đã ngừng dùng loại …* kèm tên loại. Loại không hiện ở ô chọn khi lập phiếu nữa, máy chặn phiếu mới dùng nó. Phiếu đã lập giữ nguyên.
- Không xóa hẳn: lọc **Trạng thái: Ngừng dùng**, mở loại đó, bấm **Dùng lại** (máy báo *Đã dùng lại loại …*) là dùng tiếp được.
- Ví dụ: kho không còn cho tặng hàng thì ngừng dùng *Nhập cho tặng*; người lập phiếu bớt một dòng thừa trong ô chọn.

### Loại có nhãn Hệ thống

Hộp ghi nhãn *Loại hệ thống* và chỉ xem: không đổi ngăn, tên, mô tả hay ngừng dùng. Đó là các loại máy gọi đích danh, như *Nhập mua* (nhận hàng theo đơn mua), *Kiểm đạt*, *Phát hiện lỗi*, *Xử lý xong*, *Chuyển kho*, *Chuyển chờ hủy*, *Xuất hủy*. Cần đổi thì báo quản trị hệ thống.

Ngăn của từng loại dùng ra sao khi lập phiếu: xem bài lập phiếu (mục 4) và bài chuyển ngăn trong cùng kho (mục 8).

## 17. Kho — Lỗi thường gặp và câu hay hỏi

*Tóm tắt:* Phiếu nhập rồi mà tồn không đổi, không đủ tồn, không thấy giá, không thấy kho, nút mờ, sửa sai, Kho tổng tính gì

### Lỗi thường gặp

| Hiện tượng | Nghĩa là | Làm gì |
|---|---|---|
| Lập phiếu rồi mà tồn không đổi | Phiếu còn *Nháp* | Mở phiếu bấm **Xác nhận** |
| *Không đủ tồn: …; kho còn … của công ty khác (Công ty B), tồn tính riêng từng công ty* | Hàng ở kho là của công ty khác | Sửa ô Công ty của phiếu, xem bài xác nhận (mục 6) |
| *Chưa được giao kho nào. Liên hệ quản lý kho để được giao.* | Chưa được gán vào kho | Quản trị gán ở Danh mục kho (mục 15) |
| *Kho … chưa có ngăn …; thêm ở Danh mục kho.* | Loại nhập xuất cần một ngăn kho chưa bật | Quản lý kho bật ngăn, hoặc chọn loại khác |
| *Phiếu chuyển lỗi / hủy phải ghi lý do (ô Ghi chú)* | Phiếu vào hoặc ra ngăn Lỗi, Chờ hủy | Ghi lý do ở ô Ghi chú |
| *Người hủy phiếu phải khác người lập phiếu* | Luật hai người đang bật | Nhờ quản lý kho khác hủy |
| Bấm Xác nhận phiếu chuyển bị báo không thuộc kho được giao | Phiếu chuyển do thủ kho kho đi xác nhận xuất; kho đến chỉ bấm **Nhận hàng** | Báo thủ kho kho đi |
| Không thấy cột giá, thành tiền | Tài khoản không có quyền xem giá trị tồn (thủ kho mặc định không thấy) | Cần xem thì xin thêm vai |
| Không thấy nút **Xuất Excel** | Thiếu quyền xuất | Xin quyền hoặc nhờ kế toán xuất |
| Tồn sau đỏ *(thiếu …)* | Phiếu xuất quá số đang có ở đúng ngăn, đúng công ty | Giảm số, đổi ô Lấy từ hoặc công ty |

### Câu hay hỏi

**Nhập sai số thì sửa sao?** Phiếu nháp thì sửa thẳng. Phiếu đã xác nhận thì hủy phiếu rồi lập lại; lần nhận theo ĐMH thì bấm **Sửa số nhận**. Không có cách sửa tay số tồn. Xem bài sửa sai (mục 10).

**Sao có phiếu chuyển hàng ngược về nơi gia công mà không ai lập?** Bên Sản xuất vừa giảm số Nhận về ở Đơn hàng sản xuất, máy tự chuyển ngược phần giảm. Không phải hàng bị trả lại và không phải lỗi. Xem bài sửa sai (mục 10).

**Muốn xem riêng tồn bao bì ở một kho?** Mở kho đó, lọc **Loại mã: Vật tư bao bì**.

**Một mã đang ghi sai Loại mã?** Sửa ở màn Sản phẩm (phân hệ Sản xuất). Không cần lập phiếu kho.

**Kho tổng có tính hàng chờ hủy không?** Không. Kho tổng tính hàng dùng được, chờ kiểm, lỗi, Kho cảng và đang vận chuyển; không tính Chờ hủy và Giữ hộ.

**Duyệt phiếu kho có chặn hàng đi không?** Không. Phiếu kho xác nhận trước, duyệt sau; duyệt chỉ ghi lịch sử và ô ký bản in.

**Phiếu xuất sao không có ô chọn Tình trạng hàng ở dòng?** Tình trạng hàng theo ô **Lấy từ** ở đầu phiếu; một phiếu một ngăn. Trả cả hàng tốt và hàng lỗi thì lập hai phiếu.

**Đặt mức tối thiểu ở đâu?** Màn chưa có ô đặt; gửi danh sách cho quản trị, xem bài thiết lập (mục 15).

**Chưa có gì?** Chốt sổ tháng, giá tạm khi chưa có hóa đơn, bán nội bộ giữa hai công ty, trả hàng giữ hộ.

## 18. Kho — Ô Lô trên dòng phiếu, hộp Chi tiết lô và hạn dùng

*Tóm tắt:* Ô Lô trên dòng phiếu: máy chọn lô hạn gần trước, đổi lô, Không lô; phiếu nhập gõ thẳng số lô; hộp Chi tiết lô ở KB05; Số ngày hạn dùng của mã

### Lô và hạn dùng là gì?

Một **lô** là một đợt hàng cùng ngày sản xuất, cùng hạn dùng. Ví dụ nhận 400 nắp NAP-01: 300 cái lô *L01* hạn 30/06/2027, 100 cái lô *L02* hạn 31/12/2027. Hàng không theo lô thì ghi *Không lô*.

Lô ghi lúc nhận hàng theo ĐMH, xem bài nhận hàng (mục 2). Bài này nói ô **Lô** trên dòng phiếu kho, hộp **Chi tiết lô** và ô **Số ngày hạn dùng** của mã. Hàng theo dõi từng cái thì xem bài Số seri (mục 19).

### Phiếu xuất, chuyển: máy chọn lô, bạn đổi được

1. Lập phiếu như thường, xem bài lập phiếu (mục 4). Lưu nháp xong, máy tự chọn lô cho từng dòng: lô có hạn dùng gần nhất lấy trước. Dòng do máy chọn có nhãn nhỏ *máy chọn*; dưới bảng ghi *Máy lấy lô có hạn dùng gần nhất trước; bấm ô Lô để đổi.*
2. Muốn lấy lô khác thì bấm ô **Lô** của dòng. Hộp nhỏ bày các lô còn hàng ở kho của phiếu, mỗi lô ghi hạn dùng, còn bao nhiêu ngày và số còn. Ví dụ: *L01 · 30/06/2027 · Còn 300*, *L02 · 31/12/2027 · Còn 100*, *Không lô · Còn 50*.
3. Bấm lô cần lấy, hoặc gõ hay quét đúng số lô vào ô **Tìm số lô** rồi nhấn Enter. Số không có trong kho của phiếu thì hộp báo *Kho này không có lô LA-99.*

Thứ tự trong hộp giống thứ tự máy chọn: lô còn hạn gần nhất trước, rồi lô chưa ghi hạn dùng, rồi hàng không lô; lô **đã hết hạn** nằm cuối, chữ đỏ. Bạn chọn lô hay chọn **Không lô** thì máy không tự chọn lại dòng đó nữa.

![Hộp chọn lô: sắp hết hạn trước, chưa ghi hạn, không lô, đã hết hạn cuối](../du-lieu/261221-lo-cum-d/xuat-o-lo-han-dung-1440.png)

**Một dòng cần hai lô:** máy tách thành hai dòng, mỗi dòng một lô. Ví dụ xuất 350 nắp NAP-01: dòng 300 cái lô L01 và dòng 50 cái lô L02. Dòng tách mà đang nhập theo đơn vị giao dịch thì máy đổi về đơn vị kho.

Dòng máy chọn mà bạn đổi mã, số lượng, thương hiệu hay tình trạng hàng thì máy chọn lại khi lưu. Lúc xác nhận, lô máy chọn không còn đủ hàng (người khác vừa xuất) thì máy chia lại theo tồn mới nhất.

Dòng có ghi số seri mà bạn chưa chọn lô thì máy lấy lô của seri trước, xem bài Số seri (mục 19).

Người không có quyền xem tồn chỉ thấy số lô và hạn dùng, không thấy số còn.

### Phiếu nhập: gõ thẳng số lô

1. Gõ hoặc quét số lô thẳng vào ô **Lô** của dòng, rồi nhấn Enter để sang ô kế. Không cần dùng chuột.
2. Đọc dòng nhỏ máy báo dưới ô (bảng dưới).
3. Lưu phiếu. Lô mới chỉ được tạo lúc lưu, nên gõ sai rồi sửa lại thì không để lại lô thừa.

| Máy báo | Nghĩa là | Làm gì |
|---|---|---|
| *Lô đã có* kèm hạn dùng | Mã này đã có đúng lô đó | Không phải làm gì, máy gắn lô khi lưu |
| *Lô mới* | Mã chưa có lô này | Điền **Ngày sản xuất**, **Hạn dùng** nếu biết. Để trống hạn dùng thì máy tính từ ngày sản xuất cộng **Số ngày hạn dùng** của mã (xem mục cuối bài) |
| *Số lô này đã có ở nơi khác. Chọn một:* | Trùng số với lô của nơi làm ra khác. Phiếu không có nhà cung cấp thì câu là *Số lô này có ở nhiều nơi làm ra. Chọn một:* | Đúng là lô đó thì bấm **Dùng lô của** nơi ấy; hàng của nhà cung cấp trên phiếu thì bấm **Tạo lô mới cho nơi này** |
| *Có phải lô L-0512 không?* | Gõ *L0512*, gần giống một lô đã có, chỉ khác dấu gạch, dấu chấm hay khoảng trắng | Gõ thiếu dấu thì bấm **Dùng L-0512**; đúng là lô khác thì để nguyên |

- Chữ hoa, chữ thường không tính là khác: gõ *l03* vẫn ra lô *L03*. Để trống ô Lô là hàng không lô.
- Không nhớ số thì bấm nút mũi tên cạnh ô để chọn trong các lô đã có. Phiếu có nhà cung cấp thì danh sách chỉ bày lô của nhà cung cấp đó.
- Lúc bấm Lưu mà máy báo *số lô … đã có ở nơi làm ra khác, chọn đúng lô* là vì người khác vừa ghi lô cùng số trên phiếu nháp của họ. Phiếu chưa lưu; chọn lô ngay ở dòng đó rồi lưu lại.
- Phiếu điều chỉnh: dòng tăng gõ số lô như phiếu nhập, dòng giảm chỉ chọn lô đang có hàng.

![Ô Lô ở phiếu nhập, từ trên xuống: lô đã có, trùng số với nơi khác, gần giống lô L-0512, lô mới](../du-lieu/261229-lo-hang/lo-go-thang-phieu-nhap.png)

### Dòng không đổi lô được

Ô Lô chỉ xem ở dòng theo ĐMH (lô ghi lúc nhận hàng), dòng trả nhà cung cấp và dòng kiểm kê. Phiếu đã xác nhận thì ô Lô chỉ xem.

### Xem lô sắp hết hạn: báo cáo KB05

1. Vào **Báo cáo kho**, gõ *hết hạn* vào ô tìm mẫu, chọn **KB05 Tồn theo lô và hạn dùng**. Xem bài Báo cáo kho (mục 13).
2. Bấm một dòng để mở hộp **Chi tiết lô**: **Số lô**, **Nơi làm ra**, **Ngày sản xuất**, **Hạn dùng**, **Số CAS**, ô **Dùng được**, **Ghi chú Lab**, **Ghi chú**.
3. Người có quyền sửa tồn kho sửa được các ô rồi bấm **Lưu**; người khác chỉ xem, bấm **Đóng**.

- Bỏ chọn **Dùng được** khi lô không dùng được nữa, ví dụ Lab trả về.
- Đổi số lô trùng một lô đã có thì hộp báo cách gộp: lập phiếu loại **Đổi lô, gộp lô**.
- Hạn dùng trước ngày sản xuất thì hộp nhắc *Hạn dùng đang trước ngày sản xuất, xem lại hai ngày.*, vẫn cho lưu.

**Tìm theo số lô:**

- KB05 có ô lọc **Số lô** ngay sau ô Mã hàng. Gõ một phần số lô, chữ hoa hay chữ thường đều được: gõ *l-05* ra cả L-0512 và L-0533. Đang lọc số lô thì dòng *Không lô* không hiện.
- **Sổ giao dịch** (KB02) cũng có ô **Số lô**, sau ô Phân loại hàng; tồn đầu kỳ và cột **Tồn sau giao dịch** tính riêng cho lô đó. Ô **Từ ngày** mặc định là đầu tháng, nên lô nhận từ tháng trước có thể trông như không có phiếu nào: lùi Từ ngày lại.
- Trong hộp **Chi tiết lô**, bấm **Xem mọi phiếu của lô** để mở Sổ giao dịch lọc sẵn mã, số lô và Từ ngày là ngày phiếu đầu tiên của lô. Lô chưa có phiếu nào thì không có nút này.

Ở màn một kho, bảng tồn của ngăn có cột **Lô** và **Hạn dùng** khi hàng có lô. Còn 30 ngày trở xuống thì hạn dùng chữ cam kèm *(còn N ngày)*; quá hạn thì chữ đỏ *(đã hết hạn)*.

![Cột Hạn dùng ở bảng tồn của ngăn: còn 19 ngày chữ cam, đã hết hạn chữ đỏ](../du-lieu/261221-lo-cum-d/cot-han-dung-1440.png)

### Số ngày hạn dùng của mã

Ở màn **Sản phẩm** (phân hệ Sản xuất), ô **Số ngày hạn dùng** ghi hàng dùng được bao nhiêu ngày kể từ ngày sản xuất. Ví dụ ghi 730: lô sản xuất 01/01/2027 thì máy tự ghi hạn dùng 01/01/2029. Hàng không có hạn thì để trống. Người có quyền sửa sản phẩm mới sửa được ô này.

## 19. Kho — Số seri: ghi lúc nhận, chọn lúc xuất, tra đang ở đâu

*Tóm tắt:* Hộp nhập seri (dán, quét, dải số); ghi seri lúc nhận hàng; chọn seri khi xuất; máy lấy lô theo seri; cảnh báo nào bấm tiếp được; tra seri qua ô tìm Tồn kho và chi tiết mã; hủy phiếu thì seri về đâu

### Số seri dùng để làm gì?

**Số seri** là số riêng của từng cái hàng. Ví dụ nhận 5 máy bơm MAY-01, mỗi máy một số từ *SN-24001* tới *SN-24005*. Ghi seri thì sau này tra được từng máy đang ở kho nào, đã xuất bằng phiếu nào.

**Seri không bắt buộc.** Không ghi thì nhận, xuất vẫn như thường. Ghi một phần cũng được: nhận 5 máy mà chỉ ghi 3 số vẫn lưu. Máy đếm tồn theo **số lượng** của phiếu, không theo số seri.

### Hộp nhập số seri

Có ba cách, dùng lẫn được trong cùng một hộp:

- **Dán danh sách**: chép cột số từ Excel hoặc tin nhắn, dán vào ô, bấm **Thêm từ danh sách dán**. Các số cách nhau bằng xuống dòng, dấu phẩy hoặc chấm phẩy.
- **Quét mã vạch**: đặt con trỏ vào ô, quét lần lượt từng cái. Máy quét phải gửi phím Enter sau mỗi số; quét xong mà số chưa vào danh sách thì nhấn Enter.
- **Dải số**: gõ số đầu *SN-24001*, số cuối *SN-24005*, bấm **Sinh dải**, máy ra đủ 5 số. Hai số phải giống phần chữ và kết thúc bằng chữ số.

Hộp đếm *Đã có 5 seri*. Bấm dấu X để bỏ một số, **Xóa hết** để làm lại. Xong bấm **Lưu seri**; seri mới nằm trong phiếu đang mở, bạn vẫn phải lưu hoặc xác nhận phiếu.

![Hộp số seri lúc nhận hàng: gõ dải số, máy ra đủ 4 số](../du-lieu/261222-so-seri/seri-luc-nhan.png)

Số ghi *trùng* là có hai lần trong danh sách; lưu phiếu thì máy chỉ giữ một. Số ghi *đang ở Kho B* là máy đang thấy số đó nằm trong kho rồi: xem lại có đọc nhầm số không.

Mỗi số dài tối đa 80 ký tự, mỗi dòng tối đa 5.000 số, mỗi phiếu tối đa 20.000 số.

### Ghi seri lúc nhận hàng theo ĐMH

1. Mở hộp **Ghi lần nhận** như thường, xem bài nhận hàng (mục 2).
2. Hàng không chia lô: bấm **Số seri**.
3. Hàng có lô: ở dòng của từng lô bấm **Seri**. Phần chưa gán lô thì bấm **Seri phần không lô**.
4. Bấm **Xác nhận**. Seri hiện ở mục **Các lần nhận**, ví dụ *Seri (5): SN-24001, SN-24002…*

Phiếu nhập lập tay thì bấm nút **Seri** ở cột **Số seri** của dòng, xem bài lập phiếu (mục 4).

### Chọn seri khi xuất hoặc chuyển ngăn

Dùng cho phiếu xuất và phiếu chuyển ngăn trong cùng kho. Phiếu không có cột **Số seri** là phiếu không ghi seri.

1. Ở dòng hàng bấm nút **Seri**.
2. Phần **Chọn seri đang trong kho** bày các số đang có ở kho của phiếu, kèm lô nếu có. Đánh dấu số cần lấy, gõ đầu số để tìm, hoặc bấm **Chọn cả** để lấy hết các số đang bày. Vẫn dán, quét, gõ dải được. Người không có quyền xem tồn thì không thấy phần này.
3. Bấm **Lưu seri**, nút đổi thành ví dụ *3 seri*. Bấm **Lưu nháp** để lưu phiếu.

![Hộp số seri của dòng phiếu xuất: đánh dấu số đang có trong kho, bên phải là số đã chọn](../du-lieu/261222-so-seri/seri-chon-trong-kho.png)

### Máy chọn lô khi dòng có seri

Bạn đã tự chọn lô thì máy giữ nguyên. Chưa chọn thì máy làm theo câu ghi dưới nút: *Seri đã có lô thì lấy lô của seri; phần còn lại máy chia lô theo hạn dùng.*

Ví dụ kho có MAY-01 lô L01 còn 3 cái (hạn gần hơn) và lô L02 còn 20 cái. Bạn xuất 10 cái, ghi một số seri thuộc lô L02. Máy lấy 1 cái lô L02 cho số seri đó; 9 cái còn lại chia theo hạn: 3 cái lô L01, 6 cái lô L02. Phiếu thành hai dòng: L01 3 cái, L02 7 cái.

Hộp **Xác nhận phiếu kho** ghi lô và số seri dưới từng dòng, ví dụ *Lô L02 · HSD 31/12/2027 · 1 seri*, để bạn đối chiếu trước khi đồng ý. Cách máy chia lô, xem bài ô Lô (mục 18).

### Cảnh báo về seri: khi nào bấm tiếp được

Cảnh báo ở **khung vàng** không chặn: đọc, nhìn lại hàng, đúng thì cứ đồng ý. **Khung đỏ** mới là lỗi phải sửa.

| Câu báo | Nghĩa là | Làm gì |
|---|---|---|
| *SN-24001 chưa có trong sổ seri* | Lúc nhập không ai ghi số này, hoặc bạn đọc nhầm số | Số trên hàng đúng thì bấm tiếp |
| *SN-24001 theo sổ seri đang ở Kho B* | Máy ghi số này nằm ở kho khác. Hay gặp khi hàng đã đổi kho bằng phiếu không ghi seri | Hàng đang ở trước mặt bạn, số đúng thì bấm tiếp; máy ghi lại theo phiếu này |
| *SN-24001 theo sổ seri đã ra khỏi kho* | Số này từng xuất đi rồi | Hàng quay về mà lúc nhập không ghi seri thì bấm tiếp; không thì xem lại số |
| *SN-24001 theo sổ seri thuộc lô L02, dòng ghi lô L01* | Lô của dòng khác lô lúc nhập của seri | Xem lô in trên hàng. Lô của dòng sai thì đóng hộp, đổi ô **Lô**; đúng thì bấm tiếp |
| *SN-24001 có ở dòng 1 và dòng 3* | Một số ghi ở hai dòng của phiếu | Đóng hộp, bỏ số ở dòng ghi nhầm |
| *SN-24001 theo sổ seri đang thuộc pháp nhân khác* | Máy ghi hàng của công ty khác | Xem lại ô **Công ty** của phiếu trước khi bấm tiếp |
| *Dòng 1 thực xuất 1 nhưng ghi 2 seri* | Bạn giảm **Thực xuất** nhưng phiếu còn ghi cả 2 số. Bấm tiếp thì máy ghi cả 2 số đã ra khỏi kho | Nên đóng hộp, bỏ số không xuất, lưu phiếu rồi xác nhận lại |

Bạn vừa sửa **Thực xuất** mà có cảnh báo thì lần bấm đầu máy dừng lại, ghi *Phiếu chưa ghi sổ*. Đọc xong bấm **Đồng ý xác nhận** lần nữa mới ghi.

![Hộp xác nhận: giảm Thực xuất còn 1 mà dòng ghi 2 seri, máy dừng lại để bạn đọc cảnh báo](../du-lieu/261222-so-seri/seri-canh-bao-xac-nhan.png)

Hai câu phải sửa mới đi tiếp được:

- *Các lô đã nhận đủ số, không còn phần không lô: ghi seri vào từng lô*: lúc nhận hàng, chuyển số seri sang đúng dòng lô.
- *Dòng 1: số seri thuộc nhiều lô và nhiều hơn số lượng, chọn lô cho dòng này*: phiếu vẫn lưu nháp được; chọn lô ở ô **Lô**, hoặc bỏ bớt seri cho vừa số lượng.

### Tra seri đang ở đâu

1. Vào **Kho ▸ Tồn kho** (hoặc **Kho tổng**), quét hay gõ đúng số seri vào ô tìm, ví dụ *DEMO-IT004*. Cần quyền xem tồn kho.
2. Seri ra đúng một mã thì máy mở luôn chi tiết mã (mục 12) của seri, đầu trang có ô *Seri DEMO-IT004*.
3. Ở khối **Số seri của mã này**, seri đó đứng đầu, có viền. Đọc cột **Đang ở** (*Trong kho* kèm tên kho, hoặc *Đã ra khỏi kho*) và cột **Lần đi gần nhất** (số phiếu, ngày, đối tác).
4. Bấm dòng đó để xem mọi phiếu đã ghi số đó, mới nhất trước. Bấm số phiếu để mở phiếu.

Muốn xem nhiều seri của một mã, ví dụ mọi số đã ra khỏi kho: mở chi tiết mã, gõ mấy ký tự đầu ở ô tìm của khối **Số seri của mã này** và chọn ô **Trạng thái**. Bảng Phiếu kho của mã có ô **Lọc theo số seri** để xem một cái đã đi qua những phiếu nào. Chi tiết xem mục 11 và mục 12.

Máy chỉ biết theo **phiếu có ghi seri**. Hàng xuất đi mà phiếu không ghi seri thì màn vẫn báo *Trong kho*. Muốn tra được thì ghi seri ở cả phiếu nhập lẫn phiếu xuất.

Người chỉ được xem tồn của kho mình giữ thì không thấy số đã ra khỏi kho.

### Hủy phiếu thì seri về đâu?

| Việc | Seri |
|---|---|
| Hủy phiếu xuất | Về *Trong kho*, đúng kho cũ |
| Hủy phiếu chuyển ngăn | Về ngăn cũ |
| Hủy phiếu nhập, hủy lần nhận | Số mới ghi lần đầu ở phiếu đó thành *Chưa nhập*. Khối Số seri ở chi tiết mã không bày sẵn các số này; chọn **Trạng thái: Chưa nhập** để xem |
| Hủy phiếu mà seri đã đi tiếp bằng phiếu sau | Giữ chỗ mới, máy nhắc *SN-24001 đã đi tiếp bằng PX00035, sổ seri giữ chỗ mới* |
| Bấm **Sửa số nhận** | Máy chép seri sang phiếu mới; lô sửa về 0 thì seri của lô đó không chép |

Phiếu đã xác nhận không sửa seri được. Ghi sai số thì hủy phiếu rồi lập lại, xem bài sửa sai (mục 10); phiếu lập lại không chép seri cũ, bạn ghi lại số đúng.

## 20. Kho — Điền đơn vị cho mã chưa có đơn vị

### Vì sao phải điền đơn vị?

Kho chỉ lập phiếu được cho mã đã có **đơn vị tồn**, tức đơn vị Kho đếm hàng. Ví dụ nắp chai NAP-01 đếm theo *Cái*, bột BTP-01 đếm theo *Kg*. Mã chưa có đơn vị thì không xuất được, và nhiều trường hợp không nhận hàng được.

Màn **Kho ▸ Mã chưa có đơn vị** liệt kê các mã đó. Với mỗi mã, máy đọc các lần đã mua (dòng ĐMH, lịch sử mua cũ, sổ Misa) rồi gợi ý một đơn vị kèm lý do. **Màn này không tự ghi.** Bạn xem, sửa nếu cần, tick rồi bấm **Ghi đơn vị**.

Ai thấy màn: người có quyền sửa Sản phẩm, hoặc người có quyền xem Kho. Nút **Ghi đơn vị** cần quyền sửa Sản phẩm; nút **Nhập Excel** cần quyền nhập Sản phẩm. Lần mua theo ĐMH chỉ hiện chi tiết (số đơn, ngày, số lượng) khi ĐMH đó nằm trong phạm vi xem của bạn; ngoài phạm vi thì chỉ được đếm số lần. Tên nhà cung cấp cần thêm quyền xem nhà cung cấp.

![Màn Mã chưa có đơn vị, lọc Kiểu dòng: Một đơn vị. Dòng đầu cho biết còn bao nhiêu mã phải điền; cột Đơn vị chọn đã điền sẵn đơn vị gợi ý](../du-lieu/261224-goi-y-don-vi/don-vi-man-chinh.png)

### Đọc một dòng

| Cột | Nghĩa | Ví dụ |
|---|---|---|
| **Đơn vị gợi ý** | Đơn vị đã dùng khi mua mã này; nhiều đơn vị thì kèm số lần | *Cái*, hoặc *Cái (21 lần) · Bộ (1 lần)* |
| **Lý do** | Căn cứ của gợi ý: mấy lần mua, lần gần nhất ở đâu, ngày nào. Có cảnh báo đóng gói thì hiện chữ màu cam bên dưới | *4 lần mua đều ghi Cái; gần nhất lịch sử mua cũ 05/05/2025*. Có đơn bạn không được xem thì kèm *(trong đó 2 lần ngoài phạm vi xem của bạn)* |
| **Đơn vị chọn** | Đơn vị sẽ ghi khi bạn bấm Ghi đơn vị. Bấm vào ô để chọn hoặc đổi | *Cái* |

Bấm vào một dòng (ngoài ô tick và ô Đơn vị chọn) để mở hộp chi tiết: đủ các cột và bảng **Các lần mua gần nhất** với nguồn, số chứng từ, ngày, đơn vị, số lượng, nhà cung cấp. Bảng chỉ liệt kê các lần bạn được xem; phần còn lại ghi một câu bên dưới, ví dụ *2 lần mua khác ngoài phạm vi xem của bạn.* Gợi ý vẫn tính đủ mọi lần mua.

![Hộp chi tiết mã CAN0023: hai lần mua, một lần ghi Bộ, một lần ghi Cái. Tên nhà cung cấp đã che trong ảnh](../du-lieu/261224-goi-y-don-vi/don-vi-popup-dong.png)

### Bốn kiểu dòng

Ô **Kiểu dòng** lọc theo bốn kiểu này.

| Kiểu dòng | Máy làm gì | Bạn làm gì |
|---|---|---|
| **Một đơn vị** | Mọi lần mua cùng một đơn vị: điền sẵn đơn vị đó vào ô Đơn vị chọn | Xem nhanh, tick rồi ghi. Dùng **Chọn nhanh các mã một đơn vị** cho nhiều mã một lúc |
| **Nhiều đơn vị** | Các lần mua ghi khác nhau: không chọn sẵn, chỉ liệt kê | Hỏi Kho đếm theo gì rồi tự chọn. Ví dụ CAN0005 mua 21 lần theo Cái, 1 lần theo Bộ: thường chọn Cái |
| **Có cảnh báo đóng gói** | Đơn vị đã mua có thể là đơn vị đóng gói (Chai, Hộp, Bịch, Thùng): không chọn sẵn, hiện cảnh báo | Kiểm lại Kho đếm theo gì. Ví dụ mua theo Bịch nhưng Kho đếm theo Kg thì chọn Kg |
| **Chưa mua lần nào** | Không có căn cứ, ghi *Chưa mua lần nào trên hệ thống* | Tự chọn nếu biết, hoặc để sau |

![Lọc Kiểu dòng: Nhiều đơn vị. Ô Đơn vị chọn để trống; dòng BTPM0126 có cảnh báo Bịch là đơn vị đóng gói](../du-lieu/261224-goi-y-don-vi/don-vi-nhieu-don-vi.png)

### Chọn đơn vị và ghi

1. Bấm ô **Đơn vị chọn** của dòng. Các đơn vị đã mua đứng đầu danh sách, sau đó là cả danh mục đơn vị; gõ vào ô **Tìm đơn vị** để lọc. Chọn xong, dòng tự được tick.
2. Muốn điền một đơn vị cho nhiều dòng: tick các dòng, chọn đơn vị ở ô **Điền cho các dòng đã tick**, bấm **Áp dụng**. Dòng bạn đã tự chọn đơn vị thì giữ nguyên.
3. Muốn lấy hết các mã một đơn vị theo bộ lọc, ở mọi trang: bấm **Chọn nhanh các mã một đơn vị**. Mỗi lần lấy tối đa 500 mã; máy báo *Đã chọn 500 trong 2.664 mã một đơn vị*.
4. Bấm **Ghi đơn vị**, đọc hộp xác nhận rồi bấm **Ghi**. Còn dòng đã tick mà chưa chọn đơn vị thì máy báo, chưa ghi gì.

![Ô Đơn vị chọn của CAN0005: Cái và Bộ (hai đơn vị đã mua) đứng đầu, dưới là danh mục đơn vị](../du-lieu/261224-goi-y-don-vi/don-vi-o-chon.png)

![Đã chọn Cái cho CAN0005, dòng tự được tick; thanh trên ghi Đã chọn 1 mã và nút Ghi đơn vị sáng lên](../du-lieu/261224-goi-y-don-vi/don-vi-tick-va-ghi.png)

Ghi xong, máy báo một câu như *Đã ghi đơn vị cho 3 mã. 2 lần nhận đang chờ đã sang sổ kho.* Còn lần nhận chưa sang sổ được thì câu có thêm *1 lần nhận còn chờ:* kèm lý do và khung báo chuyển màu vàng: xử lý theo lý do đó rồi lần nhận sẽ sang sổ. Máy cũng liệt kê các mã bỏ qua kèm lý do (ví dụ mã vừa được người khác điền). Mã đã ghi rời khỏi danh sách, dòng đếm ở đầu màn giảm theo.

**Lưu ý:** sau khi ghi, mã nào đã có tồn kho thì không đổi đơn vị được nữa. Mã đang có lần nhận chờ thì máy ghi sổ kho ngay lúc đó, nên hãy chắc đơn vị trước khi bấm. Chưa chắc thì để dòng đó lại, hỏi Kho trước.

### Nhận hàng khi mã chưa có đơn vị

Lúc nhận hàng theo ĐMH, máy tự điền đơn vị tồn **chỉ khi** màn này cũng điền sẵn được: mọi lần mua ghi cùng một đơn vị và không có cảnh báo. Ví dụ NAP-01 mua 5 lần đều ghi *Cái* thì nhận hàng xong mã có luôn đơn vị *Cái*.

Các trường hợp còn lại máy báo và chờ người chọn:

- Đơn vị mua là đơn vị đóng gói: Thùng, Bao, Kiện, Chai, Hộp, Gói, Lon, Can... Ví dụ mua 10 *Hộp* nhưng Kho có thể đếm theo *Cái*.
- Các lần mua ghi nhiều đơn vị khác nhau, ví dụ khi thì *Cái*, khi thì *Bộ*.
- Mã nhà cung cấp có khai quy cách, ví dụ 1 Cái = 12 đơn vị tồn.

Muốn khỏi vướng lúc hàng về thì chọn đơn vị cho các mã sắp nhận trước ở màn này. Đã vướng rồi thì xem bảng lỗi ở bài nhận hàng (mục 2).

Nếu Thu mua đã gõ số nhận trên đơn từ trước thì bấm **Ghi đơn vị** xong, máy **tự** ghi phần đang chờ của mã đó vào sổ kho. Phần nào còn vướng thì vẫn chờ, ví dụ đơn ghi Chai mà bạn chọn Cái, máy chưa biết một Chai là mấy Cái. Mở màn Nhận hàng của đơn, đọc lý do ở mục **Phần chờ ghi sang bên kia** rồi làm theo dòng tương ứng trong bảng lỗi đó. Đơn vị bạn vừa chọn vẫn được giữ.

### Làm bằng Excel

1. Bấm **Xuất Excel**: tệp có đúng các mã theo bộ lọc đang chọn, cột **Đơn vị chọn** đã điền sẵn đơn vị gợi ý của dòng một đơn vị.
2. Sửa hoặc điền cột **Đơn vị chọn** trong Excel. Máy chỉ đọc hai cột **Mã** và **Đơn vị chọn**; tên đơn vị phải có trong danh mục.
3. Bấm **Nhập Excel**, kéo thả tệp. Máy đọc tệp và hiện bảng xem trước, **chưa ghi gì**.
4. Xem cột **Trạng thái**: *Sẵn sàng*, *Mã đã có đơn vị*, *Không tìm thấy mã*, *Đơn vị chưa có trong danh mục, thêm ở màn Đơn vị trước*, *Chưa điền đơn vị, bỏ qua*. Bấm **Ghi đơn vị (N mã)** để ghi các dòng Sẵn sàng.

## 21. Kho — Hỏi tồn, số seri và lập phiếu Nháp bằng Trợ lý AI

### Trợ lý làm được gì cho Kho

Trợ lý AI đọc số tồn, số seri, lô của Kho theo đúng quyền và phạm vi kho của bạn. Trợ lý cũng soạn sẵn phiếu kho để bạn đỡ gõ. **Trợ lý không tự ghi gì vào sổ kho.** Mọi việc làm đổi dữ liệu đều hiện một **thẻ** trong khung chat, chỉ khi bạn bấm nút trên thẻ thì hệ thống mới làm.

| Việc | Câu hỏi mẫu | Trợ lý làm gì |
|---|---|---|
| **Tra số seri** | "seri DEMO-IT004 đang ở đâu?" · "máy số IT010 xuất cho ai?" | Trả lời ngay: mã nào, đang ở kho nào, lô nào, từng lần vào ra |
| **Tồn và lô của một mã** | "HH00005 còn bao nhiêu, lô nào gần hết hạn?" · "tháng này HH00005 nhập xuất phiếu nào?" | Trả lời ngay: tồn từng kho, các lô xếp hạn gần trước, các phiếu vào ra |
| **Tồn nhiều mã** | "mã nào đang thiếu so với mức tối thiểu?" · "kho NM1 còn bao nhiêu SP001?" | Trả lời ngay theo màn Tồn kho |
| **Xuất Excel báo cáo Kho** | "Xuất Excel tồn kho Dego Cần Thơ" · "Xuất Excel lô sắp hết hạn trong 30 ngày" | Tạo tệp rồi hiện nút **Tải báo cáo** dưới câu trả lời |
| **Soạn phiếu kho Nháp** | "lập phiếu xuất 3 chai HH00005 ở kho NM1 để tặng khách" | Hiện thẻ **Lập phiếu nháp**. Bấm nút thì phiếu ở trạng thái Nháp, tồn chưa đổi |
| **Xác nhận phiếu Nháp vào sổ** | "xác nhận giúp phiếu điều chỉnh DC00045" | Hiện thẻ **Xác nhận vào sổ** kèm tồn trước, tồn sau. Bấm nút thì phiếu vào sổ, tồn đổi |
| **Duyệt phiếu kho** | "tôi có phiếu kho nào chờ duyệt?" · "duyệt phiếu PX00123" | Liệt kê phiếu chờ bạn duyệt; hiện thẻ đề xuất duyệt hoặc từ chối |

Trợ lý **không** sửa phiếu, không hủy phiếu, không sửa Thực xuất: các việc đó làm trên màn phiếu (bài sửa sai (mục 10)). Trợ lý không tự cộng trừ số tồn, chỉ đọc đúng số hệ thống tính, và không hứa ngày hàng về.

Mở Trợ lý: bấm **bong bóng trợ lý AI** ở góc dưới bên phải màn hình. Bạn chỉ thấy việc mình có quyền: không có quyền xem tồn kho thì Trợ lý báo *không có quyền*; không có quyền lập phiếu kho thì không soạn được phiếu.

### Hỏi số seri đang ở đâu

Gõ hoặc dán số seri vào câu hỏi, ví dụ *seri DEMO-IT004 đang ở đâu?*

- **Đúng một số:** Trợ lý nói mã hàng, kho và ngăn đang chứa, lô, và các lần vào ra (mới nhất trước), kèm link mở trang chi tiết mã đã lọc sẵn số seri đó.
- **Seri đã ra khỏi kho:** Trợ lý nói đã xuất và nêu phiếu gần nhất (số phiếu, ngày, đối tác), không nói *không ở kho nào*.
- **Gõ thiếu:** Trợ lý liệt kê các số bắt đầu bằng chuỗi đó rồi hỏi bạn số nào.
- Phiếu thuộc kho ngoài phạm vi của bạn thì Trợ lý chỉ nói số phiếu, ngày, loại phiếu.

![Trợ lý trả lời seri DEMO-IT004: đang ở Kho Lab Dego, thuộc mã HH00005, phiếu nhập gần nhất PN00069](../du-lieu/261224-tro-ly-kho/tro-ly-tra-seri.png)

Muốn tự xem trên màn: bài số seri (mục 19).

### Hỏi tồn và lô của một mã

Ví dụ *HH00005 còn bao nhiêu, lô nào gần hết hạn?* hoặc *kho NM1 tháng 12 HH00005 nhập xuất phiếu nào?*

- Trợ lý trả tồn theo từng kho (dùng được, lỗi, chờ kiểm, giữ hộ), các lô xếp theo hạn dùng gần trước, và các phiếu vào ra mới nhất trước. Nhiều phiếu thì Trợ lý đọc tiếp khi bạn hỏi thêm.
- Giá vốn và giá trị tồn chỉ hiện khi bạn có quyền xem tiền kho; không có quyền thì Trợ lý nói vậy, không đoán số.
- Gõ sai mã thì Trợ lý gợi ý vài mã gần giống để bạn chọn.

![Trợ lý trả lời tồn HH00005 theo từng kho và lô DEMO-AI01 kèm hạn dùng. Giá trị tồn đã che trong ảnh](../du-lieu/261224-tro-ly-kho/tro-ly-tra-ton.png)

Cùng số đó trên màn: chi tiết một mã (mục 12).

### Nhờ xuất Excel báo cáo Kho

Nhờ Trợ lý xuất thì được tệp giống hệt tệp bấm **Xuất Excel** ở màn **Kho ▸ Báo cáo kho** với cùng bộ lọc. Hiện có năm báo cáo:

| Câu mẫu | Báo cáo trong tệp |
|---|---|
| *Xuất Excel tồn kho Dego Cần Thơ* | KB03 Xuất nhập tồn theo kỳ |
| *Xuất Excel nhập xuất tồn nhóm Nguyên liệu* | KB03, chỉ các mã thuộc phân loại hàng đó |
| *Xuất Excel lô sắp hết hạn trong 30 ngày* | KB05 Tồn theo lô và hạn dùng |
| *Xuất Excel lô DEMO-T22* | KB05, chỉ lô đó |
| *Xuất Excel hàng cần đặt thêm* | KB06 Cần đặt thêm |
| *Xuất Excel tồn ở nơi gia công* | KB08 Tồn tại nơi gia công |
| *Xuất Excel giá trị tồn theo kho* | KB16 Giá trị tồn theo kho |

Nói thêm kho, công ty, mã hàng, thương hiệu hay phân loại hàng thì tệp lọc theo đó; số lô chỉ lọc được ở KB05. Báo cáo nào không có ô lọc bạn nói thì Trợ lý cho biết đã bỏ qua.

- **Không nói kỳ** thì KB03 lấy từ đầu tháng tới hôm nay. Ví dụ hỏi ngày 25/12 thì tệp tính từ 01/12 đến 25/12, cột cuối kỳ là số tồn hiện tại.
- **Tên trùng** (nhiều kho cùng tên, tên hàng khớp nhiều mã, hay chữ bạn gõ khớp nhiều phân loại hàng): Trợ lý hỏi lại, chưa tạo tệp. Trả lời đúng mã hoặc đúng tên phân loại là được.
- **Quyền:** cần quyền xuất báo cáo kho. KB16 cần thêm quyền xem giá trị kho; bốn báo cáo kia vẫn xuất được nhưng tệp không có cột tiền.
- **Tệp của riêng bạn:** chỉ người hỏi tải được. Gửi link cho người khác thì họ không mở được, hãy gửi chính tệp đã tải.
- **Quá nhiều dòng** thì Trợ lý báo lọc hẹp lại, không đưa tệp thiếu dòng. Nói thêm kho, mã hoặc khoảng ngày ngắn hơn.

Báo cáo khác thì mở màn Báo cáo kho rồi bấm Xuất Excel, xem bài Báo cáo kho (mục 13).

### Nhờ soạn phiếu kho Nháp

Trợ lý soạn được bốn loại phiếu: **nhập khác**, **xuất**, **chuyển kho**, **điều chỉnh theo kiểm kê**. Câu mẫu:

- *lập phiếu xuất 3 chai HH00005 ở kho NM1 để tặng khách*
- *chuyển 10 thùng TP0001 từ kho NM1 sang kho Cần Thơ* (nói theo thùng, máy tự quy đổi ra đơn vị kho theo quy cách)
- *kiểm kê kho NM1, mã HH00005 đếm được 18* (máy tự tính số chênh so với sổ)
- *nhập khác 50 chai HH00005 vào kho NM1, lô L2412, hạn 31/12/2027*

Phiếu nhập, phiếu xuất mà bạn không nói loại cụ thể thì Trợ lý lấy loại chung *Nhập khác* / *Xuất khác* và ghi trên thẻ. Công ty của phiếu lấy theo kho; kho chưa gắn công ty thì phiếu xuất, chuyển, kiểm kê lấy công ty đang có tồn mã đó ở kho, còn phiếu nhập thì Trợ lý luôn hỏi. Phiếu xuất, chuyển, kiểm kê mà bạn nói một công ty không có tồn mã đó ở kho thì Trợ lý lấy công ty đang có tồn và ghi rõ trên thẻ, ví dụ *Công ty: lấy công ty đang có tồn ở kho Dego Cần Thơ (DEGO); bạn nói IDA nhưng công ty đó không có tồn mã này ở kho.* Dòng Công ty trên thẻ luôn ghi nguồn: *(người dùng nói)*, *(công ty quản kho)* hoặc *(lấy theo tồn ở kho)*. Còn thiếu thông tin (kho, công ty, mã hàng...) thì Trợ lý trả lời *Chưa lập được đề xuất, chưa có phiếu nào*, nêu điều cần bổ sung, kèm dòng *Đã ghi nhận* liệt kê những gì bạn đã nói: chỉ cần trả lời phần còn thiếu. Hàng nhà cung cấp giao theo đơn mua hàng thì nhận ở màn nhận hàng, không dùng phiếu nhập khác.

Trợ lý hiện thẻ **Lập phiếu nháp** gồm:

- Tóm tắt: loại phiếu, công ty (kèm nguồn: *người dùng nói*, *công ty quản kho* hay *lấy theo tồn ở kho*), kho, loại nhập xuất, ngày, từng dòng hàng.
- **Cảnh báo của phiếu** (chữ màu cảnh báo), ví dụ mã đã ngừng kinh doanh, lô đã hết hạn. Cảnh báo không chặn nút, nhưng bạn nên đọc.
- Dòng chữ nhỏ ghi điều máy tự hiểu, ví dụ *Ngày phiếu: hôm nay*, công ty lấy theo công ty đang có tồn ở kho, hay *người lập không tự xác nhận được phiếu này*.

Khi có thẻ, Trợ lý chỉ nói *Đây là đề xuất phiếu …, CHƯA có phiếu nào* và nhắc bấm nút. Thẻ ghi rõ *Phiếu chưa được lập*. Bấm **Lập phiếu nháp** thì hệ thống tạo phiếu ở trạng thái **Nháp**, tồn chưa đổi, thẻ thu lại thành một thanh có dấu tích, dòng *Đã lập phiếu kho … ở trạng thái Nháp, tồn chưa đổi* và nút **Mở phiếu**. Bấm **Bỏ qua** nếu không lập.

![Thẻ Lập phiếu nháp của một phiếu nhập khác: tóm tắt, dòng giữ số lô người dùng nói (lô mới), công ty lấy theo công ty quản kho, dòng Ngày phiếu: hôm nay. Phiếu chưa được lập](../du-lieu/261224-tro-ly-kho/tro-ly-the-lap-phieu.png)

![Sau khi bấm Lập phiếu nháp: thẻ thay bằng dòng Đã lập phiếu kho PX00083 ở trạng thái Nháp, tồn chưa đổi và nút Mở phiếu](../du-lieu/261224-tro-ly-kho/tro-ly-the-da-lap.png)

**Lưu ý:**

- Mỗi thẻ chỉ lập được **một** phiếu: bấm lại, kể cả ở tab khác, thì thẻ hiện phiếu đã lập, không lập thêm. Mất mạng lúc bấm thì thẻ báo *Mất kết nối tới máy chủ*: kiểm tra mạng rồi bấm lại.
- Thẻ có hạn 15 phút. Quá hạn, hoặc kho, mã đã đổi từ lúc soạn, thì thẻ báo lỗi: hỏi lại Trợ lý để có thẻ mới.
- Phiếu Nháp chưa nhập, chưa xuất gì. Muốn hàng vào sổ thì phải **xác nhận** phiếu (mục dưới, hoặc bấm Xác nhận trên màn phiếu: bài xác nhận (mục 6)).

### Bấm Xác nhận vào sổ qua Trợ lý

Người có quyền xác nhận phiếu kho (cùng quyền với nút Xác nhận trên màn phiếu) nhờ được Trợ lý, ví dụ *xác nhận giúp phiếu điều chỉnh DC00045* hoặc *xác nhận phiếu xuất vừa lập*.

Trợ lý chạy bước xem trước như nút Xác nhận trên web rồi hiện thẻ **Xác nhận vào sổ**:

- Tóm tắt phiếu; tổng tiền chỉ khi bạn được xem tiền kho.
- Bảng **Tồn trước**, **Thay đổi**, **Tồn sau** của từng dòng theo kho.
- **Cảnh báo trước khi xác nhận** nằm ngay trên nút, ví dụ xuất quá tồn, lô sắp hết hạn. Đọc hết rồi mới bấm.

Thẻ ghi *Phiếu chưa vào sổ, tồn chưa đổi. Chỉ ghi khi bạn bấm Xác nhận vào sổ.* Bấm **Xác nhận vào sổ** thì phiếu có số chính thức và tồn đổi; thẻ hiện *Đã xác nhận phiếu kho … vào sổ* và link **Mở phiếu**.

![Thẻ Xác nhận vào sổ của phiếu PN00081: Tồn trước 7, Thay đổi +1, Tồn sau 8, cảnh báo nằm ngay trên nút. Tên người lập và giá đã che](../du-lieu/261224-tro-ly-kho/tro-ly-the-xac-nhan.png)

- Phiếu có lỗi chặn (ví dụ thiếu tồn không cho xuất) thì Trợ lý nêu lỗi, không hiện nút: người lập sửa trên màn phiếu.
- Người lập phiếu điều chỉnh, phiếu xuất hủy, phiếu chuyển vào kho Chờ hủy **không tự xác nhận** được phiếu của mình: Trợ lý báo câu đó, nhờ người khác xác nhận.
- Phiếu, tồn hay cảnh báo đổi từ lúc hiện thẻ thì bấm sẽ báo *phiếu vẫn Nháp*: hỏi lại Trợ lý để có thẻ mới.
- Một số phiếu trùng ở hai công ty thì Trợ lý hỏi bạn phiếu nào.

### Duyệt phiếu kho qua Trợ lý

Hỏi *tôi có phiếu kho nào chờ duyệt?* để xem danh sách. Muốn duyệt thì nói *duyệt phiếu PX00123*; từ chối thì nói kèm lý do, ví dụ *từ chối phiếu DC00045 vì đếm sai kho*. Trợ lý hiện thẻ đề xuất; bấm **Xác nhận duyệt** hoặc **Xác nhận từ chối**, hay **Bỏ qua**.

![Thẻ đề xuất duyệt phiếu PN00069 (chặng 2): chỉ ghi khi bấm Xác nhận duyệt. Tên người đã che](../du-lieu/261224-tro-ly-kho/tro-ly-the-duyet.png)

**Duyệt khác xác nhận.** Xác nhận là ghi phiếu vào sổ, tồn đổi. Duyệt là ý kiến của người duyệt *sau khi* phiếu đã vào sổ: duyệt hay từ chối đều **không đổi tồn**. Phiếu bị từ chối vẫn nằm trong sổ tới khi người lập hủy hoặc lập phiếu điều chỉnh. Phiếu nhận hàng của một chuyến chuyển kho dùng phiên duyệt của phiếu gửi: Trợ lý tự đổi sang phiếu gửi và nói rõ.

### Tải lại trang, thẻ vẫn còn

Lỡ tải lại trang (F5), đóng trình duyệt rồi mở lại, hay mở hội thoại ở máy khác thì thẻ của câu trả lời **cuối cùng** vẫn hiện lại. Thẻ cho biết đề xuất đang thế nào:

- **Chưa bấm, còn trong 15 phút:** thẻ như cũ, bấm được.
- **Đã bấm rồi:** nút không sáng lại. Thẻ báo việc đã làm, ví dụ *đã lập phiếu PX00090 trước đó*, kèm nút **Mở phiếu**; phiếu đó bị hủy sau này thì thẻ nói thêm *phiếu nay đã hủy*.
- **Quá 15 phút, hoặc phiếu đã đổi từ lúc đề xuất:** thẻ chỉ còn phần tóm tắt và một câu giải thích, không còn nút làm. Nhắn Trợ lý để có thẻ mới.
- Đã bấm **Bỏ qua** thì thẻ không hiện lại. Nút **Tải báo cáo** (Trợ lý xuất Word, Excel) vẫn còn.

Hỏi thêm một câu khác thì thẻ cũ không còn, vì thẻ chỉ đi với câu trả lời cuối cùng. Các nút mở biểu mẫu điền sẵn (*Tạo yêu cầu báo giá*, *Tạo yêu cầu mua hàng*, *Tạo đơn nghỉ phép*, *Tạo đề nghị thanh toán*) **chưa** giữ được sau khi tải lại trang: nhắn Trợ lý soạn lại.

### Dùng qua ChatGPT, Claude (cổng MCP)

Nếu bạn nối ChatGPT hay Claude với ERP bằng khóa riêng, các việc trên dùng được khi quản trị đã bật nhóm **Kho** (tra seri, chi tiết một mã) và **Kho ghi** (lập phiếu Nháp, xác nhận) ở **Kho skill AI › Cấu hình**. Hai nhóm này **tắt sẵn**. Ở ứng dụng ngoài không có nút bấm: AI đưa bản xem trước, bạn trả lời đồng ý rõ ràng thì mới tạo phiếu Nháp hay xác nhận. Khóa chỉ đọc không lập, không xác nhận được phiếu.

**Ghi lần nhận hàng theo ĐMH:** gửi ảnh phiếu giao hàng của nhà cung cấp cho ChatGPT hay Claude, AI đề xuất chia vào đơn nào, bạn đồng ý thì mới ghi. Cần quyền sửa đơn mua hàng và quản trị bật nhóm **Ghi nhận hàng vào đơn mua hàng theo phiếu xuất kho NCC** (cũng tắt sẵn). Trợ lý trên web chỉ đề xuất, chưa có nút ghi.

Kho đã bật sổ mà phần sang sổ kho chưa ghi được thì AI báo đủ hai nửa: lần nhận **đã ghi** ở ĐMH; phần sổ kho **chưa ghi**, kèm lý do, việc phải làm và đường dẫn màn Nhận hàng của đơn. Lúc đó làm theo lý do, **đừng ghi lại lần nhận**: đơn đã nhận 10, ghi lại là thành 20.

### Gặp câu này thì làm gì

| Trợ lý nói | Nghĩa là | Làm gì |
|---|---|---|
| *không có quyền* xem tồn kho | Tài khoản chưa có quyền xem Kho | Nhờ quản trị cấp quyền |
| Danh sách rỗng, *chưa được giao kho* | Bạn chỉ được xem kho của mình mà chưa được giao kho nào | Nhờ quản lý kho giao kho cho bạn, không phải hết hàng |
| Mã chưa có đơn vị tồn | Mã chưa có đơn vị Kho đếm | Điền đơn vị trước: bài điền đơn vị (mục 20) |
| Đơn vị giao dịch chưa có quy cách | Bạn nói theo thùng mà mã chưa khai 1 thùng bằng bao nhiêu | Nói số theo đơn vị kho, hoặc khai quy cách ở dòng phiếu trên web |
| *Đã ghi lần nhận ở ĐMH …, nhưng phần sang sổ kho CHƯA ghi …* | Số nhận trên đơn đã lưu, tồn kho chưa tăng | **Không ghi lại lần nhận.** Mã chưa có đơn vị: chọn ở **Kho ▸ Mã chưa có đơn vị**, máy tự sang sổ (bài điền đơn vị (mục 20)). Thiếu quy cách của nhà cung cấp đó: mở màn Nhận hàng của đơn, bấm **Chọn quy cách** ở dòng chờ (bài nhận hàng (mục 2)) |
| Thẻ báo lỗi khi bấm | Thẻ quá 15 phút, hoặc phiếu, tồn đã đổi | Hỏi lại Trợ lý để có thẻ mới |
| Quá số dòng, quá số seri qua AI | Phiếu lớn quá giới hạn của Trợ lý | Lập phiếu trên màn web (bài lập phiếu (mục 4)) |

## 22. Kho — Màn Lô hàng và trang một lô

*Tóm tắt:* Mỗi lô một dòng: bốn ô số, lọc theo kho, hạn dùng, tình trạng; trang một lô: đang ở đâu, số seri, phiếu kho; xuất Excel qua KB05

### Màn Lô hàng dùng để làm gì?

Vào **Kho ▸ Lô hàng**. Mỗi lô một dòng, dù nằm ở mấy kho. Màn này trả lời nhanh: kho này có bao nhiêu lô, lô nào sắp hết hạn, lô L01 đang nằm ở đâu. Ai xem được tồn kho thì mở được; thủ kho chỉ thấy lô ở kho mình. Màn không hiện tiền.

### Bốn ô số đầu màn

Bấm một ô để bảng chỉ còn các lô thuộc ô đó, bấm lại để bỏ. Số ở ô đổi theo các ô lọc đang chọn, trừ ô **Tình trạng** và tick **Gồm lô đã hết hàng**.

| Ô | Đếm gì |
|---|---|
| **Lô còn hàng** | Lô còn tồn. Hàng ở ngăn Chờ hủy và Giữ hộ không tính vào tồn của lô |
| **Sắp hết hạn (30 ngày)** | Còn hàng, hạn dùng còn từ 0 tới 30 ngày |
| **Đã hết hạn** | Còn hàng mà hạn dùng đã qua |
| **Không dùng được** | Còn hàng nhưng lô đã bỏ chọn **Dùng được**, ví dụ Lab trả về |

### Tìm và lọc

- Ô tìm nhận số lô, mã hàng, tên hàng.
- **Kho**, **Công ty**, **Nơi làm ra**, **Tình trạng**. Chọn một kho thì gồm mọi ngăn của kho đó và cột **Tồn** chỉ tính kho đó.
- Hai ô ngày: **Hạn dùng từ… đến…** và **Ngày sản xuất từ… đến…**.
- Tick **Gồm lô đã hết hàng** để thấy cả lô không còn tồn.
- Bấm tên cột **Số lô**, **Mã hàng**, **Ngày sản xuất**, **Hạn dùng**, **Tồn** để sắp xếp. Mặc định lô có hạn dùng gần nhất ở trên, lô chưa ghi hạn ở cuối.

Cột **Đang ở** ghi tên kho; lô nằm ở nhiều kho thì ghi *2 kho*, rê chuột để thấy từng kho có bao nhiêu.

![Màn Lô hàng lọc mã LHDEMO01: bốn ô số ở trên, mỗi lô một dòng, lô hết hạn chữ đỏ, sắp hết hạn chữ cam, lô ở nhiều kho ghi 2 kho](../du-lieu/261229-lo-hang/lo-danh-sach.png)

### Muốn biết gì thì làm thế nào

| Muốn biết | Làm gì |
|---|---|
| Kho Nhà máy A có bao nhiêu lô | Chọn kho đó ở ô **Kho**, đọc ô số **Lô còn hàng** |
| Lô nào ở kho đó hết hạn trong 30 ngày tới | Giữ kho đang chọn, bấm ô **Sắp hết hạn (30 ngày)** |
| Mã NAP-01 có bao nhiêu lô | Gõ *NAP-01* vào ô tìm; hoặc mở Chi tiết một mã (mục 12), thẻ **Các lô của mã này** ghi sẵn, ví dụ *2 lô còn hàng* |
| Lô L01 đang nằm ở đâu | Gõ *L01* vào ô tìm, bấm dòng của lô, đọc thẻ **Đang ở đâu** |

### Trang một lô

Bấm một dòng ở màn Lô hàng, hoặc ở thẻ Các lô của mã này trong Chi tiết một mã (mục 12). Trang có các thẻ:

| Thẻ | Có gì |
|---|---|
| **Thông tin lô** | Số lô, mã hàng, nơi làm ra, ngày sản xuất, hạn dùng, số CAS, dùng được, ghi chú Lab, ghi chú |
| **Đang ở đâu** | Từng kho, ngăn, tình trạng hàng, thương hiệu, công ty và số tồn; dòng Tổng ở cuối. Dòng ngăn Chờ hủy, Giữ hộ ghi *không tính vào tồn*, không cộng vào Tổng |
| **Số seri của lô** | Chỉ hiện khi lô có số seri; bấm một dòng để xem lịch sử của số đó |
| **Phiếu kho của lô** | Các phiếu đã nhập, xuất lô này, mới nhất ở trên, kèm **Tồn sau của lô**. Chuyển giữa hai kho thì phiếu hiện hai dòng. Lọc được theo ngày phiếu. Phiếu ở ngăn Chờ hủy, Giữ hộ cũng ghi *không tính vào tồn* và không làm đổi Tồn sau, nên dòng mới nhất bằng Tổng ở thẻ trên |
| **Lịch sử thao tác** | Ai sửa gì ở lô, lúc nào |

![Trang lô LHD-CO-HUY: thẻ Đang ở đâu có 45 ở ngăn Dùng được và 5 ở ngăn Chờ hủy ghi không tính vào tồn, dòng Tổng 45](../du-lieu/261229-lo-hang/lo-trang-mot-lo.png)

Người có quyền sửa tồn kho thấy nút **Sửa** ở đầu trang, mở hộp Chi tiết lô; các ô trong hộp xem bài ô Lô (mục 18).

### Xuất Excel

Bấm **Xem và xuất ở KB05** để mở báo cáo KB05 với cùng kho, công ty, mã hàng và chữ đang tìm, rồi xuất Excel ở đó. Các ô lọc khác (nơi làm ra, tình trạng, hai ô ngày) không mang sang. KB05 tính cả hàng ở ngăn Chờ hủy và Giữ hộ nên số có thể lớn hơn màn Lô hàng.
