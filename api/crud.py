from sqlalchemy.ext.asyncio import AsyncSession
from .models import Analysis

async def save_analysis(db: AsyncSession, data: dict) -> Analysis:
    analysis = Analysis(**data)
    db.add(analysis)
    await db.commit()
    await db.refresh(analysis)
    return analysis

async def get_user_history(db: AsyncSession, user_id: str):
    # достать историю анализов пользователя
    ...