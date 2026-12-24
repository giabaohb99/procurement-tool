"""bao-CR-810 kiểm dev lượt 3 E1: lỗi tạm của nhà cung cấp model (đứt kết nối, 5xx, 529) thử lại đúng một lần; hết giờ chờ và lỗi
4xx không thử; vẫn lỗi thì ra `ProviderError` (Trợ lý web trả 502 kèm dòng nhật ký)."""
import pytest
import requests

from app.modules.assistant.provider import base
from app.modules.assistant.provider.base import ProviderError, post_retry_once


class _Resp:
    def __init__(self, status):
        self.status_code = status


@pytest.fixture(autouse=True)
def _no_pause(monkeypatch):
    monkeypatch.setattr(base, "RETRY_PAUSE_SECONDS", 0)


def _sender(*outcomes):
    calls = []

    def send():
        calls.append(1)
        item = outcomes[len(calls) - 1]
        if isinstance(item, Exception):
            raise item
        return _Resp(item)

    return send, calls


@pytest.mark.parametrize("first", [503, 529, requests.ConnectionError("đứt")])
def test_loi_tam_thoi_thu_lai_mot_lan_roi_qua(first):
    send, calls = _sender(first, 200)
    assert post_retry_once(send, "Claude").status_code == 200 and len(calls) == 2


def test_van_loi_sau_lan_thu_lai_thi_tra_ve_loi_khong_thu_lan_ba():
    send, calls = _sender(502, 502, 200)
    assert post_retry_once(send, "Claude").status_code == 502 and len(calls) == 2
    send, calls = _sender(requests.ConnectionError("đứt"), requests.ConnectionError("đứt"))
    with pytest.raises(ProviderError, match="Lỗi gọi Gemini"):
        post_retry_once(send, "Gemini")
    assert len(calls) == 2


@pytest.mark.parametrize("first", [400, 429, requests.ReadTimeout("chậm"), requests.ConnectTimeout("chậm")])
def test_het_gio_va_loi_4xx_khong_thu_lai(first):
    send, calls = _sender(first, 200)
    if isinstance(first, Exception):
        with pytest.raises(ProviderError):
            post_retry_once(send, "Claude")
    else:
        assert post_retry_once(send, "Claude").status_code == first
    assert len(calls) == 1
