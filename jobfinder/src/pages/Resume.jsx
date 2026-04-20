import { useEffect, useState } from 'react'
import { FileText, Download, Plus, Loader2, ArrowLeft } from 'lucide-react'
import PageHeader from '../components/PageHeader'
import { api } from '../lib/api'
import { useUserId } from '../hooks/useUserId'

export default function Resume() {
  const { userId } = useUserId()
  const [cvs, setCvs] = useState([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const [mode, setMode] = useState('list') // 'list' | 'new'

  async function load() {
    if (!userId) return
    setLoading(true)
    setError(null)
    try {
      const data = await api.getUserCvs(userId)
      setCvs(Array.isArray(data) ? data : [])
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    load()
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [userId])

  if (!userId) return <NoUser />

  if (mode === 'new') {
    return <NewCvForm onBack={() => setMode('list')} onCreated={() => { setMode('list'); load() }} />
  }

  return (
    <>
      <PageHeader
        eyebrow="Резюме"
        title="Твои резюме."
        description="Одно резюме хорошо, но под разные вакансии лучше иметь несколько версий."
      />

      <div className="flex items-center justify-between mb-6">
        <div className="text-sm text-stone">
          {loading ? 'Загружаем…' : `${cvs.length} ${plural(cvs.length, ['резюме', 'резюме', 'резюме'])}`}
        </div>
        <button className="btn-primary" onClick={() => setMode('new')}>
          <Plus size={16} />
          Новое резюме
        </button>
      </div>

      {error && (
        <div className="card p-4 mb-6 border-ember/40 bg-ember/5 text-ember text-sm">{error}</div>
      )}

      <div className="grid gap-3">
        {cvs.map((cv) => (
          <CvCard key={cv.id} cv={cv} userId={userId} />
        ))}
        {!loading && cvs.length === 0 && !error && (
          <div className="card p-12 text-center">
            <FileText size={32} className="mx-auto text-stone mb-3" strokeWidth={1.5} />
            <p className="text-stone text-sm">Ещё нет ни одного резюме</p>
          </div>
        )}
      </div>
    </>
  )
}

function CvCard({ cv, userId }) {
  const pdfUrl = api.generateCvPdfUrl(userId, cv.id)
  return (
    <article className="card p-5 flex items-center justify-between gap-4 hover:border-ink/30 transition-all">
      <div className="flex items-center gap-4 min-w-0">
        <div className="w-12 h-12 rounded-xl bg-ink/5 flex items-center justify-center shrink-0">
          <FileText size={18} strokeWidth={1.75} />
        </div>
        <div className="min-w-0">
          <div className="font-display text-lg font-semibold truncate">
            {cv.position || cv.title || `Резюме #${cv.id}`}
          </div>
          <div className="text-sm text-stone truncate">
            {cv.skills || cv.description || '—'}
          </div>
        </div>
      </div>
      <a href={pdfUrl} target="_blank" rel="noreferrer" className="btn-ghost text-sm shrink-0">
        <Download size={14} />
        PDF
      </a>
    </article>
  )
}

function NewCvForm({ onBack, onCreated }) {
  const { userId } = useUserId()
  const [form, setForm] = useState({
    position: '',
    skills: '',
    experience: '',
    education: '',
    about: '',
  })
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState(null)

  async function submit(e) {
    e.preventDefault()
    setSaving(true)
    setError(null)
    try {
      await api.addCv(userId, form)
      onCreated()
    } catch (err) {
      setError(err.message)
    } finally {
      setSaving(false)
    }
  }

  return (
    <>
      <button className="btn-ghost text-sm mb-4" onClick={onBack}>
        <ArrowLeft size={14} /> Назад
      </button>
      <PageHeader
        eyebrow="Новое резюме"
        title="Расскажи о себе."
        description="Не стесняйся — мы поможем LLM превратить это в красивый PDF."
      />
      <form onSubmit={submit} className="card p-6 grid gap-4">
        <Field label="Желаемая должность" value={form.position}
               onChange={(v) => setForm({ ...form, position: v })} />
        <Field label="Ключевые навыки" value={form.skills}
               onChange={(v) => setForm({ ...form, skills: v })}
               placeholder="Python, SQL, умение быстро учиться" />
        <Area label="Опыт" value={form.experience}
              onChange={(v) => setForm({ ...form, experience: v })}
              placeholder="Стажировка в X, пет-проекты…" />
        <Area label="Образование" value={form.education}
              onChange={(v) => setForm({ ...form, education: v })} />
        <Area label="О себе" value={form.about}
              onChange={(v) => setForm({ ...form, about: v })} />
        {error && <div className="text-ember text-sm">{error}</div>}
        <div className="flex justify-end">
          <button className="btn-primary" disabled={saving}>
            {saving ? <Loader2 size={16} className="animate-spin" /> : <Plus size={16} />}
            Сохранить
          </button>
        </div>
      </form>
    </>
  )
}

function Field({ label, value, onChange, placeholder }) {
  return (
    <div>
      <label className="label">{label}</label>
      <input className="input" value={value} onChange={(e) => onChange(e.target.value)} placeholder={placeholder} />
    </div>
  )
}
function Area({ label, value, onChange, placeholder }) {
  return (
    <div>
      <label className="label">{label}</label>
      <textarea className="input min-h-[90px] resize-y" value={value} onChange={(e) => onChange(e.target.value)} placeholder={placeholder} />
    </div>
  )
}

function NoUser() {
  return (
    <>
      <PageHeader title="Сначала выбери профиль" description="Зайди во вкладку «Профиль» и введи свой ID." />
    </>
  )
}

function plural(n, forms) {
  const mod10 = n % 10, mod100 = n % 100
  if (mod10 === 1 && mod100 !== 11) return forms[0]
  if (mod10 >= 2 && mod10 <= 4 && (mod100 < 10 || mod100 >= 20)) return forms[1]
  return forms[2]
}
