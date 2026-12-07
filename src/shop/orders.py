from dataclasses import dataclass


@dataclass(frozen=True)
class Order:
    id: str
    email: str
    amount_fen: int
    status: str
    refund_reason: str | None = None


def can_refund(order: Order) -> bool:
    return order.status in {"paid", "shipped"}
