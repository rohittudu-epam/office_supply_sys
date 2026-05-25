import bcrypt
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from services.auth.models import User, Role
from services.auth.schemas import UserRegister
from shared.auth import create_access_token, create_refresh_token, decode_token


async def register_user(session: AsyncSession, data: UserRegister) -> User:
    existing = await session.execute(
        select(User).where((User.username == data.username) | (User.email == data.email))
    )
    if existing.scalar_one_or_none():
        raise ValueError("Username or email already exists")

    hashed = bcrypt.hashpw(data.password.encode(), bcrypt.gensalt()).decode()
    role = Role.ADMIN if data.role == "admin" else Role.EMPLOYEE

    user = User(
        username=data.username,
        email=data.email,
        hashed_password=hashed,
        role=role,
    )
    session.add(user)
    await session.commit()
    await session.refresh(user)
    return user


async def authenticate_user(session: AsyncSession, username: str, password: str) -> User:
    result = await session.execute(select(User).where(User.username == username))
    user = result.scalar_one_or_none()
    if not user or not bcrypt.checkpw(password.encode(), user.hashed_password.encode()):
        raise ValueError("Invalid credentials")
    return user


def generate_tokens(user: User) -> dict:
    payload = {"sub": str(user.id), "username": user.username, "role": user.role.value}
    return {
        "access_token": create_access_token(payload),
        "refresh_token": create_refresh_token(payload),
    }


def refresh_access_token(refresh_token: str) -> dict:
    data = decode_token(refresh_token)
    if data.get("type") != "refresh":
        raise ValueError("Invalid token type")
    payload = {"sub": data["sub"], "username": data["username"], "role": data["role"]}
    return {
        "access_token": create_access_token(payload),
        "refresh_token": create_refresh_token(payload),
    }
