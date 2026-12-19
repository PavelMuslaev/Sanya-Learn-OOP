"""Общие фикстуры для тестирования оформления заказов."""

from collections.abc import Callable
import pytest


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
