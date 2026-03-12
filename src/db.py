from collections.abc import AsyncGenerator
from sqlalchemy import Column, String, Text, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID as PgUUID
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase, relationship
from sqlalchemy.sql import func
from fastapi_users_db_sqlalchemy import SQLAlchemyBaseUserTableUUID
import uuid

DATABASE_URL = "postgresql+asyncpg://postgres:123456d@localhost:5432/snapit"


class Base(DeclarativeBase):
    pass


class User(SQLAlchemyBaseUserTableUUID, Base):
    """User account — managed by FastAPI Users."""
    posts = relationship("Post", back_populates="owner", lazy="selectin")


class Post(Base):
    __tablename__ = "posts"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    caption = Column(Text, nullable=True)
    image_url = Column(String, nullable=True)          # ImageKit CDN URL
    imagekit_file_id = Column(String, nullable=True)   # ImageKit file ID (needed for deletion)
    media_type = Column(String(36), nullable=True, default="image")
    file_name = Column(String, nullable=True)
    created_at = Column(DateTime(timezone=True), default=func.now())

    # ── Owner (foreign key to users table) ──
    owner_id = Column(
        PgUUID(as_uuid=True),
        ForeignKey("user.id", ondelete="CASCADE"),
        nullable=True,
    )
    owner = relationship("User", back_populates="posts")


engine = create_async_engine(DATABASE_URL)
async_session_maker = async_sessionmaker(engine, expire_on_commit=False)


async def create_db():
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)

async def get_async_session() -> AsyncGenerator[AsyncSession, None]:
    async with async_session_maker() as session:
        yield session