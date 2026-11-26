import { NavLink, useNavigate, useLocation } from 'react-router-dom'
import { useMemo, useState, useEffect } from 'react'
import clsx from 'clsx'
import {
  LayoutDashboard,
  GraduationCap,
  ListChecks,
  UserCircle,
  Compass,
  LogOut,
  Menu,
  X,
  ChevronDown,
  Sparkles,
  Zap
} from 'lucide-react'
import { useStore } from '../store/useStore'
import { ThemeToggle } from './ThemeToggle'
import { Button } from './ui/Button'
import { GlassCard } from './ui/GlassCard'
import Footer from './Footer'
import AIChatAssistant from './Chat/AIChatAssistant'

const navLinks = [
  { label: 'Dashboard', path: '/dashboard', icon: LayoutDashboard },
  { label: 'My Learning', path: '/my-learning', icon: GraduationCap },
  { label: 'Learning Path', path: '/learning-path', icon: Compass },
  { label: 'Assessments', path: '/assessments', icon: ListChecks },
  { label: 'Profile', path: '/profile', icon: UserCircle }
]

export default function ProtectedLayout({ children }) {
  const navigate = useNavigate()
  const location = useLocation()
  const { user, logout } = useStore()
  const [isSidebarOpen, setIsSidebarOpen] = useState(false)
  const [scrolled, setScrolled] = useState(false)

  useEffect(() => {
    const handleScroll = () => setScrolled(window.scrollY > 20)
    window.addEventListener('scroll', handleScroll)
    return () => window.removeEventListener('scroll', handleScroll)
  }, [])

  const initials = useMemo(() => {
    if (!user) return 'U'
    const name = user.full_name || user.email || 'U'
    return name
      .split(' ')
      .map((part) => part[0])
      .join('')
      .slice(0, 2)
      .toUpperCase()
  }, [user])

  const handleLogout = () => {
    localStorage.removeItem('token')
    logout()
    navigate('/')
  }

  return (
    <div className="min-h-screen bg-background text-foreground font-sans selection:bg-primary/30">
      {/* Floating Glass Navbar */}
      <header 
        className={clsx(
          "fixed top-0 left-0 right-0 z-50 transition-all duration-300 border-b border-transparent",
          scrolled ? "bg-background/80 backdrop-blur-xl border-border shadow-glass" : "bg-transparent"
        )}
      >
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-20 flex items-center justify-between">
          <div className="flex items-center gap-8">
            {/* Menu Button */}
            <button 
              className="text-muted-foreground hover:text-foreground transition-colors p-2 rounded-lg hover:bg-accent"
              onClick={() => setIsSidebarOpen(!isSidebarOpen)}
              aria-label="Toggle Sidebar"
            >
              <Menu className="w-6 h-6" />
            </button>

            {/* Logo */}
            <div className="flex items-center gap-3 cursor-pointer group" onClick={() => navigate('/dashboard')}>
              <div className="relative w-10 h-10 flex items-center justify-center">
                <div className="absolute inset-0 bg-gradient-to-tr from-primary to-secondary rounded-xl blur-lg opacity-50 group-hover:opacity-100 transition-opacity duration-500"></div>
                <div className="relative w-full h-full bg-card rounded-xl border border-border flex items-center justify-center text-xl font-bold text-transparent bg-clip-text bg-gradient-to-r from-primary to-secondary">
                  A
                </div>
              </div>
              <span className="text-xl font-bold tracking-tight text-foreground hidden sm:block">
                ARVIN<span className="text-primary">.AI</span>
              </span>
            </div>
          </div>

          <div className="flex items-center gap-4">
            <ThemeToggle />

            <div className="h-8 w-px bg-border mx-2 hidden md:block"></div>

            <div className="relative group">
              <button className="flex items-center gap-3 pl-2 pr-1 py-1 rounded-full hover:bg-accent transition-colors border border-transparent hover:border-border">
                <div className="w-8 h-8 rounded-full bg-gradient-to-br from-primary to-secondary p-[1px]">
                  <div className="w-full h-full rounded-full bg-card flex items-center justify-center text-xs font-bold text-foreground">
                    {initials}
                  </div>
                </div>
                <div className="hidden md:block text-left">
                  <p className="text-sm font-medium text-foreground leading-none">{user?.full_name?.split(' ')[0]}</p>
                  <p className="text-[10px] text-primary font-medium mt-1 uppercase tracking-wider">Pro Plan</p>
                </div>
                <ChevronDown className="w-4 h-4 text-muted-foreground group-hover:text-foreground transition-colors" />
              </button>
              
              {/* Dropdown Menu */}
              <div className="absolute right-0 top-full mt-2 w-56 bg-card/95 backdrop-blur-xl rounded-2xl shadow-glass border border-border py-2 hidden group-hover:block animate-fade-in origin-top-right z-50 before:absolute before:-top-2 before:left-0 before:w-full before:h-2 before:content-['']">
                <div className="px-4 py-3 border-b border-border">
                  <p className="text-sm font-semibold text-foreground truncate">{user?.full_name}</p>
                  <p className="text-xs text-muted-foreground truncate">{user?.email}</p>
                </div>
                <div className="p-2">
                  <NavLink to="/profile" className="flex items-center gap-2 px-3 py-2 text-sm text-muted-foreground hover:text-foreground hover:bg-accent rounded-lg transition-colors">
                    <UserCircle className="w-4 h-4" /> Profile
                  </NavLink>
                  <NavLink to="/settings" className="flex items-center gap-2 px-3 py-2 text-sm text-muted-foreground hover:text-foreground hover:bg-accent rounded-lg transition-colors">
                    <Sparkles className="w-4 h-4" /> Settings
                  </NavLink>
                </div>
                <div className="border-t border-border p-2">
                  <button onClick={handleLogout} className="flex w-full items-center gap-2 px-3 py-2 text-sm text-destructive hover:text-destructive hover:bg-destructive/10 rounded-lg transition-colors">
                    <LogOut className="w-4 h-4" /> Log Out
                  </button>
                </div>
              </div>
            </div>
          </div>
        </div>
      </header>

      <div className="flex pt-20 min-h-screen relative">
        {/* Sidebar Navigation */}
        <aside className={clsx(
          "fixed inset-y-0 left-0 z-40 w-72 bg-background/95 backdrop-blur-xl border-r border-border transform transition-transform duration-300 ease-in-out pt-20",
          isSidebarOpen ? "translate-x-0" : "-translate-x-full"
        )}>
          <div className="h-full flex flex-col p-4">
            <nav className="space-y-2 flex-1">
              {navLinks.map(({ label, path, icon: Icon }) => {
                const isActive = location.pathname === path
                return (
                  <NavLink
                    key={path}
                    to={path}
                    onClick={() => setIsSidebarOpen(false)}
                    className={clsx(
                      'relative flex items-center gap-3 px-4 py-3 rounded-xl font-medium transition-all duration-300 group overflow-hidden',
                      isActive
                        ? 'text-foreground bg-accent shadow-inner'
                        : 'text-muted-foreground hover:text-foreground hover:bg-accent'
                    )}
                  >
                    {isActive && (
                      <div className="absolute left-0 top-1/2 -translate-y-1/2 w-1 h-8 bg-primary rounded-r-full shadow-[0_0_10px_rgba(99,102,241,0.5)]"></div>
                    )}
                    <Icon className={clsx("w-5 h-5 transition-colors", isActive ? "text-primary" : "text-muted-foreground group-hover:text-foreground")} />
                    <span className="relative z-10">{label}</span>
                    {isActive && (
                      <div className="absolute inset-0 bg-gradient-to-r from-primary/10 to-transparent opacity-50"></div>
                    )}
                  </NavLink>
                )
              })}
            </nav>
          </div>
        </aside>

        {/* Overlay for sidebar */}
        {isSidebarOpen && (
          <div 
            className="fixed inset-0 z-30"
            onClick={() => setIsSidebarOpen(false)}
          />
        )}

        {/* Main Content Area */}
        <div className={clsx(
            "flex-1 flex flex-col min-w-0 overflow-y-auto relative transition-all duration-300"
        )}>
          {/* Background Ambient Glows */}
          <div className="fixed top-20 left-1/4 w-96 h-96 bg-primary/10 rounded-full blur-[128px] pointer-events-none"></div>
          <div className="fixed bottom-20 right-1/4 w-96 h-96 bg-secondary/10 rounded-full blur-[128px] pointer-events-none"></div>

          <main className="flex-1 p-4 sm:p-6 lg:p-8 animate-fade-in relative z-10">
            {children}
          </main>
          <Footer />
        </div>
      </div>
      <AIChatAssistant />
    </div>
  )
}
