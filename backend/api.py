from fastapi import FastAPI, Depends, Response, WebSocket, WebSocketDisconnect
from sqlalchemy.ext.asyncio import AsyncSession

from database.database import get_db, User_Table, engine, Base, CV_Table
from database.models import User_CV, Telegram_User
from database.scheme import Tg_User_Create, CV_Create, Tg_User, CV
from llm.yandex_llm import Yandex_LLM
from pdf.create_pdf import CV_PDF
from typing import List
from hh.parse_hh_api import Parse_HH

from fastapi.middleware.cors import CORSMiddleware

import json

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # для демо можно *, для прода — список доменов
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


"""
@app.on_event("startup")
async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    print("База данных инициализирована")
"""


@app.websocket("/ws/chat")
async def chat_ws(websocket: WebSocket):
    await websocket.accept()
    history: list[dict] = []

    try:
        while True:
            raw = await websocket.receive_text()

            # принимаем либо JSON {"content": "..."}, либо plain text
            try:
                data = json.loads(raw)
                user_text = data.get("content", "").strip()
            except json.JSONDecodeError:
                user_text = raw.strip()

            if not user_text:
                continue

            history.append({"role": "user", "content": user_text})

            try:
                answer = await Yandex_LLM.chat_coach(history)
            except Exception as e:
                await websocket.send_text(
                    json.dumps({"content": f"Ошибка LLM: {e}"}, ensure_ascii=False)
                )
                # откатываем последнее user-сообщение, чтобы история не ломалась
                history.pop()
                continue

            history.append({"role": "assistant", "content": answer})

            await websocket.send_text(
                json.dumps({"content": answer}, ensure_ascii=False)
            )

    except WebSocketDisconnect:
        # клиент отключился — просто выходим, история умрёт вместе с соединением
        return


@app.get("/users")
async def get_users(db: AsyncSession = Depends(get_db)) -> List[Tg_User]:
    all_users = await User_Table.get_users(db)
    return all_users


@app.get("/users/{user_id}")
async def get_user(user_id: int, db: AsyncSession = Depends(get_db)) -> Tg_User:
    user = await User_Table.get_user(user_id, db)
    return user


@app.get("/users/username/{username}")
async def get_user_username(
    username: str, db: AsyncSession = Depends(get_db)
) -> Tg_User:
    user = await User_Table.get_user(username, db)
    return user


@app.get("/users/{user_id}/cv")
async def get_user_cvs(user_id: int, db: AsyncSession = Depends(get_db)) -> List[CV]:
    user_cvs = await CV_Table.get_user_cvs(user_id, db)
    return user_cvs


@app.get("/users/{user_id}/cv/{cv_id}")
async def get_user_cv(
    user_id: int, cv_id: int, db: AsyncSession = Depends(get_db)
) -> CV:
    user_cv = await CV_Table.get_user_cv(user_id=user_id, cv_id=cv_id, db=db)
    return user_cv


@app.get("/hh/new_vacancies/{vac_name}")
async def get_new_vacancies(vac_name: str) -> List[dict]:
    new_vacancies_hh = await Parse_HH.get_new_vacancies(vac_name)
    return new_vacancies_hh


@app.get("/hh/new_vacancies/{vac_name}/{area}")
async def get_new_vacancies(vac_name: str, area: str) -> List[dict]:
    """
    Docstring for get_new_vacancies

    :param vac_name: Description
    :type vac_name: str
    :param area: Description
    :type area: str
    :return: Description
    :rtype: List[dict]
    """
    new_vacancies_hh = await Parse_HH.get_new_vacancies_by_area(vac_name, area)
    return new_vacancies_hh


@app.post("/add_user")
async def add_user(user: Tg_User_Create, db: AsyncSession = Depends(get_db)) -> Tg_User:
    output = await User_Table.add_user(user, db)
    return output


@app.post("/users/{user_id}/add_cv")
async def add_cv(user_id: int, cv: CV_Create, db: AsyncSession = Depends(get_db)) -> CV:
    cv_output = await CV_Table.add_cv(user_id, cv, db)
    return cv_output


@app.get("/users/{user_id}/cv/{cv_id}/generate_pdf")
async def generate_user_cv_pdf(
    user_id: int, cv_id: int, db: AsyncSession = Depends(get_db)
):
    user = await User_Table.get_user_as_str(user_id, db)
    user_cv = await CV_Table.get_user_cv_str(user_id=user_id, cv_id=cv_id, db=db)
    yaml_cv = await Yandex_LLM.generate_cv_yaml(user + "\n" + user_cv)
    pdf_bytes = await CV_PDF.generate_pdf_bytes(yaml_cv)

    if pdf_bytes:
        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={"Content-Disposition": "attachment; filename=resume.pdf"},
        )
    else:
        return {"error": "Failed to generate PDF"}


@app.get("/users/{user_id}/cv/{cv_id}/{vac_id}/generate_letter")
async def generate_letter(
    user_id: int, cv_id: int, vac_id: int, db: AsyncSession = Depends(get_db)
):
    user = await User_Table.get_user_as_str(user_id, db)
    user_cv = await CV_Table.get_user_cv_str(user_id=user_id, cv_id=cv_id, db=db)
    vac_inf = await Parse_HH.get_more_inf_about_vac(vac_id)
    letter = await Yandex_LLM.generate_cover_letter(user + "\n" + user_cv, vac_inf)
    return letter
