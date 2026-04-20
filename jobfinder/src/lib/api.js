// Все запросы к бекенду в одном месте.
// Поменяй VITE_API_URL в .env или в настройках Vercel — и всё будет работать.

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'
const WS_URL = import.meta.env.VITE_WS_URL || 'ws://localhost:8000'

async function request(path, options = {}) {
  const res = await fetch(`${API_URL}${path}`, {
    headers: { 'Content-Type': 'application/json' },
    ...options,
  })
  if (!res.ok) {
    const text = await res.text().catch(() => '')
    throw new Error(`${res.status} ${res.statusText}: ${text}`)
  }
  const ct = res.headers.get('content-type') || ''
  if (ct.includes('application/json')) return res.json()
  return res
}

export const api = {
  // users
  getUsers: () => request('/users'),
  getUser: (userId) => request(`/users/${userId}`),
  getUserByUsername: (username) => request(`/users/username/${username}`),
  addUser: (user) => request('/add_user', { method: 'POST', body: JSON.stringify(user) }),

  // cv
  getUserCvs: (userId) => request(`/users/${userId}/cv`),
  getUserCv: (userId, cvId) => request(`/users/${userId}/cv/${cvId}`),
  addCv: (userId, cv) => request(`/users/${userId}/add_cv`, { method: 'POST', body: JSON.stringify(cv) }),
  generateCvPdfUrl: (userId, cvId) => `${API_URL}/users/${userId}/cv/${cvId}/generate_pdf`,
  generateLetter: (userId, cvId, vacId) =>
    request(`/users/${userId}/cv/${cvId}/${vacId}/generate_letter`),

  // hh
  searchVacancies: (name, area) =>
    area
      ? request(`/hh/new_vacancies/${encodeURIComponent(name)}/${encodeURIComponent(area)}`)
      : request(`/hh/new_vacancies/${encodeURIComponent(name)}`),
}

// WebSocket для чата с LLM.
// Предполагаемый эндпоинт — /ws/chat. Если у тебя будет другой путь — поменяй здесь.
export function openChatSocket({ onMessage, onOpen, onClose, onError } = {}) {
  const ws = new WebSocket(`${WS_URL}/ws/chat`)
  if (onOpen) ws.addEventListener('open', onOpen)
  if (onClose) ws.addEventListener('close', onClose)
  if (onError) ws.addEventListener('error', onError)
  if (onMessage) ws.addEventListener('message', (e) => onMessage(e.data))
  return ws
}
