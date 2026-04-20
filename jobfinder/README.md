# Ступень — фронтенд

React + Vite + Tailwind. Фронт к FastAPI-бекенду для поиска работы.

## Запуск локально

```bash
npm install
cp .env.example .env
# поправь VITE_API_URL и VITE_WS_URL если надо
npm run dev
```

Откроется на http://localhost:5173

## Переменные окружения

- `VITE_API_URL` — URL FastAPI бекенда (например, `http://localhost:8000`)
- `VITE_WS_URL` — URL WebSocket (например, `ws://localhost:8000`)

## Сборка

```bash
npm run build      # собирает в dist/
npm run preview    # локально посмотреть собранное
```

## Где что править

- `src/lib/api.js` — все запросы к бекенду в одном месте
- `src/components/Layout.jsx` — навигация и название
- `tailwind.config.js` — цвета и шрифты
- `src/index.css` — общие стили

## Важно про бекенд

1. **CORS** — добавь в FastAPI:
   ```python
   from fastapi.middleware.cors import CORSMiddleware
   app.add_middleware(
       CORSMiddleware,
       allow_origins=["*"],
       allow_methods=["*"],
       allow_headers=["*"],
   )
   ```

2. **WebSocket** для чата — эндпоинт `/ws/chat`, принимает JSON `{"content": "..."}`,
   отправляет `{"content": "..."}` целиком или `{"delta": "..."}` для стриминга.
