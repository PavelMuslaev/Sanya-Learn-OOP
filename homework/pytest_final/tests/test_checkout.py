"""Тесты расчёта стоимости и оформления заказов."""

from collections.abc import Callable
import pytest
from homework.pytest_final.checkout import Catalog, calculate_total


@pytest.mark.parametrize(
    "skus, price, expected",
    [
        pytest.param(["A101"], 100, 100, id="one-item"),
        (["A101", "A102"], 250, 500),
        (["A101", "A102", "A103"], 150, 450),
    ],
)
def test_calculate_total(
    catalog_factory: Callable[[int], Catalog],
    skus: list[str],
    price: int,
    expected: int,
) -> None:
    """Проверяет общую стоимость товаров."""
    catalog = catalog_factory(price)

    result = calculate_total(skus, catalog)

    assert result == expected


def test_empty_cart(
    catalog_factory: Callable[[int], Catalog],
) -> None:
    """Проверяет ошибку при пустой корзине."""
    catalog = catalog_factory(100)

    with pytest.raises(ValueError):
        calculate_total([], catalog)
