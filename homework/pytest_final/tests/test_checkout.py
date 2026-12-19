"""Тесты расчёта стоимости и оформления заказов."""

from collections.abc import Callable
from unittest.mock import Mock

import pytest

from homework.pytest_final.checkout import (
    Catalog,
    CatalogClient,
    calculate_total,
    checkout,
)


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


@pytest.mark.parametrize(
    "payment_result, expected",
    [
        (True, "SUCCESS"),
        (False, "FAILED"),
    ],
)
def test_checkout_payment(
    catalog_factory: Callable[[int], Catalog],
    payment_service: Mock,
    payment_result: bool,
    expected: str,
) -> None:
    """Проверяет успешную и неуспешную оплату."""
    catalog = catalog_factory(250)
    payment_service.debit.return_value = payment_result

    result = checkout(["A101", "A102"], catalog, payment_service)

    assert result == expected

    payment_service.debit.assert_called_once_with(500)

    if payment_result:
        payment_service.log_transaction.assert_called_once_with(500)
    else:
        payment_service.log_transaction.assert_not_called()


def test_total_with_sequence(mock_get_price: Mock) -> None:
    """Проверяет последовательное получение цен."""
    mock_get_price.side_effect = [100, 200, 300]

    catalog = CatalogClient()

    result = calculate_total(["A101", "A102", "A103"], catalog)

    assert result == 600


def test_total_with_function(mock_get_price: Mock) -> None:
    """Проверяет получение цены по артикулу."""

    def get_price_by_sku(sku: str) -> int:
        prices = {
            "A101": 100,
            "A102": 250,
        }
        return prices[sku]

    mock_get_price.side_effect = get_price_by_sku

    catalog = CatalogClient()

    result = calculate_total(["A101", "A102"], catalog)

    assert result == 350


def test_checkout_catalog_error(
    mock_get_price: Mock,
    payment_service: Mock,
) -> None:
    """Проверяет поведение при ошибке каталога."""
    mock_get_price.side_effect = LookupError("Product unavailable")

    catalog = CatalogClient()

    with pytest.raises(LookupError):
        checkout(["A101"], catalog, payment_service)

    payment_service.debit.assert_not_called()
    payment_service.log_transaction.assert_not_called()
