import { useState } from 'react'
import { Search, MapPin, Building2, Loader2, ExternalLink, Sparkles } from 'lucide-react'
import PageHeader from '../components/PageHeader'
import { api } from '../lib/api'
import { Link } from 'react-router-dom'

export default function Vacancies() {
  const [query, setQuery] = useState('')
  const [area, setArea] = useState('')
  const [vacancies, setVacancies] = useState([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)

  async function onSearch(e) {
    e?.preventDefault()
    if (!query.trim()) return
    setLoading(true)
    setError(null)
    try {
      const data = await api.searchVacancies(query.trim(), area.trim() || null)
      setVacancies(Array.isArray(data) ? data : [])
    } catch (err) {
      setError(err.message)
      setVacancies([])
    } finally {
      setLoading(false)
    }
  }

  return (
    <>
      <PageHeader
        eyebrow="Поиск"
        title="Вакансии, с которых стоит начать."
        description="Мы фильтруем HH под задачи для junior-специалистов — никаких «5 лет опыта на стажировке»."
      />

      <form
        onSubmit={onSearch}
        className="card p-4 md:p-5 flex flex-col md:flex-row gap-3 mb-8"
      >
        <div className="flex-1 flex items-center gap-3 px-3">
          <Search size={18} className="text-stone shrink-0" />
          <input
            type="text"
            placeholder="Профессия — например, Python разработчик"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            className="w-full bg-transparent outline-none py-2.5 placeholder:text-stone/70"
          />
        </div>
        <div className="flex items-center gap-3 px-3 md:border-l md:border-ink/10">
          <MapPin size={18} className="text-stone shrink-0" />
          <input
            type="text"
            placeholder="Город (необязательно)"
            value={area}
            onChange={(e) => setArea(e.target.value)}
            className="w-full bg-transparent outline-none py-2.5 placeholder:text-stone/70"
          />
        </div>
        <button type="submit" className="btn-primary justify-center" disabled={loading}>
          {loading ? <Loader2 size={16} className="animate-spin" /> : <Search size={16} />}
          Искать
        </button>
      </form>

      {error && (
        <div className="card p-4 mb-6 border-ember/40 bg-ember/5 text-ember text-sm">
          {error}
        </div>
      )}

      {!loading && vacancies.length === 0 && !error && (
        <EmptyState />
      )}

      <div className="grid gap-3">
        {vacancies.map((v, i) => (
          <VacancyCard key={v.id || i} v={v} />
        ))}
      </div>
    </>
  )
}

function VacancyCard({ v }) {
  // ручка hh/new_vacancies возвращает dict — пытаемся достать привычные поля
  const name = v.name || v.title || 'Без названия'
  const employer = v.employer?.name || v.company || ''
  const area = v.area?.name || v.city || ''
  const salary = formatSalary(v.salary)
  const url = v.alternate_url || v.url
  const id = v.id

  return (
    <article className="card p-5 hover:border-ink/30 transition-all group">
      <div className="flex items-start justify-between gap-4">
        <div className="min-w-0">
          <h3 className="font-display text-xl font-semibold leading-tight mb-1 group-hover:text-ember transition-colors">
            {name}
          </h3>
          <div className="flex flex-wrap gap-x-4 gap-y-1 text-sm text-stone">
            {employer && (
              <span className="flex items-center gap-1.5">
                <Building2 size={13} /> {employer}
              </span>
            )}
            {area && (
              <span className="flex items-center gap-1.5">
                <MapPin size={13} /> {area}
              </span>
            )}
          </div>
        </div>
        {salary && (
          <div className="text-right shrink-0">
            <div className="font-mono text-sm text-ink">{salary}</div>
          </div>
        )}
      </div>

      <div className="flex items-center gap-2 mt-4 pt-4 border-t border-ink/5">
        {id && (
          <Link
            to={`/letter?vac_id=${id}`}
            className="btn-ghost text-sm"
          >
            <Sparkles size={14} />
            Сгенерировать письмо
          </Link>
        )}
        {url && (
          <a
            href={url}
            target="_blank"
            rel="noreferrer"
            className="btn-ghost text-sm ml-auto"
          >
            Открыть на HH
            <ExternalLink size={14} />
          </a>
        )}
      </div>
    </article>
  )
}

function formatSalary(s) {
  if (!s) return ''
  const { from, to, currency } = s
  const cur = currency === 'RUR' ? '₽' : currency || ''
  if (from && to) return `${from.toLocaleString()}–${to.toLocaleString()} ${cur}`
  if (from) return `от ${from.toLocaleString()} ${cur}`
  if (to) return `до ${to.toLocaleString()} ${cur}`
  return ''
}

function EmptyState() {
  return (
    <div className="card p-12 text-center">
      <div className="font-display text-2xl mb-2">Начни с поиска</div>
      <p className="text-stone text-sm max-w-sm mx-auto">
        Введи название профессии выше. Например: «аналитик данных», «frontend», «SMM».
      </p>
    </div>
  )
}
