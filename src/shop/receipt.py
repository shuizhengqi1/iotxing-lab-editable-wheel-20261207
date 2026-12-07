from importlib.resources import files

from shop.orders import Order, can_refund


class ReceiptError(Exception):
    pass


def load_refund_template() -> str:
    path = files("shop") / "templates" / "refund_receipt.html"
    try:
        return path.read_text(encoding="utf-8")
    except FileNotFoundError as exc:
        raise ReceiptError(
            f"refund receipt template missing at {path}"
        ) from exc


def render_refund_receipt(order: Order) -> str:
    if not can_refund(order):
        raise ReceiptError(f"order {order.id} status={order.status} cannot be refunded")
    if not order.refund_reason:
        raise ReceiptError("refund_reason is required")
    template = load_refund_template()
    amount = f"{order.amount_fen / 100:.2f}"
    return (
        template.replace("{{order_id}}", order.id)
        .replace("{{email}}", order.email)
        .replace("{{amount}}", amount)
        .replace("{{reason}}", order.refund_reason)
    )
