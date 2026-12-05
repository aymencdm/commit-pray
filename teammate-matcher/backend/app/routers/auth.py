"""Authentication endpoints: signup, login, guest access, current user."""

from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy import or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from ..models import User
from ..schemas import LoginRequest, SignupRequest, TokenResponse, UserOut
from ..security import (
    create_access_token,
    enforce_auth_rate_limit,
    get_current_user,
    get_db,
    hash_password,
    verify_password_or_dummy,
)
from ..seed import ensure_guest

router = APIRouter(prefix="/auth", tags=["auth"])


def _token_response(user: User, settings) -> TokenResponse:
    return TokenResponse(
        access_token=create_access_token(user.id, settings),
        user=UserOut.model_validate(user),
    )


@router.post(
    "/signup",
    response_model=TokenResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(enforce_auth_rate_limit)],
)
def signup(payload: SignupRequest, request: Request, db: Session = Depends(get_db)) -> TokenResponse:
    settings = request.app.state.settings

    if (
        db.scalar(
            select(User).where(
                or_(User.email == payload.email, User.username == payload.username)
            )
        )
        is not None
    ):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email or username already registered",
        )

    user = User(
        email=payload.email,
        username=payload.username,
        password_hash=hash_password(payload.password, settings.bcrypt_rounds),
        name=payload.name,
        major=payload.major,
    )
    db.add(user)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email or username already registered",
        ) from None

    db.refresh(user)
    return _token_response(user, settings)


@router.post(
    "/login",
    response_model=TokenResponse,
    dependencies=[Depends(enforce_auth_rate_limit)],
)
def login(payload: LoginRequest, request: Request, db: Session = Depends(get_db)) -> TokenResponse:
    settings = request.app.state.settings
    identifier = payload.login_identifier
    user = db.scalar(
        select(User).where(or_(User.email == identifier, User.username == identifier))
    )

    # Always run bcrypt, even for unknown emails/usernames, to avoid a timing oracle.
    if not verify_password_or_dummy(payload.password, user):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email, username, or password",
        )

    assert user is not None
    if user.is_archived:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is archived",
        )
    return _token_response(user, settings)


@router.post(
    "/guest",
    response_model=TokenResponse,
    dependencies=[Depends(enforce_auth_rate_limit)],
)
def guest(request: Request, db: Session = Depends(get_db)) -> TokenResponse:
    settings = request.app.state.settings
    user = ensure_guest(db, settings)
    return _token_response(user, settings)


@router.get("/me", response_model=UserOut)
def me(current_user: User = Depends(get_current_user)) -> User:
    return current_user
