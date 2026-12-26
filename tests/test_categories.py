import pytest
from app import create_app
from models import Category, Product, db


@pytest.fixture
def client():
    app = create_app()
    app.config["TESTING"] = True

    with app.app_context():
        yield app.test_client()
        db.session.rollback()


def _create_category_via_api(client, name="Test Audio", description="Test desc"):
    return client.post(
        "/categories",
        json={"name": name, "description": description},
    )


def _cleanup_category_by_id(client, category_id):
    if category_id is not None:
        client.delete(f"/categories/{category_id}")


# --- POST /categories ---


def test_create_category_happy_path(client):
    res = _create_category_via_api(client, "Pytest Audio", "Studio monitors")
    assert res.status_code == 201
    data = res.get_json()
    assert data["id"] is not None
    assert data["name"] == "Pytest Audio"
    assert data["description"] == "Studio monitors"
    _cleanup_category_by_id(client, data["id"])


def test_create_category_missing_name_error(client):
    res = client.post("/categories", json={"description": "No name provided"})
    assert res.status_code == 400
    assert "error" in res.get_json()


# --- GET /categories ---


def test_get_categories_happy_path(client):
    created = _create_category_via_api(client, "Pytest List Cat", "List check")
    assert created.status_code == 201
    cat_id = created.get_json()["id"]

    try:
        res = client.get("/categories")
        assert res.status_code == 200
        items = res.get_json()
        assert isinstance(items, list)
        assert any(item["id"] == cat_id for item in items)
    finally:
        _cleanup_category_by_id(client, cat_id)


# --- GET /categories/<id> ---


def test_get_category_by_id_happy_path(client):
    created = _create_category_via_api(client, "Pytest Detail Cat", "Detail check")
    assert created.status_code == 201
    cat_id = created.get_json()["id"]

    try:
        res = client.get(f"/categories/{cat_id}")
        assert res.status_code == 200
        data = res.get_json()
        assert data["id"] == cat_id
        assert data["name"] == "Pytest Detail Cat"
        assert "products" in data
    finally:
        _cleanup_category_by_id(client, cat_id)


def test_get_category_by_id_not_found_error(client):
    res = client.get("/categories/999999")
    assert res.status_code == 404
    assert "error" in res.get_json()


# --- PUT /categories/<id> ---


def test_update_category_happy_path(client):
    created = _create_category_via_api(client, "Pytest Old Name", "Old desc")
    assert created.status_code == 201
    cat_id = created.get_json()["id"]

    try:
        res = client.put(
            f"/categories/{cat_id}",
            json={"name": "Pytest New Name", "description": "New desc"},
        )
        assert res.status_code == 200
        data = res.get_json()
        assert data["name"] == "Pytest New Name"
        assert data["description"] == "New desc"
    finally:
        _cleanup_category_by_id(client, cat_id)


def test_update_category_not_found_and_empty_name_errors(client):
    not_found = client.put("/categories/999999", json={"name": "Nope"})
    assert not_found.status_code == 404

    created = _create_category_via_api(client, "Pytest Valid Name", "Desc")
    assert created.status_code == 201
    cat_id = created.get_json()["id"]

    try:
        bad_body = client.put(f"/categories/{cat_id}", json={"name": "   "})
        assert bad_body.status_code == 400
    finally:
        _cleanup_category_by_id(client, cat_id)


# --- DELETE /categories/<id> ---


def test_delete_category_happy_path(client):
    created = _create_category_via_api(client, "Pytest Delete Me", "Temp")
    assert created.status_code == 201
    cat_id = created.get_json()["id"]

    res = client.delete(f"/categories/{cat_id}")
    assert res.status_code == 200
    assert res.get_json().get("message") == "Category deleted"

    verify = client.get(f"/categories/{cat_id}")
    assert verify.status_code == 404


def test_delete_category_not_found_and_assigned_product_errors(client):
    not_found = client.delete("/categories/999999")
    assert not_found.status_code == 404

    # Check if an existing category already has products; if so, test 409 guard
    with client.application.app_context():
        cat_with_product = (
            Category.query.join(Product, Product.category_id == Category.id).first()
        )
        cat_id = cat_with_product.id if cat_with_product else None

    if cat_id is not None:
        conflict = client.delete(f"/categories/{cat_id}")
        assert conflict.status_code == 409
