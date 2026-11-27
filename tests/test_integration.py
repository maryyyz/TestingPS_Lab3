from datetime import date

import pytest

from main import app, db
from model import User, Category, Product, Cart, Cart_Items
from model import Admin


@pytest.fixture
def client():
    with app.app_context():
        assert db.engine.url.database == ":memory:"

        db.create_all()

        category = Category(
            category_id=1,
            category_name="Vegetables"
        )

        product = Product(
            product_id=1,
            product_name="p2",
            price=12.0,
            quantity=100,
            unit="rs/kg",
            category_id=1,
            manufacturing_date=date(2026, 1, 1),
            expiring_date=date(2030, 1, 1)
        )

        db.session.add(category)
        db.session.add(product)
        db.session.commit()

        app.config["TESTING"] = True

        try:
            yield app.test_client()
        finally:
            db.session.remove()
            db.drop_all()


def register_user(client):
    return client.post("/signup", data={
        "name": "Maria",
        "email": "test@example.com",
        "phone": "9876543210",
        "password": "TestPassword123!",
        "address": "Test Street 15",
        "gender": "Female"
    })


def test_home_redirect(client):
    response = client.get("/")

    assert response.status_code == 302
    assert response.location.endswith("/login")


def test_registration(client):
    response = register_user(client)

    assert response.status_code == 302
    assert response.location.endswith("/user/dashboard")

    user = User.query.filter_by(
        email="test@example.com"
    ).first()

    assert user is not None
    assert user.username == "Maria"


def test_duplicate_registration(client):
    register_user(client)
    client.get("/user/logout")

    response = register_user(client)

    assert response.status_code == 200
    assert b"<h1>Sign Up</h1>" in response.data
    assert User.query.count() == 1

    with client.session_transaction() as session:
        assert "user_id" not in session


def test_login(client):
    register_user(client)
    client.get("/user/logout")

    response = client.post("/login", data={
        "email": "test@example.com",
        "password": "TestPassword123!"
    })

    assert response.status_code == 302
    assert response.location.endswith("/user/dashboard")


def test_invalid_password(client):
    register_user(client)
    client.get("/user/logout")

    response = client.post("/login", data={
        "email": "test@example.com",
        "password": "wrongpassword"
    })

    assert response.status_code == 200
    assert b"<h1>Sign In</h1>" in response.data

    with client.session_transaction() as session:
        assert "user_id" not in session

    dashboard = client.get("/user/dashboard")

    assert dashboard.status_code == 302
    assert dashboard.location.endswith("/login")


def test_logout(client):
    register_user(client)

    response = client.get(
        "/user/logout", follow_redirects=True
    )

    assert response.status_code == 200

    with client.session_transaction() as session:
        assert "user_id" not in session


def test_dashboard_without_login(client):
    response = client.get("/user/dashboard")

    assert response.status_code == 302
    assert response.location.endswith("/login")


def test_product_search(client):
    register_user(client)

    response = client.get(
        "/user/search?query=p2&search_type=product"
    )

    assert response.status_code == 200
    assert b"p2" in response.data


def test_add_to_cart(client):
    register_user(client)

    response = client.post("/user/add_to_cart", data={
        "product_id": 1
    })

    assert response.status_code == 302

    item = Cart_Items.query.first()

    assert item is not None
    assert item.product_id == 1
    assert item.quantity == 1


def test_add_same_product_twice(client):
    register_user(client)

    for _ in range(2):
        client.post("/user/add_to_cart", data={
            "product_id": 1
        })

    item = Cart_Items.query.first()
    cart = Cart.query.first()

    assert item.quantity == 2
    assert cart.total_amount == 24.0


def test_checkout(client):
    register_user(client)

    client.post("/user/add_to_cart", data={
        "product_id": 1
    })

    cart = Cart.query.first()

    response = client.post(
        f"/user/checkout/{cart.cart_id}"
    )

    assert response.status_code == 302
    assert Cart_Items.query.count() == 0

    product = Product.query.get(1)

    assert product.quantity == 99


def test_category_api(client):
    response = client.get("/api/categories/1")

    assert response.status_code == 200
    assert response.json["category_name"] == "Vegetables"

