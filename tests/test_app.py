import pytest

import app as app_module


@pytest.fixture
def client(tmp_path, monkeypatch):
    # Write generated graphs to a temporary file instead of the committed image
    monkeypatch.setattr(app_module, 'GRAPH_PATH', str(tmp_path / 'graph.png'))
    app_module.app.config['TESTING'] = True
    with app_module.app.test_client() as client:
        yield client


def test_index_page_loads(client):
    response = client.get('/')

    assert response.status_code == 200
    assert b'Supermarket Basket Recommendations' in response.data


def test_individual_recommendations_are_case_insensitive(client):
    response = client.post('/', data={'mode': 'individual', 'item': 'Whole Milk', 'limit': '3'})

    assert response.status_code == 200
    assert b'times' in response.data
    assert b'Item Co-Purchase Network' in response.data


def test_unknown_item_offers_suggestions(client):
    response = client.post('/', data={'mode': 'individual', 'item': 'whole mlk'})

    assert response.status_code == 200
    assert b'Did you mean' in response.data
    assert b'whole milk' in response.data


def test_bundled_recommendations(client):
    response = client.post('/', data={'mode': 'bundled', 'bundle_size': '2', 'limit': '3'})

    assert response.status_code == 200
    assert response.data.count(b'were bought together') == 3


def test_invalid_numbers_fall_back_to_defaults(client):
    response = client.post('/', data={'mode': 'bundled', 'bundle_size': 'abc', 'limit': '999'})

    assert response.status_code == 200
    assert response.data.count(b'were bought together') == 12
