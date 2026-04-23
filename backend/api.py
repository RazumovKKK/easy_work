from fastapi import FastAPI, Depends, Response, WebSocket, WebSocketDisconnect, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from database.database import get_db, User_Table, engine, Base, CV_Table
from database.models import User, User_CV
from database.scheme import (
    RegisterRequest, LoginRequest, TokenResponse,
    UserOut, UserUpdate, CV_Create, CV,
)
from backend.auth import hash_password, verify_password, create_access_token, decode_access_token
from backend.deps import get_current_user
from llm.yandex_llm import Yandex_LLM
from pdf.create_pdf import CV_PDF
from typing import List
from hh.parse_hh_api import Parse_HH

from fastapi.middleware.cors import CORSMiddleware
import json

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # tighten for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Auth endpoints ──────────────────────────────────────────────

@app.post("/auth/register", response_model=TokenResponse)
async def register(body: RegisterRequest, db: AsyncSession = Depends(get_db)):
    # Check if email is already taken
    existing = await db.execute(select(User).where(User.email == body.email))
    if existing.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email already registered",
        )

    user = User(
        email=body.email,
        password_hash=hash_password(body.password),
        FIO=body.FIO,
        phone_number=body.phone_number,
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)

    token = create_access_token(user.id)
    return TokenResponse(access_token=token)


@app.post("/auth/login", response_model=TokenResponse)
async def login(body: LoginRequest, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.email == body.email))
    user = result.scalar_one_or_none()

    if not user or not verify_password(body.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )

    token = create_access_token(user.id)
    return TokenResponse(access_token=token)


# ── Profile (current user) ─────────────────────────────────────

@app.get("/me", response_model=UserOut)
async def get_me(current_user: User = Depends(get_current_user)):
    return current_user


@app.patch("/me", response_model=UserOut)
async def update_me(
    data: UserUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    updated = await User_Table.update_user(current_user, data, db)
    return updated


# ── CV endpoints (scoped to current user) ──────────────────────

@app.get("/me/cv", response_model=List[CV])
async def get_my_cvs(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await CV_Table.get_user_cvs(current_user.id, db)


@app.get("/me/cv/{cv_id}", response_model=CV)
async def get_my_cv(
    cv_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    cv = await CV_Table.get_user_cv(current_user.id, cv_id, db)
    if not cv:
        raise HTTPException(status_code=404, detail="CV not found")
    return cv


@app.post("/me/cv", response_model=CV)
async def add_my_cv(
    cv: CV_Create,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await CV_Table.add_cv(current_user.id, cv, db)


@app.get("/me/cv/{cv_id}/generate_pdf")
async def generate_my_cv_pdf(
    cv_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    user_str = User_Table.user_to_text(current_user)
    cv_str = await CV_Table.get_user_cv_str(current_user.id, cv_id, db)
    yaml_cv = await Yandex_LLM.generate_cv_yaml(user_str + "\n" + cv_str)
    pdf_bytes = await CV_PDF.generate_pdf_bytes(yaml_cv)

    if pdf_bytes:
        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={"Content-Disposition": "attachment; filename=resume.pdf"},
        )
    return {"error": "Failed to generate PDF"}


@app.get("/me/cv/{cv_id}/{vac_id}/generate_letter")
async def generate_my_letter(
    cv_id: int,
    vac_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    user_str = User_Table.user_to_text(current_user)
    cv_str = await CV_Table.get_user_cv_str(current_user.id, cv_id, db)
    vac_inf = await Parse_HH.get_more_inf_about_vac(vac_id)
    return await Yandex_LLM.generate_cover_letter(user_str + "\n" + cv_str, vac_inf)


# ── HH vacancies (public) ──────────────────────────────────────

@app.get("/hh/new_vacancies/{vac_name}")
async def get_new_vacancies(vac_name: str) -> List[dict]:
    return await Parse_HH.get_new_vacancies(vac_name)


@app.get("/hh/new_vacancies/{vac_name}/{area}")
async def get_new_vacancies_area(vac_name: str, area: str) -> List[dict]:
    return await Parse_HH.get_new_vacancies_by_area(vac_name, area)


# ── WebSocket chat (JWT via query param) ────────────────────────

@app.websocket("/ws/chat")
async def chat_ws(websocket: WebSocket):
    # Expect token as query param: /ws/chat?token=xxx
    token = websocket.query_params.get("token")
    if not token:
        await websocket.close(code=4001, reason="Missing token")
        return

    user_id = decode_access_token(token)
    if user_id is None:
        await websocket.close(code=4001, reason="Invalid token")
        return

    await websocket.accept()
    history: list[dict] = []

    try:
        while True:
            raw = await websocket.receive_text()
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
                history.pop()
                continue

            history.append({"role": "assistant", "content": answer})
            await websocket.send_text(
                json.dumps({"content": answer}, ensure_ascii=False)
            )

    except WebSocketDisconnect:
        return
