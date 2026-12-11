from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..models import UserRole


def find_user_branch(db: Session, owner_id: UUID) -> UUID:
    branch_id = db.scalar(
        select(UserRole.branch_id)
        .where(UserRole.user_id == owner_id)
        .order_by(UserRole.id)
        .limit(1)
    )
    if branch_id is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No hay una sucursal asociada a esta cuenta.",
        )
    return branch_id
