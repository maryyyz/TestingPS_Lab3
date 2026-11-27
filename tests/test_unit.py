from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest
from main import app
import controller


@pytest.mark.parametrize(
    "items, expected",
    [
        ([], 0),
        ([(12, 1)], 13),
        ([(12, 5)], 60),
        ([(12, 2), (35, 3)], 129),
        ([(10.5, 3)], 31.5),
        ([(0, 5)], 0),
        ([(100, 0)], 0),
        ([(999.99, 100)], 99999),
    ],
    ids=[
        "empty_cart",
        "single_product",
        "multiple_quantity",
        "different_products",
        "decimal_price",
        "free_product",
        "zero_quantity",
        "large_amount",
    ],
)
def test_calculate_total_amount(monkeypatch, items, expected):
    cart_items = [
        SimpleNamespace(
            product=SimpleNamespace(price=price),
            quantity=quantity
        )
        for price, quantity in items
    ]

    query = MagicMock()
    query.filter_by.return_value.all.return_value = cart_items

    monkeypatch.setattr(
        controller,
        "Cart_Items",
        SimpleNamespace(query=query)
    )

    with app.app_context():
        result = controller.calculate_total_amount(1)

    assert result == pytest.approx(expected)
    query.filter_by.assert_called_once_with(cart_id=1)