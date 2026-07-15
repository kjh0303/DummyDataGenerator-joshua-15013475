from __future__ import annotations

from pathlib import Path
from typing import Optional

from models import Order, ProductionQueue, Sample
from repository import JsonRepository

DATA_DIR = Path(__file__).parent / "data"

sample_repo = JsonRepository(DATA_DIR / "samples.json", Sample, "sample_id")
order_repo = JsonRepository(DATA_DIR / "orders.json", Order, "order_id")
queue_repo = JsonRepository(DATA_DIR / "production_queue.json", ProductionQueue, "queue_id")


# ---- 시료(Sample) CRUD -------------------------------------------------
def create_sample(name: str, avg_production_time: float, yield_rate: float, stock_qty: int) -> Sample:
    sample = Sample(
        sample_id="",
        name=name,
        avg_production_time=avg_production_time,
        yield_rate=yield_rate,
        stock_qty=stock_qty,
    )
    return sample_repo.create(sample)


def get_sample(sample_id: str) -> Optional[Sample]:
    return sample_repo.get(sample_id)


def list_samples() -> list[Sample]:
    return sample_repo.list_all()


def update_sample(sample_id: str, **changes) -> Optional[Sample]:
    return sample_repo.update(sample_id, **changes)


def delete_sample(sample_id: str) -> bool:
    if any(o.sample_id == sample_id for o in order_repo.list_all()):
        raise ValueError(f"시료({sample_id})를 참조하는 주문이 있어 삭제할 수 없습니다.")
    return sample_repo.delete(sample_id)


# ---- 주문(Order) CRUD ---------------------------------------------------
def create_order(
    sample_id: str,
    customer_name: str,
    quantity: int,
    status: str = "RESERVED",
    reserved_at: Optional[str] = None,
    decided_at: Optional[str] = None,
    released_at: Optional[str] = None,
) -> Order:
    if not sample_repo.exists(sample_id):
        raise ValueError(f"존재하지 않는 시료ID입니다: {sample_id}")
    kwargs = dict(
        order_id="",
        sample_id=sample_id,
        customer_name=customer_name,
        quantity=quantity,
        status=status,
        decided_at=decided_at,
        released_at=released_at,
    )
    if reserved_at is not None:
        kwargs["reserved_at"] = reserved_at
    order = Order(**kwargs)
    return order_repo.create(order)


def get_order(order_id: str) -> Optional[Order]:
    return order_repo.get(order_id)


def list_orders() -> list[Order]:
    return order_repo.list_all()


def update_order(order_id: str, **changes) -> Optional[Order]:
    return order_repo.update(order_id, **changes)


def delete_order(order_id: str) -> bool:
    if any(q.order_id == order_id for q in queue_repo.list_all()):
        raise ValueError(f"주문({order_id})을 참조하는 생산큐 항목이 있어 삭제할 수 없습니다.")
    return order_repo.delete(order_id)


# ---- 생산큐(ProductionQueue) CRUD -----------------------------------------
def create_queue(
    order_id: str,
    sample_id: str,
    target_qty: int,
    total_production_time: float,
    enqueued_at: Optional[str] = None,
    started_at: Optional[str] = None,
    finished_at: Optional[str] = None,
) -> ProductionQueue:
    if not order_repo.exists(order_id):
        raise ValueError(f"존재하지 않는 주문번호입니다: {order_id}")
    if not sample_repo.exists(sample_id):
        raise ValueError(f"존재하지 않는 시료ID입니다: {sample_id}")
    kwargs = dict(
        queue_id="",
        order_id=order_id,
        sample_id=sample_id,
        target_qty=target_qty,
        total_production_time=total_production_time,
        started_at=started_at,
        finished_at=finished_at,
    )
    if enqueued_at is not None:
        kwargs["enqueued_at"] = enqueued_at
    queue_item = ProductionQueue(**kwargs)
    return queue_repo.create(queue_item)


def get_queue(queue_id: str) -> Optional[ProductionQueue]:
    return queue_repo.get(queue_id)


def list_queues() -> list[ProductionQueue]:
    return queue_repo.list_all()


def update_queue(queue_id: str, **changes) -> Optional[ProductionQueue]:
    return queue_repo.update(queue_id, **changes)


def delete_queue(queue_id: str) -> bool:
    return queue_repo.delete(queue_id)
