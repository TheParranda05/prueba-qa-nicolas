"""Offline checks of the day-one scaffold, not functional QA tests."""
import json
from config import settings


def test_config():
    assert settings.API_BASE_URL.startswith(('https://', 'http://'))
    assert settings.API_TIMEOUT_SECONDS >= settings.API_MAX_RESPONSE_SECONDS > 0
    assert settings.APPIUM_SERVER_URL.startswith(('http://', 'https://'))


def test_case_matrix():
    text = (settings.ROOT / 'TEST_CASES.md').read_text(encoding='utf-8')
    rows = [line for line in text.splitlines() if line.startswith('| TC-')]
    assert len(rows) == 10
    assert all(len(row.split('|')) == 9 for row in rows)
    assert len({row.split('|')[1].strip() for row in rows}) == 10


def test_test_data():
    data = json.loads((settings.ROOT / 'api-tests/config/products.json').read_text())
    assert data['existing_id'] != data['missing_id']
    for file in ('users.json', 'products.json'):
        assert isinstance(json.loads((settings.ROOT / 'mobile-tests/test-data' / file).read_text()), dict)
