from sqlalchemy import Column, Integer, String, ForeignKey, Date, JSON, DateTime, func
from sqlalchemy.orm import relationship, DeclarativeBase


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, nullable=False, index=True)
    password_hash = Column(String, nullable=False)
    FIO = Column(String)
    phone_number = Column(String)
    education = Column(String)
    birth_date = Column(Date)
    achivments = Column(JSON)
    websites = Column(JSON)
    created_at = Column(DateTime, server_default=func.now())

    cvs = relationship("User_CV", back_populates="user")


class User_CV(Base):
    __tablename__ = "user_cv"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True)
    user = relationship("User", back_populates="cvs")
    name = Column(String)
    skills = Column(JSON)
    city = Column(String)
    experience = Column(JSON)
