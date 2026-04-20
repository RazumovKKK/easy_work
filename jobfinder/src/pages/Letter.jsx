import { useEffect, useState } from 'react'
import { Sparkles, Loader2, Copy, Check } from 'lucide-react'
import { useSearchParams } from 'react-router-dom'
import PageHeader from '../components/PageHeader'
import { api } from '../lib/api'
import { useUserId } from '../hooks/useUserId'

export default function Letter() {
  const { userId } = useUserId()
  const [params] = useSearchParams()
  const [cvs, setCvs] = useState([])
  const [cvId, setCvId] = useState('')
  const [vacId, setVacId] = useState(params.get('vac_id') || '')
  const [letter, setLetter] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const [copied, setCopied] = useState(false)

  useEffect(() => {
    if (!userId) return
    api.getUserCvs(userId).then((data) => {
      if (Array.isArray(data)) {
        setCvs(data)
        if (data[0]) setCvId(String(data[0].id))
      }
    }).catch(() => {})
  }, [userId])

  async function generate(e) {
    e?.preventDefault()
    if (!userId || !cvId || !vacId) return
    setLoading(true)
    setError(null)
    setLetter('')
    try {
      const res = await api.generateLetter(userId, cvId, vacId)
      setLetter(typeof res === 'string' ? res : res.letter || res.text || JSON.stringify(res))
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  async function copy() {
    await navigator.clipboard.writeText(letter)
    setCopied(true)
    setTimeout(() => setCopied(false), 1500)
  }

  return (
    <>
      <PageHeader
        eyebrow="LLM"
        title="Сопроводительное письмо."
        description="Подставим твоё резюме и описание вакансии — LLM напишет письмо, которое не стыдно отправить."
      />

      <form onSubmit={generate} className="card p-5 grid md:grid-cols-[1fr_1fr_auto] gap-3 mb-6 items-end">
        <div>
          <label className="label">Резюме</label>
          <select className="input" value={cvId} onChange={(e) => setCvId(e.target.value)}>
            <option value="">— выбери резюме —</option>
            {cvs.map((cv) => (
              <option key={cv.id} value={cv.id}>
                {cv.position || `Резюме #${cv.id}`}
              </option>
            ))}
          </select>
        </div>
        <div>
          <label className="label">ID вакансии (с HH)</label>
          <input className="input" value={vacId} onChange={(e) => setVacId(e.target.value)} placeholder="123456789" />
        </div>
        <button className="btn-primary h-[42px]" disabled={loading || !cvId || !vacId}>
          {loading ? <Loader2 size={16} className="animate-spin" /> : <Sparkles size={16} />}
          Сгенерировать
        </button>
      </form>

      {error && (
        <div className="card p-4 border-ember/40 bg-ember/5 text-ember text-sm mb-4">{error}</div>
      )}

      {letter && (
        <div className="card p-6 relative">
          <button onClick={copy} className="btn-ghost text-xs absolute top-4 right-4">
            {copied ? <Check size={14} /> : <Copy size={14} />}
            {copied ? 'Скопировано' : 'Копировать'}
          </button>
          <div className="font-display text-xs uppercase tracking-widest text-ember mb-3">Черновик</div>
          <div className="whitespace-pre-wrap leading-relaxed text-ink/90">{letter}</div>
        </div>
      )}
    </>
  )
}
