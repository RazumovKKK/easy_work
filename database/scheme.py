from pydantic import BaseModel, ConfigDict, EmailStr
from datetime import date, datetime
from typing import List, Optional, Dict


# ── Auth schemas ────────────────────────────────────────────────

class RegisterRequest(BaseModel):
    email: EmailStr
    password: str  # plain-text, will be hashed server-side
    FIO: Optional[str] = None
    phone_number: Optional[str] = None


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


# ── User schemas ────────────────────────────────────────────────

class UserBase(BaseModel):
    email: EmailStr
    FIO: Optional[str] = None
    phone_number: Optional[str] = None
    education: Optional[str] = None
    birth_date: Optional[date] = None
    achivments: Optional[List[str]] = None
    websites: Optional[Dict[str, str]] = None


class UserUpdate(BaseModel):
    """Fields that a user can PATCH on their own profile."""
    FIO: Optional[str] = None
    phone_number: Optional[str] = None
    education: Optional[str] = None
    birth_date: Optional[date] = None
    achivments: Optional[List[str]] = None
    websites: Optional[Dict[str, str]] = None


class UserOut(UserBase):
    id: int
    created_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


# ── CV schemas ──────────────────────────────────────────────────

class CV_Base(BaseModel):
    name: str
    skills: List[str]
    city: str
    experience: List[str]


class CV_Create(CV_Base):
    pass


class CV(CV_Base):
    id: int
    user_id: int

    model_config = ConfigDict(from_attributes=True)
