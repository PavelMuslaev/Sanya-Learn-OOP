from typing import Protocol

import requests


class Catalog(Protocol):
    def get_price(self, sku: str) -> int:
        ...


class PaymentGateway(Protocol):
    def debit(self, amount: int) -> bool:
        ...

    def log_transaction(self, amount: int) -> None:
        ...


class CatalogClient:
    def get_price(self, sku: str) -> int:
        response = requests.get(
            f"https://catalog.example.invalid/products/{sku}",
            timeout=3,
        )

        if response.status_code != 200:
            raise LookupError("Product unavailable")

        return int(response.json()["price"])


def calculate_total(
    skus: list[str],
    catalog: Catalog,
) -> int:
    if not skus:
        raise ValueError("Cart is empty")

    return sum(catalog.get_price(sku) for sku in skus)


def checkout(
    skus: list[str],
    catalog: Catalog,
    payment: PaymentGateway,
) -> str:
    total = calculate_total(skus, catalog)

    if not payment.debit(total):
        return "FAILED"

    payment.log_transaction(total)

    return "SUCCESS"
