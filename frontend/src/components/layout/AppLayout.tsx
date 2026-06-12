import { useEffect } from 'react'
import { NavLink, Outlet, useNavigate } from 'react-router-dom'
import { motion } from 'framer-motion'
import {
  Bell,
  FolderOpen,
  HeartPulse,
  LayoutDashboard,
  LogOut,
  MessageSquare,
  Settings,
  Sparkles,
  Users,
} from 'lucide-react'
import { useQuery } from '@tanstack/react-query'
import { authApi } from '@/api/auth'
import { usersApi } from '@/api/users'
import { useAuthStore } from '@/store/authStore'
import { cn } from '@/lib/utils'
import { Button } from '@/components/ui/Button'

const nav = [
  { to: '/dashboard', icon: LayoutDashboard, label: 'Dashboard' },
  { to: '/profile', icon: Settings, label: 'Profile' },
  { to: '/tenants', icon: Users, label: 'Tenants' },
  { to: '/documents', icon: FolderOpen, label: 'Documents' },
  { to: '/chat', icon: MessageSquare, label: 'Chat' },
  { to: '/notifications', icon: Bell, label: 'Notifications' },
  { to: '/resilience', icon: HeartPulse, label: 'Resilience' },
]

export function AppLayout() {
  const navigate = useNavigate()
  const { email, logout, setTenantId } = useAuthStore()

  const { data: profile } = useQuery({
    queryKey: ['profile'],
    queryFn: async () => (await usersApi.me()).data,
  })

  useEffect(() => {
    if (profile?.default_tenant_id) {
      setTenantId(profile.default_tenant_id)
    }
  }, [profile?.default_tenant_id, setTenantId])

  const handleLogout = async () => {
    try {
      await authApi.logout()
    } catch {
      /* ignore */
    }
    logout()
    navigate('/login')
  }

  return (
    <div className="flex min-h-screen">
      <aside className="fixed inset-y-0 left-0 z-40 hidden w-64 flex-col border-r border-white/10 bg-surface-900/80 backdrop-blur-xl lg:flex">
        <div className="flex items-center gap-2 border-b border-white/10 px-6 py-5">
          <motion.div
            animate={{ rotate: [0, 360] }}
            transition={{ duration: 20, repeat: Infinity, ease: 'linear' }}
            className="rounded-xl bg-gradient-to-br from-accent-500 to-violet-500 p-2"
          >
            <Sparkles className="h-5 w-5 text-white" />
          </motion.div>
          <div>
            <p className="font-display text-sm font-bold text-white">KnowledgeBase</p>
            <p className="text-xs text-slate-500">AI SaaS Platform</p>
          </div>
        </div>

        <nav className="flex-1 space-y-1 p-4">
          {nav.map(({ to, icon: Icon, label }) => (
            <NavLink
              key={to}
              to={to}
              className={({ isActive }) =>
                cn(
                  'group flex items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-medium transition-all',
                  isActive
                    ? 'bg-gradient-to-r from-accent-500/20 to-violet-500/10 text-accent-400'
                    : 'text-slate-400 hover:bg-white/5 hover:text-white',
                )
              }
            >
              <Icon className="h-4 w-4 shrink-0" />
              {label}
            </NavLink>
          ))}
        </nav>

        <div className="border-t border-white/10 p-4">
          <p className="truncate text-xs text-slate-500">{email ?? profile?.email}</p>
          <Button variant="ghost" className="mt-2 w-full justify-start" onClick={handleLogout}>
            <LogOut className="h-4 w-4" />
            Sign out
          </Button>
        </div>
      </aside>

      <div className="flex flex-1 flex-col lg:pl-64">
        <header className="sticky top-0 z-30 border-b border-white/10 bg-surface-950/80 px-4 py-4 backdrop-blur-xl lg:px-8">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2 lg:hidden">
              <Sparkles className="h-5 w-5 text-accent-400" />
              <span className="font-display font-bold text-white">KB</span>
            </div>
            <p className="hidden text-sm text-slate-400 lg:block">
              Welcome back, <span className="text-white">{profile?.full_name ?? email}</span>
            </p>
            <div className="flex gap-2 lg:hidden">
              <Button variant="ghost" className="!p-2" onClick={() => navigate('/notifications')}>
                <Bell className="h-4 w-4" />
              </Button>
              <Button variant="ghost" className="!p-2" onClick={handleLogout}>
                <LogOut className="h-4 w-4" />
              </Button>
            </div>
          </div>
          <nav className="mt-3 flex gap-2 overflow-x-auto pb-1 lg:hidden">
            {nav.map(({ to, label }) => (
              <NavLink
                key={to}
                to={to}
                className={({ isActive }) =>
                  cn(
                    'shrink-0 rounded-full px-3 py-1 text-xs font-medium',
                    isActive ? 'bg-accent-500/20 text-accent-400' : 'bg-white/5 text-slate-400',
                  )
                }
              >
                {label}
              </NavLink>
            ))}
          </nav>
        </header>

        <main className="flex-1 p-4 lg:p-8">
          <Outlet />
        </main>
      </div>
    </div>
  )
}
