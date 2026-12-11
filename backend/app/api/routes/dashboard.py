from datetime import datetime, timedelta, timezone
from decimal import Decimal
from uuid import UUID

from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from ...auth import get_current_user
from ...database import get_db
from ...models import Order, Payment, Product
from ...schemas import (
    DashboardHourSummary,
    DashboardLowStockProduct,
    DashboardSummary,
    DashboardTopProduct,
    OrderItem,
)
from ..dependencies import find_user_branch

router = APIRouter()


def local_hour(value: datetime) -> int:
    if value.tzinfo is None:
        value = value.replace(tzinfo=timezone.utc)
    return value.astimezone().hour


@router.get("/api/dashboard/summary", response_model=DashboardSummary)
def get_dashboard_summary(
    db: Session = Depends(get_db),
    owner_id: UUID = Depends(get_current_user),
) -> DashboardSummary:
    branch_id = find_user_branch(db, owner_id)
    now = datetime.now().astimezone()
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    tomorrow_start = today_start + timedelta(days=1)
    database_today_start = today_start.astimezone(timezone.utc)
    database_tomorrow_start = tomorrow_start.astimezone(timezone.utc)

    today_orders = list(
        db.scalars(
            select(Order).where(
                Order.branch_id == branch_id,
                Order.created_at >= database_today_start,
                Order.created_at < database_tomorrow_start,
            )
        ).all()
    )
    payments_today = list(
        db.scalars(
            select(Payment).where(
                Payment.branch_id == branch_id,
                Payment.created_at >= database_today_start,
                Payment.created_at < database_tomorrow_start,
            )
        ).all()
    )

    active_orders = db.scalar(
        select(func.count(Order.id)).where(
            Order.branch_id == branch_id,
            Order.status.in_(("Pendiente", "Preparando", "Lista")),
        )
    )
    active_products = db.scalar(
        select(func.count(Product.id)).where(
            Product.owner_id == owner_id,
            Product.is_active.is_(True),
        )
    )
    low_stock_filter = (
        Product.owner_id == owner_id,
        Product.is_active.is_(True),
        Product.stock <= Product.min_stock,
    )
    low_stock_count = db.scalar(
        select(func.count(Product.id)).where(*low_stock_filter)
    )
    low_stock_products = db.scalars(
        select(Product)
        .where(*low_stock_filter)
        .order_by(Product.stock, Product.name)
        .limit(3)
    ).all()

    hourly_sales = {hour: Decimal("0.00") for hour in range(24)}
    hourly_orders = {hour: 0 for hour in range(24)}
    for order in today_orders:
        hourly_orders[local_hour(order.created_at)] += 1

    for payment in payments_today:
        hourly_sales[local_hour(payment.created_at)] += payment.amount

    paid_sales = sum(
        (payment.amount for payment in payments_today),
        start=Decimal("0.00"),
    )
    paid_orders = len(payments_today)
    average_ticket = (
        (paid_sales / paid_orders).quantize(Decimal("0.01"))
        if paid_orders > 0
        else Decimal("0.00")
    )

    product_totals: dict[int, tuple[str, int, Decimal]] = {}
    paid_order_ids = {payment.order_id for payment in payments_today}
    for order in today_orders:
        if order.id not in paid_order_ids or order.status == "Cancelada":
            continue
        for raw_item in order.items:
            item = OrderItem.model_validate(raw_item)
            previous = product_totals.get(
                item.productId,
                (item.name, 0, Decimal("0.00")),
            )
            product_totals[item.productId] = (
                item.name,
                previous[1] + item.quantity,
                previous[2] + item.price * item.quantity,
            )

    top_products = [
        DashboardTopProduct(
            product_id=product_id,
            name=name,
            quantity=quantity,
            revenue=revenue,
        )
        for product_id, (name, quantity, revenue) in sorted(
            product_totals.items(),
            key=lambda entry: (entry[1][1], entry[1][2]),
            reverse=True,
        )[:5]
    ]

    return DashboardSummary(
        orders_today=len(today_orders),
        active_orders=int(active_orders or 0),
        delivered_orders_today=sum(
            order.status == "Entregada" for order in today_orders
        ),
        paid_orders_today=paid_orders,
        paid_sales_today=paid_sales,
        average_ticket_today=average_ticket,
        active_products=int(active_products or 0),
        low_stock_count=int(low_stock_count or 0),
        hourly_activity=[
            DashboardHourSummary(
                hour=f"{hour:02d}:00",
                sales=hourly_sales[hour],
                orders=hourly_orders[hour],
            )
            for hour in range(24)
        ],
        low_stock_products=[
            DashboardLowStockProduct(
                id=product.id,
                name=product.name,
                stock=product.stock,
                min_stock=product.min_stock,
            )
            for product in low_stock_products
        ],
        top_products=top_products,
    )
