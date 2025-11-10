from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import declarative_base
from sqlalchemy.ext.asyncio import AsyncEngine

import asyncio

# Use asyncpg driver
db_url = "postgresql+asyncpg://postgres:jn6ft3yb@localhost:5433/smart_save"

# Create an async engine
engine: AsyncEngine = create_async_engine(db_url, echo=True)



# Create an async sessionmaker
AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    expire_on_commit=False,
    class_=AsyncSession,
    autoflush=False,
    autocommit=False
)

# Base class for models
Base = declarative_base()


# Dependency to be used in FastAPI endpoints
async def get_users_db():
    async with AsyncSessionLocal() as session:
        yield session

