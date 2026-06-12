import api from './client'
import type { EmbedResponse, RetrieveResponse } from '@/types'

export const aiApi = {
  embed: (body: {
    text: string
    tenant_id: string
    document_id: string
    chunk_id: string
  }) => api.post<EmbedResponse>('/api/ai/embed', body),

  retrieve: (body: { query: string; tenant_id: string; top_k?: number }) =>
    api.post<RetrieveResponse>('/api/ai/retrieve', body),

  index: (body: { document_id: string; tenant_id: string; chunk_ids: string[] }) =>
    api.post('/api/ai/index', body),
}
