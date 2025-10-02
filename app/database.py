from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import declarative_base
from app.config import settings

# Creating the async engine
engine = create_async_engine(
    settings.database_url,
    echo=True,  # Set to True for SQL query logging
    future=True
)

# Session maker
async_session_maker = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False
)

# Base class for models
Base = declarative_base()

# Dependency for getting session in endpoints
async def get_db():
    async with async_session_maker() as session:
        try:
            yield session
        finally:
            await session.close()