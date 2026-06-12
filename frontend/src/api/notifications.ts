import api from './client'
import type { Notification } from '@/types'

export const notificationsApi = {
  list: () => api.get<Notification[]>('/api/notifications'),

  markRead: (id: string) => api.patch<Notification>(`/api/notifications/${id}/read`),

  testEmail: (body: { email: string; template: 'otp_email' | 'welcome_email' }) =>
    api.post('/api/notifications/test-email', body),
}
