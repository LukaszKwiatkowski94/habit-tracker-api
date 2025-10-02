from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, func
from sqlalchemy.orm import selectinload
from typing import List, Optional
from datetime import datetime, timedelta
from app.models import User, Habit, CheckIn
from app.schemas import UserCreate, HabitCreate, HabitUpdate, CheckInCreate
from app.auth import get_password_hash

# ===== USER CRUD =====

async def create_user(db: AsyncSession, user: UserCreate) -> User:
    """Create a new user"""
    hashed_password = get_password_hash(user.password)
    db_user = User(
        email=user.email,
        username=user.username,
        hashed_password=hashed_password
    )
    db.add(db_user)
    await db.commit()
    await db.refresh(db_user)
    return db_user

async def get_user_by_email(db: AsyncSession, email: str) -> Optional[User]:
    """Get user by email"""
    result = await db.execute(select(User).where(User.email == email))
    return result.scalar_one_or_none()

async def get_user_by_username(db: AsyncSession, username: str) -> Optional[User]:
    """Get user by username"""
    result = await db.execute(select(User).where(User.username == username))
    return result.scalar_one_or_none()

# ===== HABIT CRUD =====

async def create_habit(db: AsyncSession, habit: HabitCreate, user_id: int) -> Habit:
    """Create a new habit for a user"""
    db_habit = Habit(**habit.model_dump(), user_id=user_id)
    db.add(db_habit)
    await db.commit()
    await db.refresh(db_habit)
    return db_habit

async def get_habits(db: AsyncSession, user_id: int, skip: int = 0, limit: int = 100) -> List[Habit]:
    """Get all habits for a user"""
    result = await db.execute(
        select(Habit)
        .where(Habit.user_id == user_id)
        .offset(skip)
        .limit(limit)
        .order_by(Habit.created_at.desc())
    )
    return result.scalars().all()

async def get_habit(db: AsyncSession, habit_id: int, user_id: int) -> Optional[Habit]:
    """Get a specific habit by ID"""
    result = await db.execute(
        select(Habit).where(and_(Habit.id == habit_id, Habit.user_id == user_id))
    )
    return result.scalar_one_or_none()

async def update_habit(db: AsyncSession, habit_id: int, user_id: int, habit_update: HabitUpdate) -> Optional[Habit]:
    """Update a habit"""
    db_habit = await get_habit(db, habit_id, user_id)
    if not db_habit:
        return None
    
    update_data = habit_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_habit, field, value)
    
    await db.commit()
    await db.refresh(db_habit)
    return db_habit

async def delete_habit(db: AsyncSession, habit_id: int, user_id: int) -> bool:
    """Delete a habit"""
    db_habit = await get_habit(db, habit_id, user_id)
    if not db_habit:
        return False
    
    await db.delete(db_habit)
    await db.commit()
    return True

# ===== CHECK-IN CRUD =====

async def create_check_in(db: AsyncSession, habit_id: int, user_id: int, check_in: CheckInCreate) -> Optional[CheckIn]:
    """Create a check-in for a habit"""
    # Verify habit belongs to user
    db_habit = await get_habit(db, habit_id, user_id)
    if not db_habit:
        return None
    
    # Use current datetime if not provided
    check_in_date = check_in.date if check_in.date else datetime.utcnow()
    
    db_check_in = CheckIn(
        habit_id=habit_id,
        date=check_in_date,
        completed=check_in.completed,
        note=check_in.note
    )
    db.add(db_check_in)
    await db.commit()
    await db.refresh(db_check_in)
    return db_check_in

async def get_check_ins(db: AsyncSession, habit_id: int, user_id: int) -> List[CheckIn]:
    """Get all check-ins for a habit"""
    # Verify habit belongs to user
    db_habit = await get_habit(db, habit_id, user_id)
    if not db_habit:
        return []
    
    result = await db.execute(
        select(CheckIn)
        .where(CheckIn.habit_id == habit_id)
        .order_by(CheckIn.date.desc())
    )
    return result.scalars().all()

async def get_check_ins_by_date_range(
    db: AsyncSession, 
    habit_id: int, 
    user_id: int, 
    start_date: datetime, 
    end_date: datetime
) -> List[CheckIn]:
    """Get check-ins for a habit within a date range"""
    db_habit = await get_habit(db, habit_id, user_id)
    if not db_habit:
        return []
    
    result = await db.execute(
        select(CheckIn)
        .where(
            and_(
                CheckIn.habit_id == habit_id,
                CheckIn.date >= start_date,
                CheckIn.date <= end_date
            )
        )
        .order_by(CheckIn.date.asc())
    )
    return result.scalars().all()