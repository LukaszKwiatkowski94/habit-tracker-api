from pydantic import BaseModel, EmailStr, Field
from datetime import datetime
from typing import Optional, List
from app.models import FrequencyType

# ===== USER SCHEMAS =====

class UserBase(BaseModel):
    email: EmailStr
    username: str

class UserCreate(UserBase):
    password: str = Field(..., min_length=6)

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class User(UserBase):
    id: int
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    email: Optional[str] = None

# ===== HABIT SCHEMAS =====

class HabitBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None
    category: Optional[str] = None
    frequency: FrequencyType = FrequencyType.DAILY

class HabitCreate(HabitBase):
    pass

class HabitUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = None
    category: Optional[str] = None
    frequency: Optional[FrequencyType] = None
    is_active: Optional[bool] = None

class Habit(HabitBase):
    id: int
    is_active: bool
    created_at: datetime
    updated_at: Optional[datetime]
    user_id: int
    
    class Config:
        from_attributes = True

# ===== CHECK-IN SCHEMAS =====

class CheckInBase(BaseModel):
    date: datetime
    completed: bool = True
    note: Optional[str] = None

class CheckInCreate(BaseModel):
    date: Optional[datetime] = None  # If None, use current datetime
    completed: bool = True
    note: Optional[str] = None

class CheckIn(CheckInBase):
    id: int
    habit_id: int
    created_at: datetime
    
    class Config:
        from_attributes = True

# ===== STATISTICS SCHEMAS =====

class HabitStats(BaseModel):
    habit_id: int
    habit_title: str
    current_streak: int
    longest_streak: int
    total_check_ins: int
    success_rate: float  # Percentage
    last_check_in: Optional[datetime]

class DashboardResponse(BaseModel):
    total_habits: int
    active_habits: int
    total_check_ins_today: int
    habits_stats: List[HabitStats]