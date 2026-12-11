from decimal import Decimal
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from ...auth import get_current_user
from ...database import get_db
from ...models import Order, Payment, User
from ...schemas import OrderCreate, PaymentCreate
from ..dependencies import find_user_branch

router = APIRouter()

def order_response(order: Order) -> dict[str, object]:
    return {
        "id": order.id,
        "items": order.items,
        "table": order.table_label,
        "waiter": order.waiter,
        "status": order.status,
        "created_at": order.created_at,
        "paid": order.paid,
    }

def find_order_for_user(db: Session, order_id: int, owner_id: UUID) -> Order:
    branch_id = find_user_branch(db, owner_id)
    order = db.scalar(
        select(Order)
        .where(Order.id == order_id, Order.branch_id == branch_id)
        .with_for_update()
    )
    if order is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Comanda no encontrada.")
    return order

@router.get("/api/orders")
def list_orders(
    db: Session = Depends(get_db),
    owner_id: UUID = Depends(get_current_user),
) -> list[dict[str, object]]:
    branch_id = find_user_branch(db, owner_id)
    orders = db.scalars(
        select(Order)
        .where(Order.branch_id == branch_id)
        .order_by(Order.created_at.desc(), Order.id.desc())
        .limit(100)
    ).all()
    return [order_response(order) for order in orders]

@router.post("/api/orders", status_code=status.HTTP_201_CREATED)
def create_order(
    payload: OrderCreate,
    db: Session = Depends(get_db),
    owner_id: UUID = Depends(get_current_user),
) -> dict[str, object]:
    branch_id = find_user_branch(db, owner_id)
    user = db.get(User, owner_id)
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Cuenta no encontrada.")
    order = Order(
        branch_id=branch_id,
        created_by=owner_id,
        table_label=payload.table,
        waiter=user.display_name,
        items=[item.model_dump(mode="json") for item in payload.items],
        status="Pendiente",
        paid=False,
    )
    db.add(order)
    db.commit()
    db.refresh(order)
    return order_response(order)

@router.post("/api/orders/{order_id}/advance")
def advance_order(
    order_id: int,
    db: Session = Depends(get_db),
    owner_id: UUID = Depends(get_current_user),
) -> dict[str, object]:
    order = find_order_for_user(db, order_id, owner_id)
    transitions = {"Pendiente": "Preparando", "Preparando": "Lista", "Lista": "Entregada"}
    next_status = transitions.get(order.status)
    if next_status is None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="La comanda no puede avanzar desde su estado actual.",
        )
    order.status = next_status
    db.commit()
    db.refresh(order)
    return order_response(order)

@router.post("/api/orders/{order_id}/payment")
def pay_order(
    order_id: int,
    payload: PaymentCreate,
    db: Session = Depends(get_db),
    owner_id: UUID = Depends(get_current_user),
) -> dict[str, object]:
    order = find_order_for_user(db, order_id, owner_id)
    if order.paid or order.status == "Cancelada":
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="La comanda ya está pagada o cancelada.",
        )
    amount = sum(
        (
            Decimal(str(item["price"])) * int(item["quantity"])
            for item in order.items
        ),
        Decimal("0"),
    )
    db.add(
        Payment(
            order_id=order.id,
            branch_id=order.branch_id,
            amount=amount,
            payment_method=payload.payment_method,
            collected_by=owner_id,
        )
    )
    order.paid = True
    db.commit()
    db.refresh(order)
    return order_response(order)

@router.post("/api/orders/{order_id}/cancel")
def cancel_order(
    order_id: int,
    db: Session = Depends(get_db),
    owner_id: UUID = Depends(get_current_user),
) -> dict[str, object]:
    order = find_order_for_user(db, order_id, owner_id)
    if order.paid:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="No se puede cancelar una comanda pagada.",
        )
    order.status = "Cancelada"
    db.commit()
    db.refresh(order)
    return order_response(order)
