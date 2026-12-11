import hashlib
import logging
import os
import secrets
import smtplib
from datetime import datetime, timedelta, timezone
from email.message import EmailMessage
from uuid import UUID, uuid4

from fastapi import APIRouter, Depends, HTTPException, Response, status
from fastapi.responses import JSONResponse
from sqlalchemy import select, update
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from ...auth import create_access_token, get_current_user, hash_password, verify_password
from ...database import get_db
from ...models import Branch, PasswordResetToken, Restaurant, User, UserRole
from ...schemas import (
    AuthLogin,
    AuthRegister,
    PasswordChange,
    PasswordResetConfirm,
    PasswordResetRequest,
    ProfileUpdate,
)

router = APIRouter()
logger = logging.getLogger(__name__)


def is_email_unique_violation(error: IntegrityError) -> bool:
    diagnostic = getattr(error.orig, "diag", None)
    constraint_name = getattr(diagnostic, "constraint_name", None)
    if constraint_name is not None:
        return constraint_name == "app_users_email_key"
    return "unique constraint failed: app_users.email" in str(error.orig).casefold()


def log_registration_database_error(error: SQLAlchemyError) -> None:
    original = getattr(error, "orig", error)
    diagnostic = getattr(original, "diag", None)
    logger.error(
        "Account registration database error: type=%s sqlstate=%s constraint=%s",
        type(original).__name__,
        getattr(original, "sqlstate", None),
        getattr(diagnostic, "constraint_name", None),
    )


def send_password_reset_email(email: str, token: str) -> None:
    host = os.getenv("SMTP_HOST")
    username = os.getenv("SMTP_USERNAME")
    password = os.getenv("SMTP_PASSWORD")
    sender = os.getenv("SMTP_FROM")
    if not host or not sender:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="El backend no tiene configurado el envío de correo para recuperación.",
        )

    reset_url = (
        f"{os.getenv('FRONTEND_BASE_URL', 'http://localhost:5173').rstrip('/')}"
        f"/reset-password?token={token}"
    )
    message = EmailMessage()
    message["Subject"] = "Restablece tu contraseña de Brasa ERP"
    message["From"] = sender
    message["To"] = email
    message.set_content(
        "Solicitaste restablecer tu contraseña de Brasa ERP. "
        f"Abre este enlace dentro de 30 minutos: {reset_url}"
    )
    try:
        with smtplib.SMTP(host, int(os.getenv("SMTP_PORT", "587")), timeout=10) as smtp:
            smtp.starttls()
            if username and password:
                smtp.login(username, password)
            smtp.send_message(message)
    except (OSError, smtplib.SMTPException, ValueError) as error:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="No se pudo enviar el correo de recuperación.",
        ) from error

@router.post("/auth/register", status_code=status.HTTP_201_CREATED, response_model=None)
def register(
    payload: AuthRegister,
    db: Session = Depends(get_db),
) -> dict[str, object] | JSONResponse:
    email = str(payload.email).casefold()
    try:
        existing_user_id = db.scalar(select(User.id).where(User.email == email))
        if existing_user_id is not None:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Ya existe una cuenta con ese correo electrónico.",
            )

        user = User(
            id=uuid4(),
            email=email,
            password_hash=hash_password(payload.password),
            display_name=payload.display_name,
        )
        restaurant = Restaurant(id=uuid4(), owner_id=user.id, name=payload.display_name)
        branch = Branch(id=uuid4(), restaurant_id=restaurant.id, name="Sucursal Centro")
        db.add(user)
        db.flush()
        db.add(restaurant)
        db.flush()
        db.add(branch)
        db.flush()
        db.add(UserRole(user_id=user.id, branch_id=branch.id, role="owner"))
        db.commit()
    except IntegrityError as error:
        db.rollback()
        if is_email_unique_violation(error):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Ya existe una cuenta con ese correo electrónico.",
            ) from error
        log_registration_database_error(error)
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "detail": (
                    "No se pudo crear la cuenta por un error de integridad. "
                    "Revisa la terminal del backend."
                )
            },
        )
    except SQLAlchemyError as error:
        db.rollback()
        log_registration_database_error(error)
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={
                "detail": "No se pudo consultar o guardar la cuenta en la base de datos."
            },
        )
    return {
        "access_token": create_access_token(user.id),
        "token_type": "bearer",
        "user": {"id": str(user.id), "email": user.email, "display_name": user.display_name},
    }

