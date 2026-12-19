"""Общие фикстуры для тестирования оформления заказов."""

from collections.abc import Callable, Iterator
from unittest.mock import Mock, patch

import pytest

from homework.pytest_final.checkout import CatalogClient


class CatalogStub:
    """Каталог с фиксированной ценой товаров."""

    def __init__(self, price: int) -> None:
        self.price = price

    def get_price(self, sku: str) -> int:
        return self.price


@pytest.fixture
def catalog_factory() -> Callable[[int], CatalogStub]:
    """Создаёт каталоги с указанной ценой."""

    def create_catalog(price: int) -> CatalogStub:
        return CatalogStub(price)

    return create_catalog


@pytest.fixture(scope="function")
def payment_service() -> Mock:
    """Создаёт мок платёжного сервиса."""
    return Mock()


@pytest.fixture(scope="function")
def mock_get_price() -> Iterator[Mock]:
    """Временно подменяет метод получения цены."""
    with patch.object(CatalogClient, "get_price") as mock_price:
        yield mock_price


@pytest.fixture(autouse=True, scope="session")
def start_end_session() -> Iterator[None]:
    """Выводит сообщения о начале и завершении тестирования."""
    print("\nНачало тестирования")
    yield
    print("\nЗавершение тестирования")
