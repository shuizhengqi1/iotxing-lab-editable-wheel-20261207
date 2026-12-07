import pytest
from shop.orders import Order
from shop.receipt import ReceiptError, render_refund_receipt


def test_render_includes_order_and_legal_footer():
    order = Order(
        id="ord_1001",
        email="chen@shop.invalid",
        amount_fen=19900,
        status="paid",
        refund_reason="size",
    )
    html = render_refund_receipt(order)
    assert "ord_1001" in html
    assert "chen@shop.invalid" in html
    assert "199.00" in html
    assert "本回执不能单独作为退款完成证明" in html


def test_cancelled_order_has_no_receipt():
    order = Order(
        id="ord_1002",
        email="li@shop.invalid",
        amount_fen=8800,
        status="cancelled",
        refund_reason="size",
    )
    with pytest.raises(ReceiptError, match="cannot be refunded"):
        render_refund_receipt(order)
