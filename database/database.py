import os
from dotenv import load_dotenv
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from database.models import Base, Telegram_User, User_CV
from database.scheme import Tg_User, Tg_User_Create, CV, CV_Create
from typing import overload, Union, Optional


load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

engine = create_async_engine(
    DATABASE_URL, 
    echo=True,
    pool_size=5,
    max_overflow=10
)

async_session_maker = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False,
    autocommit=False
)

async def get_db():
    async with async_session_maker() as session:
        try:
            yield session
        finally:
            await session.close()

#Base.metadata.create_all

class User_Table:

    @staticmethod
    async def add_user(user_data: Tg_User_Create, db: AsyncSession) -> Telegram_User:

        db_tg_user = Telegram_User(
            username=user_data.username, 
            birth_date=user_data.birth_date, 
            education=user_data.education,
            phone_number=user_data.phone_number,
            FIO=user_data.FIO,
            achivments=user_data.achivments,
            email=user_data.email,
            websites=user_data.websites

        )

        db.add(db_tg_user)
        await db.commit()
        await db.refresh(db_tg_user)

        return db_tg_user
    
    @staticmethod
    async def get_users(db: AsyncSession):
        result = await db.execute(select(Telegram_User))
        users = result.scalars().all()
        return users
    
    @overload
    @staticmethod
    async def get_user(user_id: int, db: AsyncSession) -> Telegram_User:
        result = await db.execute(
        select(Telegram_User).where(Telegram_User.id == user_id)
    )
        user = result.scalar_one_or_none()
        return user
    
    @overload
    @staticmethod
    async def get_user(username: str, db: AsyncSession) -> Telegram_User:
        result = await db.execute(
        select(Telegram_User).where(Telegram_User.username == username)
    )
        user = result.scalar_one_or_none()
        return user

    @staticmethod
    async def get_user(identifier: Union[int, str], db: AsyncSession) -> Telegram_User:
        
        query = select(Telegram_User)
        
        if isinstance(identifier, int):
            query = query.where(Telegram_User.id == identifier)
        elif isinstance(identifier, str):
            query = query.where(Telegram_User.username == identifier)
        else:
            raise TypeError("Аргумент должен быть int (id) или str (username)")

        result = await db.execute(query)
        return result.scalar_one_or_none()
    
    def user_to_text(user: Telegram_User) -> str:
        birth = user.birth_date.strftime("%d.%m.%Y") if user.birth_date else "не указана"
        
        return (f"ID: {user.id}\n"
                f"ФИО: {user.FIO or 'нет'}\n"
                f"Номер телефона: {user.phone_number or 'нет'}\n"
                f"Образование: {user.education or 'не указано'}\n"
                f"Достижения: {user.achivments or 'не указано'}\n"
                f"Почта: {user.email or 'не указано'}\n"
                f"Вебсайты и контактная информация: {user.websites or 'не указано'}\n"
                f"Дата рождения: {birth}\n")
    
    @staticmethod
    async def get_user_as_str(user_id: int, db: AsyncSession) -> str:
       user = await User_Table.get_user(user_id, db)
       return User_Table.user_to_text(user)
    
    
    
    
    

class CV_Table:

    @staticmethod
    async def add_cv(user_id: int, cv_data: CV_Create, db: AsyncSession) -> User_CV:
        user = await User_Table.get_user(user_id, db)
        
        if not user:
            raise ValueError(f"User with id {cv_data.user_id} not found")
        
        db_user_cv = User_CV(
            name=cv_data.name,
            skills=cv_data.skills,
            user_id=user_id,
            user=user,
            city=cv_data.city,
            experience=cv_data.experience

        )
        
        db.add(db_user_cv)
        await db.commit()
        await db.refresh(db_user_cv) 
        
        return db_user_cv
    
    @staticmethod
    async def get_user_cvs(user_id: int, db: AsyncSession):
        result = await db.execute(
            select(User_CV).where(User_CV.user_id == user_id)
        )
        user_cvs = result.scalars().all()
        return user_cvs
    
    @staticmethod
    async def get_user_cv(user_id: int, cv_id: int, db: AsyncSession) -> User_CV:
        result = await db.execute(
            select(User_CV).where(User_CV.user_id == user_id, User_CV.id == cv_id)
        )
        user_cv = result.scalar_one_or_none()
        return user_cv
    
    def user_cv_to_text(cv: User_CV) -> str:
        
        lines = [
            f"Резюме ID: {cv.id}",
            f"Название вакансии: {cv.name or 'не указано'}",
            f"Мои навыки: {cv.skills or 'не указано'}",
            f"Город: {cv.city or 'не указано'}",
            f"Опыт: {cv.experience or 'не указано'}",
        ]
        
        if cv.skills:
            if isinstance(cv.skills, list):
                skills_str = ", ".join(cv.skills)
            elif isinstance(cv.skills, dict):
                skills_str = ", ".join(f"{k}: {v}" for k, v in cv.skills.items())
            else:
                skills_str = str(cv.skills)  
            lines.append(f"Навыки: {skills_str}")
        else:
            lines.append("Навыки: не указаны")
        
        return "\n".join(lines)
    
    @staticmethod
    async def get_user_cv_str(user_id: int, cv_id: int, db: AsyncSession) -> str:
        cv = await CV_Table.get_user_cv(user_id, cv_id, db)
        return CV_Table.user_cv_to_text(cv)
    
    
    

        








