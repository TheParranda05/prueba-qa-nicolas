"""TC-05..TC-10: real HTTP requests, no mocked responses or automatic retries."""
import json
from uuid import uuid4

import pytest
from jsonschema import Draft202012Validator

from config import settings

pytestmark = pytest.mark.api


def test_tc05_get_product(api, api_data):
    """Una consulta debe devolver el recurso pedido, su estado y formato JSON."""
    response = api('GET', f"/products/{api_data['existing_id']}")
    assert response.status_code == 200, response.text
    assert 'application/json' in response.headers.get('Content-Type', '').lower()
    assert response.json()['id'] == api_data['existing_id']


def test_tc06_create_dynamic_product(api, api_data):
    """Crear un título único y comprobar la respuesta; DummyJSON no persiste."""
    title = f"{api_data['creation']['title_prefix']}-{uuid4().hex}"
    payload = {'title': title, 'price': api_data['creation']['price']}
    response = api('POST', '/products/add', json=payload)
    assert response.status_code == 201, response.text
    body = response.json()
    assert isinstance(body['id'], int) and body['id'] > 0
    assert body['title'] == title
    assert body['price'] == payload['price']
    # DummyJSON simulates creation: do not require persistence via a later GET.


def test_tc07_missing_product(api, api_data):
    """Un 404 esperado es un resultado correcto de este escenario negativo."""
    response = api('GET', f"/products/{api_data['missing_id']}")
    assert response.status_code == 404, response.text
    assert str(api_data['missing_id']) in response.json()['message']


def test_tc08_product_schema(api, api_data):
    """Validar campos requeridos, tipos y restricciones de un contrato externo."""
    response = api('GET', f"/products/{api_data['existing_id']}")
    assert response.status_code == 200, response.text
    schema = json.loads((settings.ROOT / 'api-tests/schemas/product.json').read_text())
    Draft202012Validator.check_schema(schema)
    Draft202012Validator(schema).validate(response.json())


def test_tc09_response_time(api, api_data, record_property):
    """Evaluar un requisito estricto de latencia, distinto del timeout HTTP."""
    response = api('GET', f"/products/{api_data['existing_id']}")
    assert response.status_code == 200, response.text
    seconds = response.total_seconds
    record_property('response_seconds', round(seconds, 4))
    print(f'GET product, complete request: {seconds:.4f}s (required <1.5s)')
    assert seconds < settings.API_MAX_RESPONSE_SECONDS, f'{seconds:.4f}s exceeds threshold'


def test_tc10_pagination(api, api_data):
    """La página solicitada debe tener tamaño, metadatos e identidades coherentes."""
    limit, skip = api_data['page_limit'], api_data['page_skip']
    response = api('GET', '/products', params={'limit': limit, 'skip': skip})
    assert response.status_code == 200, response.text
    body = response.json()
    assert body['limit'] == limit and body['skip'] == skip
    assert body['total'] >= skip + limit
    assert len(body['products']) == limit
    ids = [product['id'] for product in body['products']]
    assert len(set(ids)) == len(ids)
