"""
User authentication configuration using FastAPI Users.

Provides:
- JWT-based authentication (Bearer token)
- User registration, login, and logout
- Current user dependency for protecting routes
"""

import uuid
from typing import AsyncGenerator

from fastapi import Depends
from fastapi_users import FastAPIUsers, UUIDIDMixin, BaseUserManager
from fastapi_users.authentication import (
    AuthenticationBackend,
    BearerTransport,
    JWTStrategy,
)
from fastapi_users_db_sqlalchemy import SQLAlchemyUserDatabase
from sqlalchemy.ext.asyncio import AsyncSession

from .db import User, get_async_session

# ── Secret key for JWT signing ──────────────────────────────────────
# In production, load this from an environment variable!
import os
SECRET = os.getenv("AUTH_SECRET", "CHANGE-ME-TO-A-REAL-SECRET-KEY")


# ── User database adapter ───────────────────────────────────────────

async def get_user_db(
    session: AsyncSession = Depends(get_async_session),
) -> AsyncGenerator[SQLAlchemyUserDatabase, None]:
    yield SQLAlchemyUserDatabase(session, User)


# ── User manager ────────────────────────────────────────────────────

class UserManager(UUIDIDMixin, BaseUserManager[User, uuid.UUID]):
    reset_password_token_secret = SECRET
    verification_token_secret = SECRET

    async def on_after_register(self, user: User, request=None):
        print(f"✅ User {user.email} (id={user.id}) registered.")


async def get_user_manager(
    user_db: SQLAlchemyUserDatabase = Depends(get_user_db),
) -> AsyncGenerator[UserManager, None]:
    yield UserManager(user_db)


# ── Auth backend (JWT + Bearer) ─────────────────────────────────────

bearer_transport = BearerTransport(tokenUrl="/auth/login")


def get_jwt_strategy() -> JWTStrategy:
    return JWTStrategy(secret=SECRET, lifetime_seconds=3600)  # 1-hour tokens


auth_backend = AuthenticationBackend(
    name="jwt",
    transport=bearer_transport,
    get_strategy=get_jwt_strategy,
)

# ── FastAPIUsers instance ───────────────────────────────────────────

fastapi_users = FastAPIUsers[User, uuid.UUID](
    get_user_manager,
    [auth_backend],
)

# ── Handy dependencies for route protection ─────────────────────────

current_active_user = fastapi_users.current_user(active=True)