def test_api_user_crud(client):
    register_user(client)
    user = User.query.first()
    user_id = user.user_id

    response = client.get(f"/api/users/{user_id}")

    assert response.status_code == 200
    assert response.json["username"] == "Maria"
    assert response.json["email"] == "test@example.com"

    response = client.put(f"/api/users/{user_id}", json={
        "username": "Maria Skiba",
        "email": "test@example.com",
        "phone": "9876543210",
        "password": "TestPassword123!",
        "address": "New Street 20"
    })

    assert response.status_code == 201

    response = client.get(f"/api/users/{user_id}")
    assert response.json["username"] == "Maria Skiba"
    assert response.json["address"] == "New Street 20"

    if Cart.query.filter_by(user_id=user_id).first():
        response = client.delete(f"/api/carts/{user_id}")
        assert response.status_code == 200

    response = client.delete(f"/api/users/{user_id}")
    assert response.status_code == 200

    response = client.get(f"/api/users/{user_id}")
    assert response.status_code == 404


def test_api_duplicate_user(client):
    register_user(client)

    response = client.post("/api/users/", json={
        "username": "Maria",
        "email": "test@example.com",
        "phone": "9876543210",
        "password": "TestPassword123!",
        "address": "Test Street 15"
    })

    assert response.status_code == 409
    assert User.query.count() == 1


def test_api_category_crud(client):
    response = client.post("/api/categories/", json={
        "category_name": "Fruits"
    })

    assert response.status_code == 201

    category = Category.query.filter_by(
        category_name="Fruits"
    ).first()

    category_id = category.category_id

    response = client.get(
        f"/api/categories/{category_id}"
    )

    assert response.status_code == 200
    assert response.json["category_name"] == "Fruits"

    response = client.put(
        f"/api/categories/{category_id}",
        json={"category_name": "Fresh Fruits"}
    )

    assert response.status_code == 201

    response = client.get(
        f"/api/categories/{category_id}"
    )

    assert response.json["category_name"] == "Fresh Fruits"

    response = client.delete(
        f"/api/categories/{category_id}"
    )

    assert response.status_code == 200

    response = client.get(
        f"/api/categories/{category_id}"
    )

    assert response.status_code == 404


def test_api_duplicate_category(client):
    response = client.post("/api/categories/", json={
        "category_name": "Vegetables"
    })

    assert response.status_code == 409
    assert Category.query.count() == 1


def test_api_cart_crud(client):
    register_user(client)

    user = User.query.first()
    user_id = user.user_id

    if Cart.query.filter_by(user_id=user_id).first():
        response = client.delete(f"/api/carts/{user_id}")
        assert response.status_code == 200

    response = client.post("/api/carts/", json={
        "user_id": user_id
    })

    assert response.status_code == 201

    response = client.get(f"/api/carts/{user_id}")

    assert response.status_code == 200
    assert response.json["items"] == []
    assert response.json["total_amount"] == 0

    response = client.post("/api/carts/", json={
        "user_id": user_id
    })

    assert response.status_code == 409

    response = client.put(f"/api/carts/{user_id}", json={
        "product_id": 1,
        "quantity": 2
    })

    assert response.status_code == 201

    response = client.get(f"/api/carts/{user_id}")

    assert response.json["total_amount"] == 24
    assert response.json["items"][0]["quantity"] == 2

    response = client.put(f"/api/carts/{user_id}", json={
        "product_id": 1,
        "quantity": 3
    })

    assert response.status_code == 201

    response = client.get(f"/api/carts/{user_id}")

    assert response.json["total_amount"] == 36
    assert response.json["items"][0]["quantity"] == 3

    response = client.delete(f"/api/carts/{user_id}")

    assert response.status_code == 200
    assert Cart_Items.query.count() == 0

    response = client.get(f"/api/carts/{user_id}")

    assert response.status_code == 404


def test_api_delete_product(client):
    response = client.delete("/api/products/1")

    assert response.status_code == 200
    assert Product.query.count() == 0

    response = client.get("/api/products/1")

    assert response.status_code == 404


@pytest.mark.parametrize(
    "resource",
    ["users", "products", "categories", "carts"]
)
@pytest.mark.parametrize(
    "method",
    ["GET", "PUT", "DELETE"]
)
def test_api_not_found(client, resource, method):
    response = client.open(
        f"/api/{resource}/99999",
        method=method,
        json={}
    )

    assert response.status_code == 404

def login_admin(client):
    admin = Admin(
        username="Test Admin",
        email="admin@example.com",
        password="AdminPassword123!"
    )

    db.session.add(admin)
    db.session.commit()

    response = client.post("/admin/login", data={
        "email": "admin@example.com",
        "password": "AdminPassword123!"
    })

    assert response.status_code == 302
    assert response.location.endswith("/admin/dashboard")


