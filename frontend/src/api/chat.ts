import api from './client'
import type { ChatMessage, ChatSession } from '@/types'

export const chatApi = {
  createSession: (body: { tenant_id: string; user_id: string; title?: string }) =>
    api.post<ChatSession>('/api/chat', body),

  listSessions: (tenantId: string, userId: string) =>
    api.get<ChatSession[]>(`/api/chat?tenant_id=${tenantId}&user_id=${userId}`),

  getHistory: (sessionId: string, tenantId: string) =>
    api.get<{ messages?: ChatMessage[] } & ChatSession>(`/api/chat/${sessionId}?tenant_id=${tenantId}`),

  sendMessage: (sessionId: string, tenantId: string, body: { content: string; user_id: string }) =>
    api.post(`/api/chat/${sessionId}/messages?tenant_id=${tenantId}`, body),
}
