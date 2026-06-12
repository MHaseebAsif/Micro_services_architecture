import api from './client'
import type { UserProfile } from '@/types'

export const usersApi = {
  me: () => api.get<UserProfile>('/api/users/me'),

  updateMe: (body: { full_name?: string }) => api.patch<UserProfile>('/api/users/me', body),

  getById: (userId: string) => api.get<UserProfile>(`/api/users/${userId}`),
}
