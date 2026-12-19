"""Тесты получения стоимости товаров."""

from unittest.mock import Mock, patch

import pytest

from homework.pytest_final.checkout import CatalogClient


@patch("homework.pytest_final.checkout.requests.get")
def test_get_price_success(mock_get: Mock) -> None:
    """Проверяет получение цены при успешном запросе."""
    mock_get.return_value.status_code = 200
    mock_get.return_value.json.return_value = {"price": 250}

    catalog = CatalogClient()

    result = catalog.get_price("A101")

    assert result == 250

    mock_get.assert_called_once_with(
        "https://catalog.example.invalid/products/A101",
        timeout=3,
    )


def test_get_price_not_found() -> None:
    """Проверяет ошибку при отсутствии товара."""
    with patch("homework.pytest_final.checkout.requests.get") as mock_get:
        mock_get.return_value.status_code = 404

        catalog = CatalogClient()

        with pytest.raises(LookupError):
            catalog.get_price("A101")

        mock_get.assert_called_once_with(
            "https://catalog.example.invalid/products/A101",
            timeout=3,
        )
