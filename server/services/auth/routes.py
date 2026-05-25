from fastapi import APIRouter, HTTPException, status
from services.auth.schemas import UserRegister, UserLogin, TokenResponse, UserResponse, RefreshRequest
from services.auth.service import register_user, authenticate_user, generate_tokens, refresh_access_token
from services.auth.database import get_session

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
async def register(data: UserRegister):
    async with get_session() as session:
        try:
            user = await register_user(session, data)
        except ValueError as e:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e))
        tokens = generate_tokens(user)
        return TokenResponse(
            access_token=tokens["access_token"],
            refresh_token=tokens["refresh_token"],
            user=UserResponse.model_validate(user),
        )


@router.post("/login", response_model=TokenResponse)
async def login(data: UserLogin):
    async with get_session() as session:
        try:
            user = await authenticate_user(session, data.username, data.password)
        except ValueError:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
        tokens = generate_tokens(user)
        return TokenResponse(
            access_token=tokens["access_token"],
            refresh_token=tokens["refresh_token"],
            user=UserResponse.model_validate(user),
        )


@router.post("/refresh", response_model=TokenResponse)
async def refresh(data: RefreshRequest):
    try:
        tokens = refresh_access_token(data.refresh_token)
    except Exception:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token")
    return TokenResponse(
        access_token=tokens["access_token"],
        refresh_token=tokens["refresh_token"],
        user=UserResponse(
            id="00000000-0000-0000-0000-000000000000",
            username="",
            email="",
            role="",
            created_at="2000-01-01T00:00:00Z",
        ),
    )