def test_user_profile(client):
    register_user(client)

    response = client.get("/user/profile")

    assert response.status_code == 200
    assert b"Maria" in response.data


def test_edit_profile(client):
    register_user(client)

    response = client.get("/user/edit_profile")
    assert response.status_code == 200

    response = client.post("/user/edit_profile", data={
        "username": "Maria Skiba",
        "email": "test@example.com",
        "phone": "1234567890",
        "address": "New Street 25"
    })

    assert response.status_code == 302

    user = User.query.first()

    assert user.username == "Maria Skiba"
    assert user.phone == "1234567890"
    assert user.address == "New Street 25"


def test_cart_page(client):
    register_user(client)

    client.post("/user/add_to_cart", data={
        "product_id": 1
    })

    user = User.query.first()

    response = client.get(f"/user/cart/{user.user_id}")

    assert response.status_code == 200
    assert b"p2" in response.data
    assert b"12.0" in response.data


def test_remove_from_cart(client):
    register_user(client)

    for _ in range(2):
        client.post("/user/add_to_cart", data={
            "product_id": 1
        })

    item = Cart_Items.query.first()
    item_id = item.cart_item_id

    response = client.get(f"/remove_from_cart/{item_id}")

    assert response.status_code == 302
    assert Cart_Items.query.get(item_id).quantity == 1

    response = client.get(f"/remove_from_cart/{item_id}")

    assert response.status_code == 302
    assert Cart_Items.query.count() == 0


def test_search_category(client):
    register_user(client)

    response = client.get(
        "/user/search?query=Vegetables&search_type=category"
    )

    assert response.status_code == 200
    assert b"Vegetables" in response.data


def test_invalid_search_type(client):
    register_user(client)

    response = client.get(
        "/user/search?query=p2&search_type=unknown"
    )

    assert b"Invalid search type" in response.data


def test_out_of_stock(client):
    register_user(client)

    product = Product.query.get(1)
    product.quantity = 0
    db.session.commit()

    response = client.post("/user/add_to_cart", data={
        "product_id": 1
    })

    assert response.status_code == 302
    assert Cart_Items.query.count() == 0


def test_admin_login_logout(client):
    response = client.get("/admin/login")
    assert response.status_code == 200

    login_admin(client)

    response = client.get("/admin/dashboard")

    assert response.status_code == 200
    assert b"Vegetables" in response.data

    response = client.get("/admin/logout")
    assert response.status_code == 302

    with client.session_transaction() as session:
        assert "admin_id" not in session


def test_admin_invalid_password(client):
    response = client.post("/admin/login", data={
        "email": "unknown@example.com",
        "password": "wrongpassword"
    })

    assert response.status_code == 200

    with client.session_transaction() as session:
        assert "admin_id" not in session


def test_admin_access_denied(client):
    response = client.get("/admin/dashboard")

    assert response.status_code == 302
    assert response.location.endswith("/admin/login")


def test_admin_add_category(client):
    login_admin(client)

    response = client.get("/admin/add_category")
    assert response.status_code == 200

    response = client.post("/admin/add_category", data={
        "category_name": "Bakery"
    })

    assert response.status_code == 302

    category = Category.query.filter_by(
        category_name="Bakery"
    ).first()

    assert category is not None


def test_admin_add_product(client):
    login_admin(client)

    response = client.get("/admin/add_product/1")
    assert response.status_code == 200

    response = client.post("/admin/add_product/1", data={
        "product_name": "Apple",
        "unit": "rs/kg",
        "quantity": "50",
        "price": "25",
        "manufacturing_date": "2026-01-01",
        "expiring_date": "2030-01-01"
    })

    assert response.status_code == 302

    product = Product.query.filter_by(
        product_name="Apple"
    ).first()

    assert product is not None
    assert product.price == 25
    assert product.quantity == 50


def test_admin_delete_category(client):
    login_admin(client)

    response = client.post("/admin/delete_category/1")

    assert response.status_code == 302
    assert Category.query.count() == 0
    assert Product.query.count() == 0


def test_admin_summary(client):
    login_admin(client)

    response = client.get("/admin/summary")

    assert response.status_code == 200
    assert b"Vegetables" in response.data
    assert b"p2" in response.data


def test_api_create_user(client):
    response = client.post("/api/users/", json={
        "username": "Test User",
        "email": "new@example.com",
        "phone": "1234567890",
        "password": "TestPassword123!",
        "address": "Test Street"
    })

    assert response.status_code == 201

    user = User.query.filter_by(
        email="new@example.com"
    ).first()

    assert user is not None
    assert user.username == "Test User"