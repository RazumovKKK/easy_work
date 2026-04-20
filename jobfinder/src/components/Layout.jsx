import { NavLink, Outlet } from 'react-router-dom'
import { Search, User, FileText, Sparkles, MessageCircle, ArrowUpRight } from 'lucide-react'

const nav = [
  { to: '/', label: 'Вакансии', icon: Search, end: true },
  { to: '/profile', label: 'Профиль', icon: User },
  { to: '/resume', label: 'Резюме', icon: FileText },
  { to: '/letter', label: 'Письмо', icon: Sparkles },
  { to: '/chat', label: 'Ассистент', icon: MessageCircle },
]

export default function Layout() {
  return (
    <div className="min-h-screen flex">
      {/* Sidebar */}
      <aside className="hidden md:flex w-64 flex-col border-r border-ink/10 p-6 sticky top-0 h-screen">
        <div className="flex items-baseline gap-2 mb-12">
          <span className="font-display text-3xl font-semibold tracking-tight">Ступень</span>
          <span className="w-1.5 h-1.5 rounded-full bg-ember mb-1"></span>
        </div>

        <nav className="flex flex-col gap-1">
          {nav.map(({ to, label, icon: Icon, end }) => (
            <NavLink
              key={to}
              to={to}
              end={end}
              className={({ isActive }) =>
                `group flex items-center gap-3 px-3 py-2.5 rounded-xl transition-all ${
                  isActive
                    ? 'bg-ink text-paper'
                    : 'text-ink/70 hover:bg-ink/5 hover:text-ink'
                }`
              }
            >
              <Icon size={16} strokeWidth={1.75} />
              <span className="text-sm">{label}</span>
              <ArrowUpRight
                size={14}
                className="ml-auto opacity-0 group-hover:opacity-100 transition-opacity"
              />
            </NavLink>
          ))}
        </nav>

        <div className="mt-auto pt-6 border-t border-ink/10">
          <p className="text-xs text-stone leading-relaxed">
            Первая работа не должна быть страшной. Мы поможем найти её с достоинством.
          </p>
        </div>
      </aside>

      {/* Mobile header */}
      <div className="md:hidden fixed top-0 inset-x-0 z-40 bg-paper/90 backdrop-blur border-b border-ink/10 px-4 py-3 flex items-center justify-between">
        <span className="font-display text-2xl font-semibold">Ступень</span>
        <nav className="flex gap-1">
          {nav.map(({ to, icon: Icon, end }) => (
            <NavLink
              key={to}
              to={to}
              end={end}
              className={({ isActive }) =>
                `p-2 rounded-lg ${isActive ? 'bg-ink text-paper' : 'text-ink/60'}`
              }
            >
              <Icon size={18} strokeWidth={1.75} />
            </NavLink>
          ))}
        </nav>
      </div>

      {/* Main */}
      <main className="flex-1 min-w-0 px-6 md:px-12 py-8 md:py-12 pt-20 md:pt-12">
        <div className="max-w-5xl mx-auto fade-in">
          <Outlet />
        </div>
      </main>
    </div>
  )
}
