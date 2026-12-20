from fastapi import APIRouter, Depends, HTTPException, status
from pymongo.errors import DuplicateKeyError
from google.auth.transport import requests as google_requests
from google.oauth2 import id_token

from backend.app.core.config import settings
from backend.app.schemas.user import (
    UserRegister,
    UserLogin,
    UserResponse,
    TokenResponse,
    GoogleAuthRequest,
    GoogleAuthResponse,
)
from backend.app.api.deps import get_current_user
from backend.app.core.security import (
    create_access_token,
    hash_password,
    verify_password,
)
from backend.app.models.user import UserDocument
from backend.app.repositories.user_repository import UserRepository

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
        or not user.get("password_hash")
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

@router.post("/google", response_model=GoogleAuthResponse)
def google_login(data: GoogleAuthRequest):
    if not settings.google_client_id:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Google authentication is not configured."
        )

    # Verify the ID token with Google's servers.
    try:
        google_user = id_token.verify_oauth2_token(
            data.id_token,
            google_requests.Request(),
            settings.google_client_id
        )
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid Google authentication token."
        )

    google_id = google_user.get("sub")
    email = google_user.get("email")
    email_verified = google_user.get("email_verified")

    if not google_id or not email or email_verified is not True:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Google account email is not verified."
        )

    email = email.strip().lower()
    repository = UserRepository()

    # First, look for an existing Google account.
    user = repository.find_by_google_id(google_id)
    is_new_user = False

    if user:
        if not user.get("is_active", False):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="This account is inactive."
            )

    else:
        # Do not silently link an existing password account.
        existing_user = repository.find_by_email(email)

        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=(
                    "An account with this email already exists. "
                    "Please sign in using your existing login method."
                )
            )

        try:
            repository.create_google_user(
                email=email,
                google_id=google_id
                )
            user = repository.find_by_google_id(google_id)
            if not user:
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail="Google account creation could not be verified."
                    )
            is_new_user = True

        except DuplicateKeyError:
            # Handle simultaneous registration attempts safely.
            user = repository.find_by_google_id(google_id)

            if not user:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="An account with this email already exists."
                )

            if not user.get("is_active", False):
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="This account is inactive."
                )

    token = create_access_token(str(user["_id"]))

    return GoogleAuthResponse(
        access_token=token,
        is_new_user=is_new_user,
        email=user["email"]
    )