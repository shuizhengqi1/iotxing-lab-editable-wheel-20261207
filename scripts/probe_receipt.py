#!/usr/bin/env python3
"""Render one fixture receipt. Exit 0 only if the legal footer is present."""
from shop.orders import Order
from shop.receipt import ReceiptError, render_refund_receipt


def main() -> int:
    order = Order(
        id="ord_1001",
        email="chen@shop.invalid",
        amount_fen=19900,
        status="paid",
        refund_reason="size",
    )
    try:
        html = render_refund_receipt(order)
    except Exception as exc:
        print(f"PROBE_FAIL type={type(exc).__name__} msg={exc}")
        return 1
    ok = "本回执不能单独作为退款完成证明" in html and "ord_1001" in html
    print(f"PROBE_{'OK' if ok else 'FAIL'} chars={len(html)} has_footer={ok}")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
