import { useEffect, useRef, useState } from 'react'
import { Send, Loader2, Wifi, WifiOff } from 'lucide-react'
import PageHeader from '../components/PageHeader'
import { openChatSocket } from '../lib/api'

export default function Chat() {
  const [messages, setMessages] = useState([
    { role: 'assistant', content: 'Привет! Я помогу тебе с поиском работы. Спроси меня о резюме, вакансиях или как пройти собеседование.' },
  ])
  const [input, setInput] = useState('')
  const [status, setStatus] = useState('disconnected') // 'connected' | 'connecting' | 'disconnected'
  const wsRef = useRef(null)
  const scrollRef = useRef(null)

  useEffect(() => {
    setStatus('connecting')
    const ws = openChatSocket({
      onOpen: () => setStatus('connected'),
      onClose: () => setStatus('disconnected'),
      onError: () => setStatus('disconnected'),
      onMessage: (data) => {
        // ожидаем либо plain text, либо JSON вида {role, content} или {delta}
        let parsed = null
        try { parsed = JSON.parse(data) } catch {}
        setMessages((prev) => {
          if (parsed?.delta) {
            // стрим: дополняем последнее сообщение ассистента
            const last = prev[prev.length - 1]
            if (last?.role === 'assistant' && last.streaming) {
              return [...prev.slice(0, -1), { ...last, content: last.content + parsed.delta }]
            }
            return [...prev, { role: 'assistant', content: parsed.delta, streaming: true }]
          }
          const content = parsed?.content ?? (typeof data === 'string' ? data : '')
          return [...prev, { role: 'assistant', content }]
        })
      },
    })
    wsRef.current = ws
    return () => ws.close()
  }, [])

  useEffect(() => {
    scrollRef.current?.scrollTo({ top: scrollRef.current.scrollHeight, behavior: 'smooth' })
  }, [messages])

  function send(e) {
    e?.preventDefault()
    const text = input.trim()
    if (!text || status !== 'connected') return
    setMessages((prev) => [...prev, { role: 'user', content: text }])
    wsRef.current?.send(JSON.stringify({ content: text }))
    setInput('')
  }

  return (
    <>
      <PageHeader
        eyebrow="Ассистент"
        title="Спроси — помогу."
        description="LLM-ассистент, которому можно задать любой вопрос про работу."
      />

      <div className="card flex flex-col h-[70vh]">
        <div className="flex items-center justify-between px-5 py-3 border-b border-ink/10">
          <div className="flex items-center gap-2 text-xs">
            {status === 'connected' ? (
              <><Wifi size={14} className="text-moss" /> <span className="text-stone">На связи</span></>
            ) : status === 'connecting' ? (
              <><Loader2 size={14} className="animate-spin text-stone" /> <span className="text-stone">Подключаемся…</span></>
            ) : (
              <><WifiOff size={14} className="text-ember" /> <span className="text-stone">Нет соединения</span></>
            )}
          </div>
        </div>

        <div ref={scrollRef} className="flex-1 overflow-y-auto px-5 py-6 space-y-4">
          {messages.map((m, i) => (
            <Bubble key={i} role={m.role} content={m.content} />
          ))}
        </div>

        <form onSubmit={send} className="border-t border-ink/10 p-3 flex items-center gap-2">
          <input
            className="flex-1 bg-transparent outline-none px-3 py-2"
            placeholder="Напиши сообщение…"
            value={input}
            onChange={(e) => setInput(e.target.value)}
          />
          <button className="btn-primary" disabled={status !== 'connected' || !input.trim()}>
            <Send size={16} />
          </button>
        </form>
      </div>
    </>
  )
}

function Bubble({ role, content }) {
  const isUser = role === 'user'
  return (
    <div className={`flex ${isUser ? 'justify-end' : 'justify-start'}`}>
      <div
        className={`max-w-[75%] rounded-2xl px-4 py-2.5 text-sm leading-relaxed whitespace-pre-wrap ${
          isUser ? 'bg-ink text-paper rounded-br-sm' : 'bg-ink/5 rounded-bl-sm'
        }`}
      >
        {content}
      </div>
    </div>
  )
}
