import pytest

from homework.order_import import (
    InvalidOrderDataError,
    Order,
    TextOrderReader,
    find_cheapest_order,
    import_orders,
    parse_order,
)

@pytest.fixture
def valid_reader() -> TextOrderReader:
    """Создаёт источник с двумя заказами."""
    return TextOrderReader(
        [
            "1001;Анна;2490.50",
            "1002;Иван;799.00",
        ]
    )

def test_import_orders(valid_reader: TextOrderReader) -> None:
    """Проверяет импорт заказов."""
    orders = import_orders(valid_reader)

    assert len(orders) == 2

    assert isinstance(orders[0], Order)
    assert isinstance(orders[1], Order)

    assert orders[0].order_id == 1001
    assert orders[0].customer == "Анна"

    assert orders[1].order_id == 1002
    assert orders[1].customer == "Иван"

def test_find_cheapest_order(valid_reader: TextOrderReader) -> None:
    """Проверяет поиск самого дешёвого заказа."""
    orders = import_orders(valid_reader)
    cheapest = find_cheapest_order(orders)

    assert cheapest.order_id == 1002
    assert cheapest.amount == 799.00

@pytest.mark.parametrize(
    "record, order_id, customer, amount",
    [
        pytest.param("1003;Мария;0", 1003, "Мария", 0.0, id="zero-amount"),
        ("1004;Олег;1500", 1004, "Олег", 1500.0),
        ("1005;Елена;3200.75", 1005, "Елена", 3200.75),
    ],
)
def test_parse_order_valid(
    record: str, order_id: int, customer: str, amount: float
) -> None:
    """Проверяет корректные записи."""
    order = parse_order(record)

    assert order.order_id == order_id
    assert order.customer == customer
    assert order.amount == amount

@pytest.mark.parametrize(
    "record",
    [
        "неправильная строка",
        "abc;Анна;500",
        "1006;Пётр;не число",
    ],
)
def test_parse_order_invalid(record: str) -> None:
    """Проверяет некорректные записи."""
    with pytest.raises(InvalidOrderDataError):
        parse_order(record)
