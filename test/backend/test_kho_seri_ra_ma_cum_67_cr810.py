"""Rà độc lập máy chủ seri cụm 6–7 (bao-CR-810, biên bản doc/erp/kho/kiem-thu/261221-ra-ma-lo-cum-a-b.md mục 13).

K1: `POST /api/stock/serials/parse` nhận chữ dán tới 200 KB; mỗi mẩu `A..B` sinh tới 5.000 số. `split_text` sinh HẾT mọi dải rồi
`parse` mới cắt về 5.000 số: 200 KB toàn mẩu `A0001..A5000 ` (13 byte) là khoảng 15.700 dải, gần 79 triệu chuỗi trong bộ nhớ, đủ
làm tràn bộ nhớ tiến trình API. Ai có `stock_doc.read` cũng gọi được. Bài dưới đếm số lần sinh dải: đủ 5.000 số rồi thì phải dừng.
"""
import pytest

from app.modules.stock import serial_service


@pytest.mark.xfail(strict=True, reason="K1 chưa sửa: parse sinh hết mọi dải rồi mới cắt về 5.000 số")
def test_k1_parse_dung_sinh_dai_khi_da_du_tran_mot_dong(monkeypatch):
    calls = []
    real = serial_service.expand_range

    def counting(start, end):
        calls.append((start, end))
        return real(start, end)

    monkeypatch.setattr(serial_service, "expand_range", counting)
    text = "A0001..A5000 " * 100          # 100 dải, mỗi dải 5.000 số
    result = serial_service.parse(None, None, product_id=None, text=text, range_from=None, range_to=None)

    assert len(result["serial_nos"]) == serial_service.MAX_SERIALS_PER_LINE
    assert result["errors"], "phải báo đã cắt bớt"
    #  Dải đầu đã đủ 5.000 số: sinh thêm dải là phí bộ nhớ (100 dải ở đây, gần 16.000 dải với chữ dán 200 KB).
    assert len(calls) <= 2
