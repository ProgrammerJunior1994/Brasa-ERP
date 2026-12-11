from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from ...auth import get_current_user
from ...database import get_db
from ...models import Client
from ...schemas import ClientCreate, ClientOut, ClientUpdate

router = APIRouter()

def find_client(db: Session, client_id: int, owner_id: UUID) -> Client:
    client = db.scalar(
        select(Client).where(Client.id == client_id, Client.owner_id == owner_id)
    )
    if client is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Cliente no encontrado.")
    return client

@router.get("/api/clients", response_model=list[ClientOut])
def list_clients(
    q: str | None = Query(default=None, max_length=160),
    db: Session = Depends(get_db),
    owner_id: UUID = Depends(get_current_user),
) -> list[Client]:
    statement = select(Client).where(Client.owner_id == owner_id)
    if q is not None and q.strip():
        search = f"%{q.strip()}%"
        statement = statement.where(
            Client.full_name.ilike(search)
            | Client.email.ilike(search)
            | Client.phone.ilike(search)
        )
    return list(db.scalars(statement.order_by(func.lower(Client.full_name))).all())

@router.post("/api/clients", response_model=ClientOut, status_code=status.HTTP_201_CREATED)
def create_client(
    payload: ClientCreate,
    db: Session = Depends(get_db),
    owner_id: UUID = Depends(get_current_user),
) -> Client:
    client = Client(owner_id=owner_id, **payload.model_dump())
    db.add(client)
    db.commit()
    db.refresh(client)
    return client

@router.patch("/api/clients/{client_id}", response_model=ClientOut)
def update_client(
    client_id: int,
    payload: ClientUpdate,
    db: Session = Depends(get_db),
    owner_id: UUID = Depends(get_current_user),
) -> Client:
    client = find_client(db, client_id, owner_id)
    for field, value in payload.model_dump(exclude_unset=True).items():
        if field == "email" and value is not None:
            value = str(value)
        setattr(client, field, value)
    db.commit()
    db.refresh(client)
    return client

@router.delete("/api/clients/{client_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_client(
    client_id: int,
    db: Session = Depends(get_db),
    owner_id: UUID = Depends(get_current_user),
) -> Response:
    client = find_client(db, client_id, owner_id)
    db.delete(client)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
