"""取引履歴の並び順：日の降順、同じ日はシートの入力順の新しい方が上（2026/12/28）。"""
from unittest.mock import patch

HEADER = ['取引ID', 'ユーザーID', 'ユーザー名', '取引種別', '貴金属', '取引量', '単価', '合計', '状態', '日時', '会社']


def _row(tid, kind, metal, dt):
    return [tid, '0276583112', 'テスト', kind, metal, '1', '0', '0', '申込済', dt, 'スクエア合同会社']


def test_same_day_uses_entry_order_not_time():
    from mt_dashboard_backend.services.transaction_service import TransactionService

    rows = [
        HEADER,
        _row('TRS1', '預入', '金', '2026/12/08 0:00:00'),
        _row('TRS2', '売却', '金', '2026/12/10 10:03:17'),
        _row('TRS2', '売却', 'プラチナ', '2026/12/10 10:03:22'),
        _row('TRS3', '預入', '金', '2026/12/10 0:00:00'),   # 売却の後に入力・時刻なし
        _row('TRS4', '現物返却', '金', '2026/12/10 10:19:29'),
    ]
    svc = TransactionService()
    with patch.object(svc, '_get_sheet_data', return_value=rows):
        result = svc.fetch_transactions('0276583112')

    assert [t['id'] for t in result] == ['TRS4', 'TRS3', 'TRS2', 'TRS1']
    assert len(result[2]['items']) == 2      # 売却はまとまったまま
    assert all('_row' not in t for t in result)


def test_older_day_entered_later_stays_below():
    """後から過去日の取引を入力しても、日付の古い方は下。"""
    from mt_dashboard_backend.services.transaction_service import TransactionService

    rows = [
        HEADER,
        _row('TRS1', '預入', '金', '2026/12/10 9:00:00'),
        _row('TRS2', '預入', '金', '2026/12/08 0:00:00'),
    ]
    svc = TransactionService()
    with patch.object(svc, '_get_sheet_data', return_value=rows):
        result = svc.fetch_transactions('0276583112')
    assert [t['id'] for t in result] == ['TRS1', 'TRS2']
