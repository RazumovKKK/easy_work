"""
Парсер курсов Stepik через официальный API.

Что делает:
  1. Авторизуется по client_credentials (OAuth2).
  2. Тянет все действующие курсы (is_public=true, is_archived=false, is_active=true).
  3. Фильтрует по тематике: IT, программирование, данные, математика и смежное.
     Фильтр двухступенчатый — сначала по тегам Stepik, потом по ключевым словам в тексте.
  4. Дотягивает имена авторов и рейтинги батчами через ?ids[]=...
  5. Сохраняет результат в .xlsx и .csv.

Перед запуском:
  pip install requests pandas openpyxl
  Получить client_id / client_secret: https://stepik.org/oauth2/applications/
  (тип Confidential, grant type — client_credentials)
"""

import time
import requests
import pandas as pd
from requests.auth import HTTPBasicAuth


# ============================================================
# НАСТРОЙКИ
# ============================================================

CLIENT_ID = "QsZT6saf1qUdxyvIPJCdfR6uHi31LIBy9jUhLggI"
CLIENT_SECRET = "g828gYOyX5HHfI9O6NGv1o0utkYkUCBIzmXcifyJz6OBc2p45MCbYgC5E6o8YUOBvpCWFv4EmHOF22VFiQA12hi3RrnbKyegbiD7KdxbZHobyF5CAhJdLOiL0f7BMVcR"

LANGUAGE = "ru"            # 'ru', 'en' или None для всех
OUTPUT_FILE = "stepik_courses.xlsx"
REQUEST_DELAY = 0.3        # пауза между запросами
BATCH_SIZE = 100           # сколько id за один запрос для users / review-summaries


# Теги, которые считаем «нашими». Сравниваем как подстроки в названии тега.
RELEVANT_TAG_KEYWORDS = {
    # программирование
    "python", "java", "javascript", "typescript", "c++", "c#", "go", "golang",
    "rust", "kotlin", "swift", "php", "ruby", "scala", "r",
    "программирование", "разработка", "веб-разработка", "frontend", "backend",
    "fullstack", "mobile", "android", "ios",
    # данные / ML / AI
    "data science", "анализ данных", "машинное обучение", "machine learning",
    "deep learning", "нейронные сети", "ai", "искусственный интеллект",
    "sql", "базы данных", "big data", "nlp", "computer vision",
    # инфраструктура
    "devops", "docker", "kubernetes", "linux", "облако", "cloud", "aws",
    "сети", "кибербезопасность", "информационная безопасность", "security",
    # математика и смежное
    "математика", "алгебра", "геометрия", "матанализ", "теория вероятностей",
    "статистика", "дискретная математика", "линейная алгебра", "логика",
    "алгоритмы", "структуры данных",
    # физика
    "физика",
}

# Текстовый фолбэк: если тегов нет — ищем подстроки в названии/описании.
RELEVANT_TEXT_KEYWORDS = {
    "программир", "разработ", "python", "java", "веб", "frontend", "backend",
    "data", "данны", "машинн", "нейронн", "алгоритм", "sql", "база данных",
    "devops", "docker", "linux", "безопасност", "математ", "статистик",
    "вероятност", "алгебр", "геометри", "анализ", "логик", "информатик",
    "computer science", "ml", "ai",
}


# ============================================================
# АВТОРИЗАЦИЯ И HTTP
# ============================================================

def get_token(client_id: str, client_secret: str) -> str:
    auth = HTTPBasicAuth(client_id, client_secret)
    resp = requests.post(
        "https://stepik.org/oauth2/token/",
        data={"grant_type": "client_credentials"},
        auth=auth,
    )
    resp.raise_for_status()
    return resp.json()["access_token"]


def make_session(token: str) -> requests.Session:
    s = requests.Session()
    s.headers.update({"Authorization": f"Bearer {token}"})
    return s


def get_json(session: requests.Session, url: str, params=None) -> dict:
    """GET с обработкой 401 (рефреш токена) и 429 (rate limit)."""
    for _ in range(5):
        r = session.get(url, params=params)
        if r.status_code == 401:
            new_token = get_token(CLIENT_ID, CLIENT_SECRET)
            session.headers["Authorization"] = f"Bearer {new_token}"
            continue
        if r.status_code == 429:
            wait = int(r.headers.get("Retry-After", 5))
            print(f"  Rate limit, ждём {wait}s")
            time.sleep(wait)
            continue
        r.raise_for_status()
        return r.json()
    raise RuntimeError(f"Не удалось получить {url}")


# ============================================================
# ЗАГРУЗКА ДАННЫХ
# ============================================================

def fetch_relevant_tag_ids(session: requests.Session) -> set:
    """Тянем справочник тегов и оставляем те, что совпали с RELEVANT_TAG_KEYWORDS."""
    relevant = set()
    page = 1
    while True:
        data = get_json(session, "https://stepik.org/api/tags", params={"page": page})
        for tag in data.get("tags", []):
            title = (tag.get("title") or "").lower()
            if any(kw in title for kw in RELEVANT_TAG_KEYWORDS):
                relevant.add(tag["id"])
        if not data["meta"]["has_next"]:
            break
        page += 1
        time.sleep(REQUEST_DELAY)
    print(f"Релевантных тегов: {len(relevant)}")
    return relevant