@router.post("/auth/login")
def login(payload: AuthLogin, db: Session = Depends(get_db)) -> dict[str, object]:
    user = db.scalar(select(User).where(User.email == str(payload.email).casefold()))
    if user is None or not verify_password(payload.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Correo o contraseña incorrectos.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return {
        "access_token": create_access_token(user.id),
        "token_type": "bearer",
        "user": {"id": str(user.id), "email": user.email, "display_name": user.display_name},
    }

@router.get("/auth/me")
def current_user(
    db: Session = Depends(get_db),
    owner_id: UUID = Depends(get_current_user),
) -> dict[str, str]:
    user = db.get(User, owner_id)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="La cuenta ya no existe.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return {"id": str(user.id), "email": user.email, "display_name": user.display_name}

@router.patch("/auth/profile")
def update_profile(
    payload: ProfileUpdate,
    db: Session = Depends(get_db),
    owner_id: UUID = Depends(get_current_user),
) -> dict[str, str]:
    user = db.get(User, owner_id)
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Cuenta no encontrada.")
    user.display_name = payload.display_name
    db.commit()
    return {"id": str(user.id), "email": user.email, "display_name": user.display_name}

@router.patch("/auth/password", status_code=status.HTTP_204_NO_CONTENT)
def change_password(
    payload: PasswordChange,
    db: Session = Depends(get_db),
    owner_id: UUID = Depends(get_current_user),
) -> Response:
    user = db.get(User, owner_id)
    if user is None or not verify_password(payload.current_password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="La contraseña actual es incorrecta.",
        )
    user.password_hash = hash_password(payload.new_password)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)

@router.post("/auth/password-reset/request")
def request_password_reset(
    payload: PasswordResetRequest,
    db: Session = Depends(get_db),
) -> dict[str, str]:
    user = db.scalar(select(User).where(User.email == str(payload.email).casefold()))
    if user is not None:
        raw_token = secrets.token_urlsafe(32)
        token = PasswordResetToken(
            user_id=user.id,
            token_hash=hashlib.sha256(raw_token.encode("utf-8")).hexdigest(),
            expires_at=datetime.now(timezone.utc) + timedelta(minutes=30),
        )
        db.execute(
            update(PasswordResetToken)
            .where(
                PasswordResetToken.user_id == user.id,
                PasswordResetToken.used_at.is_(None),
            )
            .values(used_at=datetime.now(timezone.utc))
        )
        send_password_reset_email(user.email, raw_token)
        db.add(token)
        db.commit()
    return {"message": "Si el correo está registrado, recibirás instrucciones para recuperar la cuenta."}

@router.post("/auth/password-reset/confirm", status_code=status.HTTP_204_NO_CONTENT)
def confirm_password_reset(
    payload: PasswordResetConfirm,
    db: Session = Depends(get_db),
) -> Response:
    token_hash = hashlib.sha256(payload.token.encode("utf-8")).hexdigest()
    reset_token = db.scalar(
        select(PasswordResetToken)
        .where(
            PasswordResetToken.token_hash == token_hash,
            PasswordResetToken.used_at.is_(None),
        )
        .with_for_update()
    )
    now = datetime.now(timezone.utc)
    expires_at = reset_token.expires_at if reset_token is not None else now
    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)
    if reset_token is None or expires_at <= now:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El enlace no es válido o expiró. Solicita uno nuevo.",
        )
    user = db.get(User, reset_token.user_id)
    if user is None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="La cuenta no existe.")
    user.password_hash = hash_password(payload.new_password)
    reset_token.used_at = now
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
