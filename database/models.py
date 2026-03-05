from sqlalchemy import Column, Integer, String, ForeignKey, Date, JSON
from sqlalchemy.orm import relationship, DeclarativeBase, Mapped

class Base(DeclarativeBase):
    pass

class Telegram_User(Base):
    __tablename__ = "telegram_users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, index=True)
    FIO = Column(String)
    phone_number = Column(String)
    education = Column(String)
    birth_date = Column(Date)
    achivments = Column(JSON)
    email = Column(String)
    websites = Column(JSON)
    
class User_CV(Base):
    __tablename__ = "user_cv"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("telegram_users.id"), index=True)
    user = relationship("Telegram_User")
    name = Column(String)
    skills = Column(JSON)
    city = Column(String)
    experience = Column(JSON)

    



