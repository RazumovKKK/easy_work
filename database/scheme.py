from pydantic import BaseModel, ConfigDict
from datetime import date
from typing import List, Optional, Dict

class Tg_User_Base(BaseModel):
    username: str
    birth_date: date
    education: str
    FIO: str
    phone_number: str
    achivments: List[str]
    email: str
    websites: Dict[str, str]

class Tg_User_Create(Tg_User_Base):
    pass

class Tg_User(Tg_User_Base):
    id: int

    class Config:
        orm_mode = True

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

    class Config:
        orm_mode = True