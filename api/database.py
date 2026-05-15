from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase

from config import settings

engine = create_async_engine(settings.DATABASE_URL)


class Base(DeclarativeBase):
    pass

# async_sessionmaker вместо sessionmaker:
async_session = async_sessionmaker(
    engine,
    expire_on_commit=False
)

async def get_db():
    async with async_session() as session:
        yield session


async def init_models():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)