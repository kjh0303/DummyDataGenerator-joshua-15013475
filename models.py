from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime
from typing import Optional

ORDER_STATUSES = ("RESERVED", "REJECTED", "PRODUCING", "CONFIRMED", "RELEASE")


@dataclass
class Sample:
    """samples.json — 시료 정보."""

    sample_id: str
    name: str
    avg_production_time: float   # 평균 생산시간
    yield_rate: float            # 수율
    stock_qty: int                # 현재 재고 수량

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> "Sample":
        return cls(**data)


@dataclass
class Order:
    """orders.json — 주문 정보."""

    order_id: str
    sample_id: str                  # FK -> Sample.sample_id
    customer_name: str
    quantity: int
    status: str = "RESERVED"        # RESERVED / REJECTED / PRODUCING / CONFIRMED / RELEASE
    reserved_at: str = field(default_factory=lambda: datetime.now().strftime("%Y-%m-%d %H:%M"))
    decided_at: Optional[str] = None   # 승인/거절 처리 시각
    released_at: Optional[str] = None  # 출고 시각

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> "Order":
        return cls(**data)


@dataclass
class ProductionQueue:
    """production_queue.json — 생산라인 생산 큐 정보."""

    queue_id: str
    order_id: str            # FK -> Order.order_id
    sample_id: str           # FK -> Sample.sample_id
    target_qty: int                    # 목표 생산량 (ceil(부족분 / 수율))
    total_production_time: float        # 총 생산 시간 (평균 생산시간 * target_qty)
    enqueued_at: str = field(default_factory=lambda: datetime.now().strftime("%Y-%m-%d %H:%M"))
    started_at: Optional[str] = None    # NULL이면 WAITING
    finished_at: Optional[str] = None   # started_at + total_production_time

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> "ProductionQueue":
        return cls(**data)