def fetch_courses(session: requests.Session, language: str = None) -> list:
    """Все действующие курсы постранично."""
    courses = []
    page = 1
    while len(courses) < 500:
        params = {
            "page": page,
            "is_public": "true",
            "is_archived": "false",
        }
        if language:
            params["language"] = language

        data = get_json(session, "https://stepik.org/api/courses", params=params)
        page_courses = data.get("courses", [])
        for c in page_courses:
            if c.get("is_active", True) and not c.get("is_archived", False):
                courses.append(c)

        print(f"Курсы — стр. {page}: +{len(page_courses)}, всего {len(courses)}")
        if not data["meta"]["has_next"]:
            break
        page += 1
        time.sleep(REQUEST_DELAY)
    return courses


def fetch_by_ids(
    session: requests.Session,
    endpoint: str,
    ids: list,
    response_key: str,
) -> dict:
    """Универсальный батчер: GET /api/{endpoint}?ids[]=...  ->  {id: object}."""
    result = {}
    unique_ids = sorted({i for i in ids if i is not None})
    for i in range(0, len(unique_ids), BATCH_SIZE):
        chunk = unique_ids[i : i + BATCH_SIZE]
        params = [("ids[]", str(x)) for x in chunk]
        data = get_json(session, f"https://stepik.org/api/{endpoint}", params=params)
        for obj in data.get(response_key, []):
            result[obj["id"]] = obj
        print(f"  {endpoint}: {len(result)}/{len(unique_ids)}")
        time.sleep(REQUEST_DELAY)
    return result


# ============================================================
# ФИЛЬТРАЦИЯ И НОРМАЛИЗАЦИЯ
# ============================================================

def is_relevant(course: dict, relevant_tag_ids: set) -> bool:
    """Курс подходит, если у него релевантный тег ИЛИ ключевое слово в тексте."""
    course_tags = set(course.get("tags", []) or [])
    if course_tags & relevant_tag_ids:
        return True

    text = " ".join([
        course.get("title") or "",
        course.get("summary") or "",
        course.get("description") or "",
        course.get("target_audience") or "",
    ]).lower()
    return any(kw in text for kw in RELEVANT_TEXT_KEYWORDS)


def normalize(course: dict, users: dict, reviews: dict) -> dict:
    author_ids = course.get("authors", []) or []
    author_names = []
    for aid in author_ids:
        u = users.get(aid)
        if u:
            full = f"{u.get('first_name', '')} {u.get('last_name', '')}".strip()
            author_names.append(full or u.get("full_name") or str(aid))

    review_id = course.get("review_summary")
    review = reviews.get(review_id) if review_id else None

    return {
        "id": course.get("id"),
        "title": course.get("title"),
        "summary": course.get("summary"),
        "description": (course.get("description") or "").strip(),
        "is_paid": course.get("is_paid"),
        "price": course.get("price"),
        "language": course.get("language"),
        "url": f"https://stepik.org/course/{course.get('id')}",
        "certificate": course.get("certificate"),
        "workload": course.get("workload"),
        "time_to_complete": course.get("time_to_complete"),
        "requirements": course.get("requirements"),
        "target_audience": course.get("target_audience"),
        "learners_count": course.get("learners_count"),
        "readiness": course.get("readiness"),
        "rating_average": review.get("average") if review else None,
        "rating_count": review.get("count") if review else None,
        "rating_distribution": review.get("distribution") if review else None,
        "authors_ids": ",".join(map(str, author_ids)),
        "authors_names": "; ".join(author_names),
        "sections_count": len(course.get("sections", [])),
        "create_date": course.get("create_date"),
        "update_date": course.get("update_date"),
        "begin_date": course.get("begin_date"),
        "end_date": course.get("end_date"),
        "acquired_skills": "; ".join(course.get("acquired_skills", []) or []),
    }


# ============================================================
# MAIN
# ============================================================

def main():
    print("Получаем токен…")
    token = get_token(CLIENT_ID, CLIENT_SECRET)
    session = make_session(token)

    print("Собираем релевантные теги…")
    relevant_tag_ids = fetch_relevant_tag_ids(session)

    print("Качаем курсы…")
    courses = fetch_courses(session, language=LANGUAGE)
    print(f"Действующих курсов всего: {len(courses)}")

    courses = [c for c in courses if is_relevant(c, relevant_tag_ids)]
    print(f"После фильтра по тематике: {len(courses)}")

    all_author_ids = [aid for c in courses for aid in (c.get("authors") or [])]
    all_review_ids = [c.get("review_summary") for c in courses if c.get("review_summary")]

    print(f"Тянем авторов ({len(set(all_author_ids))} уникальных)…")
    users = fetch_by_ids(session, "users", all_author_ids, "users")

    print(f"Тянем рейтинги ({len(set(all_review_ids))} уникальных)…")
    reviews = fetch_by_ids(
        session, "course-review-summaries", all_review_ids, "course-review-summaries"
    )

    print("Нормализуем и сохраняем…")
    rows = [normalize(c, users, reviews) for c in courses]
    df = pd.DataFrame(rows)
    df.to_excel(OUTPUT_FILE, index=False)
    df.to_csv(OUTPUT_FILE.replace(".xlsx", ".csv"), index=False, encoding="utf-8-sig")
    print(f"Готово: {OUTPUT_FILE} ({len(df)} строк)")


if __name__ == "__main__":
    main()
