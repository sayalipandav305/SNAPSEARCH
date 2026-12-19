from fastapi import APIRouter, Depends, HTTPException, status
from pymongo.errors import DuplicateKeyError

from backend.app.api.deps import get_current_user
from backend.app.core.security import (
    create_access_token,
    hash_password,
    verify_password
)
from backend.app.models.user import UserDocument
from backend.app.repositories.user_repository import UserRepository
from backend.app.schemas.user import (
    UserRegister,
    UserLogin,
    UserResponse,
    TokenResponse
)

router = APIRouter()


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED
)
def register(data: UserRegister):
    repository = UserRepository()

    user = UserDocument(
        email=data.email,
        password_hash=hash_password(data.password)
    )

    try:
        user_id = repository.create(user)
    except DuplicateKeyError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists."
        )

    return UserResponse(
        id=str(user_id),
        email=user.email,
        is_active=user.is_active
    )


@router.post("/login", response_model=TokenResponse)
def login(data: UserLogin):
    repository = UserRepository()
    user = repository.find_by_email(data.email)

    if (
        not user
        or not user.get("is_active", False)
        or not verify_password(
            data.password,
            user["password_hash"]
        )
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password."
        )

    token = create_access_token(str(user["_id"]))

    return TokenResponse(access_token=token)


@router.get("/me", response_model=UserResponse)
def me(user=Depends(get_current_user)):
    return UserResponse(
        id=str(user["_id"]),
        email=user["email"],
        is_active=user["is_active"]
    )
