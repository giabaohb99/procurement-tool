"""duoc-CR-819: KHÓA HỢP ĐỒNG của đường `GET /api/legal-documents/expiring` (P3) — màn Hạn giấy tờ của phần Kho / Hợp đồng
đọc đường này, nên TÊN đường, tham số, phong bì và bộ khóa của từng dòng không được đổi mà không báo.

Anh Được cam kết giữ (14/12/2026): đổi tên đường hay kiểu dữ liệu trả về là phá màn của người khác. Bài này ghim hình dạng bằng
danh sách khóa đầy đủ; thêm khóa MỚI thì sửa bài kèm lý do (thêm khóa không phá người đọc cũ nhưng phải có chủ ý), bỏ / đổi tên /
đổi kiểu khóa cũ là phá hợp đồng.
Hạn của HỢP ĐỒNG GIA CÔNG (điều khoản hợp đồng) sẽ lấy từ phân hệ Hợp đồng, KHÔNG từ đường này; nhưng giấy tờ loại *Hợp đồng với nơi
gia công* (`LegalDocType.PROCESSOR_CONTRACT`) trong hồ sơ pháp lý vẫn do phần pháp lý quản và vẫn nằm trong đường này, không đổi.
"""
from datetime import date, timedelta

from app.core import legal_codes as lc
from app.core.route_iter import api_routes
from app.main import app
from san_pham_p3_factory_cr812 import add_doc, add_name, add_record, client_as, fk_db, legal_client  # noqa: F401

REAL = date.today()

ENVELOPE_KEYS = {"success", "message", "data"}
DATA_KEYS = {"total", "page", "size", "within_days", "items"}
ITEM_KEYS = {
    "id", "legal_record_id", "record_no", "record_biz_status", "legal_name_id", "legal_name", "legal_name_code",
    "doc_type", "doc_type_label", "doc_no", "valid_from", "valid_to", "is_renewing", "renewal_note",
    "state", "state_label", "days_left", "affected_products",
}
# duoc-CR-915 THÊM ba bộ lọc tùy chọn (nơi gia công, thương hiệu, chữ tìm); sáu tham số cũ và mọi khóa trả về giữ nguyên.
# duoc-CR-917 THÊM hai tham số tùy chọn: bỏ một loại giấy, và xin kèm số đếm (chỉ khi xin thì thân trả mới có thêm khóa `counts`).
QUERY_PARAMS = {"within_days", "state", "doc_type", "only_in_business", "page", "size", "processor_id", "brand_id", "q",
                "exclude_doc_type", "with_counts"}


def test_route_path_and_query_params_are_pinned():
    route = next(r for r in api_routes(app) if r.path == "/api/legal-documents/expiring")
    assert route.methods == {"GET"}
    assert {p.name for p in route.dependant.query_params} == QUERY_PARAMS


def test_envelope_data_and_item_keys_are_pinned(fk_db, world, client_as):  # noqa: F811
    c = legal_client(world, client_as)
    n = add_name(fk_db)
    rec = add_record(fk_db, n.id, 1)
    add_doc(fk_db, rec.id, int(lc.LegalDocType.PROCESSOR_CONTRACT), valid_to=REAL + timedelta(days=10), doc_no="HDGC")
    res = c.get("/api/legal-documents/expiring")
    assert res.status_code == 200
    body = res.json()
    assert set(body) == ENVELOPE_KEYS and body["success"] is True
    assert set(body["data"]) == DATA_KEYS
    item = body["data"]["items"][0]
    assert set(item) == ITEM_KEYS
    # kiểu từng khóa: người đọc cũ dựa vào đây
    assert isinstance(item["id"], int) and isinstance(item["legal_record_id"], int) and isinstance(item["legal_name_id"], int)
    assert isinstance(item["doc_type"], int) and isinstance(item["state"], int) and isinstance(item["affected_products"], int)
    assert isinstance(item["days_left"], int) and isinstance(item["is_renewing"], bool)
    assert isinstance(item["valid_to"], str) and isinstance(item["doc_type_label"], str) and isinstance(item["state_label"], str)
    assert isinstance(body["data"]["total"], int) and isinstance(body["data"]["within_days"], int)


def test_processor_contract_document_type_stays_in_the_list(fk_db, world, client_as):  # noqa: F811
    """Giấy loại *Hợp đồng với nơi gia công* vẫn do phần pháp lý quản: còn hiện trong danh sách và lọc `doc_type` theo nó được."""
    c = legal_client(world, client_as)
    n = add_name(fk_db)
    rec = add_record(fk_db, n.id, 1)
    add_doc(fk_db, rec.id, int(lc.LegalDocType.PROCESSOR_CONTRACT), valid_to=REAL + timedelta(days=10), doc_no="HDGC")
    add_doc(fk_db, rec.id, 2, valid_to=REAL + timedelta(days=11), doc_no="KHAC")             # loại khác, để thử lọc theo doc_type
    only = c.get("/api/legal-documents/expiring", params={"doc_type": int(lc.LegalDocType.PROCESSOR_CONTRACT)}).json()["data"]["items"]
    assert [i["doc_no"] for i in only] == ["HDGC"]
    assert only[0]["doc_type"] == 7 and only[0]["doc_type_label"] == "Hợp đồng với nơi gia công"
