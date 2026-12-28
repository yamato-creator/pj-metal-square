"""現物返却の受付時間：売却と同じ「相場更新後〜午前12:30／午後15:30」（2026/12/28 変更）。"""
from datetime import datetime
from zoneinfo import ZoneInfo
from unittest.mock import patch

import pytest
from fastapi import HTTPException

from mt_dashboard_backend.api.utils import access_time

JST = ZoneInfo("Asia/Tokyo")


def _check(update_str, h, m, s=0):
    with patch("mt_dashboard_backend.services.metal_service.MetalService") as MockMS, \
         patch.object(access_time, "now_jst", return_value=datetime(2026, 12, 28, h, m, s, tzinfo=JST)):
        MockMS.return_value.fetch_price_update_time.return_value = update_str
        allowed = access_time.is_withdraw_allowed_now()
        if allowed:
            access_time.require_withdraw_time()
        else:
            with pytest.raises(HTTPException) as e:
                access_time.require_withdraw_time()
            assert e.value.status_code == 403
        return allowed


AM = "2026-12-28 09:57:00"
PM = "2026-12-28 14:27:00"


@pytest.mark.parametrize("upd,h,m", [(AM, 9, 57), (AM, 10, 0), (AM, 12, 30), (PM, 14, 27), (PM, 15, 30)])
def test_allowed(upd, h, m):
    assert _check(upd, h, m) is True


@pytest.mark.parametrize("upd,h,m", [
    (AM, 9, 56),            # 相場更新前
    (AM, 12, 31),           # 午前の締め後
    (AM, 14, 30),           # 午後の相場がまだ更新されていない
    (PM, 15, 31),           # 午後の締め後
    ("2026-12-27 14:27:00", 10, 30),  # 当日の相場がまだ
])
def test_rejected(upd, h, m):
    assert _check(upd, h, m) is False


def test_withdraw_route_uses_withdraw_gate():
    from mt_dashboard_backend.api.routes import transaction_routes as tr
    import inspect
    src = inspect.getsource(tr.create_withdraw_transaction)
    assert "require_withdraw_time" in src
    assert "require_business_hours" not in src
