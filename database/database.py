import os
from dotenv import load_dotenv
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from database.models import Base, User, User_CV
from database.scheme import UserUpdate, CV_Create
from typing import Union, Optional

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

engine = create_async_engine(
    DATABASE_URL,
    echo=True,
    pool_size=5,
    max_overflow=10,
)

async_session_maker = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False,
    autocommit=False,
)


async def get_db():
    async with async_session_maker() as session:
        try:
            yield session
        finally:
            await session.close()


# ── User helpers ────────────────────────────────────────────────

class User_Table:

    @staticmethod
    async def get_users(db: AsyncSession):
        result = await db.execute(select(User))
        return result.scalars().all()

    @staticmethod
    async def get_user(identifier: Union[int, str], db: AsyncSession) -> Optional[User]:
        """Fetch by id (int) or email (str)."""
        query = select(User)
        if isinstance(identifier, int):
            query = query.where(User.id == identifier)
        elif isinstance(identifier, str):
            query = query.where(User.email == identifier)
        else:
            raise TypeError("Identifier must be int (id) or str (email)")
        result = await db.execute(query)
        return result.scalar_one_or_none()

    @staticmethod
    async def update_user(user: User, data: UserUpdate, db: AsyncSession) -> User:
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(user, field, value)
        await db.commit()
        await db.refresh(user)
        return user

    @staticmethod
    def user_to_text(user: User) -> str:
        birth = user.birth_date.strftime("%d.%m.%Y") if user.birth_date else "не указана"
        return (
            f"ID: {user.id}\n"
            f"ФИО: {user.FIO or 'нет'}\n"
            f"Номер телефона: {user.phone_number or 'нет'}\n"
            f"Образование: {user.education or 'не указано'}\n"
            f"Достижения: {user.achivments or 'не указано'}\n"
            f"Почта: {user.email or 'не указано'}\n"
            f"Вебсайты и контактная информация: {user.websites or 'не указано'}\n"
            f"Дата рождения: {birth}\n"
        )

    @staticmethod
    async def get_user_as_str(user_id: int, db: AsyncSession) -> str:
        user = await User_Table.get_user(user_id, db)
        return User_Table.user_to_text(user)


# ── CV helpers ──────────────────────────────────────────────────

class CV_Table:

    @staticmethod
    async def add_cv(user_id: int, cv_data: CV_Create, db: AsyncSession) -> User_CV:
        user = await User_Table.get_user(user_id, db)
        if not user:
            raise ValueError(f"User with id {user_id} not found")

        db_user_cv = User_CV(
            name=cv_data.name,
            skills=cv_data.skills,
            user_id=user_id,
            user=user,
            city=cv_data.city,
            experience=cv_data.experience,
        )
        db.add(db_user_cv)
        await db.commit()
        await db.refresh(db_user_cv)
        return db_user_cv

    @staticmethod
    async def get_user_cvs(user_id: int, db: AsyncSession):
        result = await db.execute(select(User_CV).where(User_CV.user_id == user_id))
        return result.scalars().all()

    @staticmethod
    async def get_user_cv(user_id: int, cv_id: int, db: AsyncSession) -> Optional[User_CV]:
        result = await db.execute(
            select(User_CV).where(User_CV.user_id == user_id, User_CV.id == cv_id)
        )
        return result.scalar_one_or_none()

    @staticmethod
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
