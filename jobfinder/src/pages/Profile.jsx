import { useEffect, useState } from 'react'
import { Loader2, UserPlus, AtSign, Hash } from 'lucide-react'
import PageHeader from '../components/PageHeader'
import { api } from '../lib/api'
import { useUserId } from '../hooks/useUserId'

export default function Profile() {
  const { userId, setUserId } = useUserId()
  const [user, setUser] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const [draftId, setDraftId] = useState(userId || '')

  async function load(id) {
    if (!id) return
    setLoading(true)
    setError(null)
    try {
      const data = await api.getUser(id)
      setUser(data)
    } catch (err) {
      setError(err.message)
      setUser(null)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    if (userId) load(userId)
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [userId])

  function onApply(e) {
    e.preventDefault()
    setUserId(draftId)
  }

  return (
    <>
      <PageHeader
        eyebrow="Профиль"
        title="Твои данные."
        description="ID хранится локально в браузере, чтобы другие страницы знали, чьё это резюме."
      />

      <form onSubmit={onApply} className="card p-5 mb-8 flex flex-col md:flex-row gap-3 items-end">
        <div className="flex-1 w-full">
          <label className="label">Telegram user ID</label>
          <div className="flex items-center gap-2 input">
            <Hash size={16} className="text-stone" />
            <input
              className="w-full bg-transparent outline-none"
              type="number"
              placeholder="Например, 123456789"
              value={draftId}
              onChange={(e) => setDraftId(e.target.value)}
            />
          </div>
        </div>
        <button type="submit" className="btn-primary">
          <UserPlus size={16} />
          Загрузить
        </button>
      </form>

      {loading && (
        <div className="flex items-center gap-2 text-stone">
          <Loader2 size={16} className="animate-spin" /> Загружаем…
        </div>
      )}

      {error && (
        <div className="card p-4 border-ember/40 bg-ember/5 text-ember text-sm">{error}</div>
      )}

      {user && (
        <div className="card p-6">
          <div className="flex items-center gap-4 mb-6">
            <div className="w-16 h-16 rounded-full bg-ink text-paper flex items-center justify-center font-display text-2xl">
              {(user.first_name || user.username || '?')[0]?.toUpperCase()}
            </div>
            <div>
              <div className="font-display text-2xl font-semibold">
                {[user.first_name, user.last_name].filter(Boolean).join(' ') || 'Без имени'}
              </div>
              {user.username && (
                <div className="text-stone text-sm flex items-center gap-1">
                  <AtSign size={13} />
                  {user.username}
                </div>
              )}
            </div>
          </div>

          <dl className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {Object.entries(user).map(([k, v]) => (
              <div key={k} className="border-t border-ink/10 pt-3">
                <dt className="label">{k}</dt>
                <dd className="text-sm break-words">{String(v ?? '—')}</dd>
              </div>
            ))}
          </dl>
        </div>
      )}
    </>
  )
}
