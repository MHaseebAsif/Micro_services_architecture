import { Link } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { motion } from 'framer-motion'
import {
  Bell,
  Brain,
  FileText,
  FolderOpen,
  MessageSquare,
  Shield,
  Users,
} from 'lucide-react'
import { authApi } from '@/api/auth'
import { documentsApi } from '@/api/documents'
import { chatApi } from '@/api/chat'
import { notificationsApi } from '@/api/notifications'
import { tenantsApi } from '@/api/tenants'
import { useAuthStore } from '@/store/authStore'
import { PageTransition, StaggerContainer, StaggerItem } from '@/components/motion/PageTransition'
import { Card } from '@/components/ui/Card'
import { Badge } from '@/components/ui/Badge'
import { PageLoader } from '@/components/ui/Spinner'

const quickLinks = [
  { to: '/documents', icon: FileText, label: 'Documents', color: 'text-accent-400' },
  { to: '/chat', icon: MessageSquare, label: 'Chat', color: 'text-violet-400' },
  { to: '/ai', icon: Brain, label: 'AI Studio', color: 'text-emerald-400' },
  { to: '/tenants', icon: Users, label: 'Tenants', color: 'text-amber-400' },
]

export function DashboardPage() {
  const { userId, tenantId, roles } = useAuthStore()

  const { data: rolesData } = useQuery({
    queryKey: ['my-roles'],
    queryFn: async () => (await authApi.myRoles()).data,
  })

  const { data: permissions } = useQuery({
    queryKey: ['my-permissions'],
    queryFn: async () => (await authApi.myPermissions()).data,
  })

  const { data: tenants, isLoading: tenantsLoading } = useQuery({
    queryKey: ['tenants'],
    queryFn: async () => (await tenantsApi.list()).data,
  })

  const { data: documents } = useQuery({
    queryKey: ['documents'],
    queryFn: async () => (await documentsApi.listDocuments()).data,
    enabled: !!tenantId,
  })

  const { data: collections } = useQuery({
    queryKey: ['collections'],
    queryFn: async () => (await documentsApi.listCollections()).data,
    enabled: !!tenantId,
  })

  const { data: notifications } = useQuery({
    queryKey: ['notifications'],
    queryFn: async () => (await notificationsApi.list()).data,
  })

  const { data: chats } = useQuery({
    queryKey: ['chats', tenantId, userId],
    queryFn: async () => (await chatApi.listSessions(tenantId!, userId!)).data,
    enabled: !!tenantId && !!userId,
  })

  if (tenantsLoading) return <PageLoader />

  const unread = notifications?.filter((n) => !n.is_read).length ?? 0

  return (
    <PageTransition>
      <div className="mb-8">
        <motion.h1
          initial={{ opacity: 0, x: -20 }}
          animate={{ opacity: 1, x: 0 }}
          className="font-display text-3xl font-bold text-white"
        >
          Dashboard
        </motion.h1>
        <p className="mt-1 text-slate-400">Overview of your knowledge workspace</p>
      </div>

      <StaggerContainer className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        {[
          { label: 'Collections', value: collections?.length ?? 0, icon: FolderOpen },
          { label: 'Documents', value: documents?.length ?? 0, icon: FileText },
          { label: 'Chat sessions', value: chats?.length ?? 0, icon: MessageSquare },
          { label: 'Unread alerts', value: unread, icon: Bell },
        ].map((stat, i) => (
          <StaggerItem key={stat.label}>
            <Card delay={i * 0.05} className="flex items-center gap-4">
              <div className="rounded-xl bg-white/5 p-3">
                <stat.icon className="h-6 w-6 text-accent-400" />
              </div>
              <div className="text-left">
                <p className="text-2xl font-bold text-white">{stat.value}</p>
                <p className="text-sm text-slate-400">{stat.label}</p>
              </div>
            </Card>
          </StaggerItem>
        ))}
      </StaggerContainer>

      <div className="mt-8 grid gap-6 lg:grid-cols-2">
        <Card>
          <div className="mb-4 flex items-center gap-2">
            <Shield className="h-5 w-5 text-violet-400" />
            <h2 className="font-display font-semibold text-white">Your access</h2>
          </div>
          <div className="space-y-3 text-left">
            <div>
              <p className="mb-2 text-xs uppercase tracking-wider text-slate-500">Roles</p>
              <div className="flex flex-wrap gap-2">
                {(rolesData?.roles ?? roles).map((r) => (
                  <Badge key={r} variant="violet">
                    {r}
                  </Badge>
                ))}
              </div>
            </div>
            <div>
              <p className="mb-2 text-xs uppercase tracking-wider text-slate-500">Permissions</p>
              <div className="flex max-h-24 flex-wrap gap-1 overflow-y-auto">
                {permissions?.permissions?.slice(0, 12).map((p) => (
                  <Badge key={p} variant="accent">
                    {p}
                  </Badge>
                ))}
                {(permissions?.permissions?.length ?? 0) > 12 && (
                  <Badge>+{(permissions?.permissions?.length ?? 0) - 12} more</Badge>
                )}
              </div>
            </div>
          </div>
        </Card>

        <Card>
          <h2 className="mb-4 font-display font-semibold text-white">Quick actions</h2>
          <div className="grid grid-cols-2 gap-3">
            {quickLinks.map(({ to, icon: Icon, label, color }) => (
              <Link
                key={to}
                to={to}
                className="flex items-center gap-3 rounded-xl border border-white/10 bg-white/[0.02] p-4 transition-all hover:border-accent-400/30 hover:bg-white/5"
              >
                <Icon className={`h-5 w-5 ${color}`} />
                <span className="text-sm font-medium text-white">{label}</span>
              </Link>
            ))}
          </div>
        </Card>
      </div>

      {tenants && tenants.length > 0 && (
        <Card className="mt-6">
          <h2 className="mb-4 font-display font-semibold text-white">Workspaces</h2>
          <div className="space-y-2">
            {tenants.slice(0, 5).map((t) => (
              <Link
                key={t.id}
                to={`/tenants/${t.id}`}
                className="flex items-center justify-between rounded-xl px-4 py-3 transition-colors hover:bg-white/5"
              >
                <span className="text-white">{t.name}</span>
                <Badge variant="default">{t.id.slice(0, 8)}…</Badge>
              </Link>
            ))}
          </div>
        </Card>
      )}
    </PageTransition>
  )
}
