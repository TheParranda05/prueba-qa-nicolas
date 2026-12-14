import json
from pathlib import Path
from time import perf_counter

import pytest
import requests

from config import settings


@pytest.fixture
def api_data():
    return json.loads((Path(__file__).parent / 'config/products.json').read_text())


@pytest.fixture
def api():
    # Function scope: no cookies or other client state shared across cases.
    with requests.Session() as session:
        def request(method, path, **kwargs):
            started = perf_counter()
            response = session.request(
                method, f'{settings.API_BASE_URL}{path}',
                timeout=settings.API_TIMEOUT_SECONDS, **kwargs,
            )
            response.total_seconds = perf_counter() - started
            return response
        yield request
