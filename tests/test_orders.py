from shop.orders import Order, can_refund


def test_paid_can_refund():
    order = Order(
        id="ord_1001",
        email="chen@shop.invalid",
        amount_fen=19900,
        status="paid",
    )
    assert can_refund(order) is True


def test_cancelled_cannot_refund():
    order = Order(
        id="ord_1002",
        email="li@shop.invalid",
        amount_fen=8800,
        status="cancelled",
    )
    assert can_refund(order) is False
