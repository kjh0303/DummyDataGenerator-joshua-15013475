from __future__ import annotations

import argparse
import random
import sys
from datetime import datetime, timedelta

import crud
from models import ORDER_STATUSES

for stream in (sys.stdin, sys.stdout, sys.stderr):
    if hasattr(stream, "reconfigure"):
        stream.reconfigure(encoding="utf-8")

WAFER_TYPES = ["8인치 웨이퍼", "12인치 웨이퍼", "SiC 웨이퍼", "GaN 웨이퍼", "SOI 웨이퍼"]
SAMPLE_SUFFIXES = ["A타입", "B타입", "C타입", "고내열형", "저항형", "표준형"]
CUSTOMERS = ["삼성전자", "SK하이닉스", "DB하이텍", "매그나칩", "TSMC", "네패스"]


def random_timestamp(days_back: int = 14) -> str:
    dt = datetime.now() - timedelta(
        days=random.randint(0, days_back),
        hours=random.randint(0, 23),
        minutes=random.randint(0, 59),
    )
    return dt.strftime("%Y-%m-%d %H:%M")


def generate_samples(count: int) -> None:
    for _ in range(count):
        name = f"{random.choice(WAFER_TYPES)} {random.choice(SAMPLE_SUFFIXES)}"
        sample = crud.create_sample(
            name=name,
            avg_production_time=round(random.uniform(1.0, 6.0), 2),
            yield_rate=round(random.uniform(0.75, 0.99), 2),
            stock_qty=random.randint(0, 1000),
        )
        print(f"[시료 생성] {sample.sample_id} | {sample.name}")


def generate_orders(count: int) -> None:
    samples = crud.list_samples()
    if not samples:
        print("[건너뜀] 등록된 시료가 없어 주문을 생성할 수 없습니다. 먼저 시료를 생성하세요.")
        return

    for _ in range(count):
        sample = random.choice(samples)
        status = random.choice(ORDER_STATUSES)
        reserved_at = random_timestamp()
        decided_at = random_timestamp(7) if status != "RESERVED" else None
        released_at = random_timestamp(3) if status == "RELEASE" else None

        order = crud.create_order(
            sample_id=sample.sample_id,
            customer_name=random.choice(CUSTOMERS),
            quantity=random.randint(10, 500),
            status=status,
            reserved_at=reserved_at,
            decided_at=decided_at,
            released_at=released_at,
        )
        print(f"[주문 생성] {order.order_id} | 시료:{order.sample_id} | {order.status}")


def generate_queue_items(count: int) -> None:
    orders = crud.list_orders()
    if not orders:
        print("[건너뜀] 등록된 주문이 없어 생산큐 항목을 생성할 수 없습니다. 먼저 주문을 생성하세요.")
        return

    for _ in range(count):
        order = random.choice(orders)
        target_qty = random.randint(10, 300)
        total_production_time = round(random.uniform(20.0, 400.0), 1)
        has_started = random.random() < 0.6
        started_at = random_timestamp(5) if has_started else None
        finished_at = random_timestamp(2) if has_started and random.random() < 0.5 else None

        item = crud.create_queue(
            order_id=order.order_id,
            sample_id=order.sample_id,
            target_qty=target_qty,
            total_production_time=total_production_time,
            started_at=started_at,
            finished_at=finished_at,
        )
        print(f"[생산큐 생성] {item.queue_id} | 주문:{item.order_id} | 목표량 {item.target_qty}")


def main() -> None:
    parser = argparse.ArgumentParser(description="CRUD 인터페이스 기반 더미 데이터 생성기")
    parser.add_argument("--samples", type=int, default=5, help="생성할 시료 개수 (기본 5)")
    parser.add_argument("--orders", type=int, default=5, help="생성할 주문 개수 (기본 5)")
    parser.add_argument("--queue", type=int, default=5, help="생성할 생산큐 항목 개수 (기본 5)")
    parser.add_argument("--seed", type=int, default=None, help="랜덤 시드 (재현 가능한 데이터 생성용)")
    args = parser.parse_args()

    if args.seed is not None:
        random.seed(args.seed)

    print(f"더미 데이터 생성 시작 (시료 {args.samples}개, 주문 {args.orders}개, 생산큐 {args.queue}개)")
    generate_samples(args.samples)
    generate_orders(args.orders)
    generate_queue_items(args.queue)
    print("\n더미 데이터 생성 완료.")


if __name__ == "__main__":
    main()
