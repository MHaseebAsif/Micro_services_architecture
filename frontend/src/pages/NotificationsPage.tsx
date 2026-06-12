import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { motion } from 'framer-motion'
import { Bell, Mail } from 'lucide-react'
import { toast } from 'sonner'
import { notificationsApi } from '@/api/notifications'
import { useAuthStore } from '@/store/authStore'
import { getApiErrorMessage, formatDate } from '@/lib/utils'
import { PageTransition } from '@/components/motion/PageTransition'
import { Card } from '@/components/ui/Card'
import { Badge } from '@/components/ui/Badge'
import { Button } from '@/components/ui/Button'
import { EmptyState } from '@/components/ui/EmptyState'
import { PageLoader } from '@/components/ui/Spinner'

export function NotificationsPage() {
  const queryClient = useQueryClient()
  const { email } = useAuthStore()

  const { data: notifications, isLoading } = useQuery({
    queryKey: ['notifications'],
    queryFn: async () => (await notificationsApi.list()).data,
  })

  const markReadMutation = useMutation({
    mutationFn: (id: string) => notificationsApi.markRead(id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['notifications'] })
      toast.success('Marked as read')
    },
    onError: (err) => toast.error(getApiErrorMessage(err)),
  })

  const testEmailMutation = useMutation({
    mutationFn: (template: 'otp_email' | 'welcome_email') =>
      notificationsApi.testEmail({ email: email!, template }),
    onSuccess: () => toast.success('Test email queued'),
    onError: (err) => toast.error(getApiErrorMessage(err)),
  })

  if (isLoading) return <PageLoader />

  return (
    <PageTransition>
      <div className="mb-8 flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="font-display text-3xl font-bold text-white">Notifications</h1>
          <p className="mt-1 text-slate-400">Alerts and email delivery status</p>
        </div>
        <div className="flex gap-2">
          <Button variant="secondary" onClick={() => testEmailMutation.mutate('otp_email')}>
            <Mail className="h-4 w-4" /> Test OTP
          </Button>
          <Button variant="secondary" onClick={() => testEmailMutation.mutate('welcome_email')}>
            <Mail className="h-4 w-4" /> Test Welcome
          </Button>
        </div>
      </div>

      {!notifications?.length ? (
        <EmptyState icon={Bell} title="No notifications" description="You're all caught up." />
      ) : (
        <div className="space-y-3">
          {notifications.map((n, i) => (
            <motion.div
              key={n.id}
              initial={{ opacity: 0, x: -10 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ delay: i * 0.04 }}
            >
              <Card className="flex items-start justify-between gap-4 text-left">
                <div className="min-w-0 flex-1">
                  <div className="flex items-center gap-2">
                    <h3 className="font-medium text-white">{n.title ?? n.type ?? 'Notification'}</h3>
                    {!n.is_read && <Badge variant="accent">Unread</Badge>}
                  </div>
                  <p className="mt-2 line-clamp-3 text-sm text-slate-400">{n.body}</p>
                  <p className="mt-2 text-xs text-slate-600">{formatDate(n.created_at)}</p>
                </div>
                {!n.is_read && (
                  <Button variant="outline" onClick={() => markReadMutation.mutate(n.id)}>
                    Mark read
                  </Button>
                )}
              </Card>
            </motion.div>
          ))}
        </div>
      )}
    </PageTransition>
  )
}
