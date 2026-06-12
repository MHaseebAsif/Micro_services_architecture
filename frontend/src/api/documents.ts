import api from './client'

import type { Collection, Document, DocumentUploadResponse } from '@/types'



type Paginated<T> = { items: T[]; total: number }



export const documentsApi = {

  listCollections: () =>

    api.get<Paginated<Collection>>('/api/document/collections').then((res) => ({

      ...res,

      data: res.data.items,

    })),



  createCollection: (body: { name: string; description?: string }) =>

    api.post<Collection>('/api/document/collections', body),



  getCollection: (id: string) => api.get<Collection>(`/api/document/collections/${id}`),



  updateCollection: (id: string, body: { name?: string; description?: string }) =>

    api.patch<Collection>(`/api/document/collections/${id}`, body),



  deleteCollection: (id: string) => api.delete(`/api/document/collections/${id}`),



  listDocuments: () =>

    api.get<Paginated<Document>>('/api/document/documents').then((res) => ({

      ...res,

      data: res.data.items,

    })),



  uploadFile: (file: File, title?: string) => {

    const form = new FormData()

    form.append('file', file)

    if (title) form.append('title', title)

    return api.post<Document>('/api/document/documents/upload', form, {

      headers: { 'Content-Type': 'multipart/form-data' },

      timeout: 180000,

    })

  },



  uploadDocument: (body: {

    title: string

    filename: string

    mime_type: string

    file_size: number

    collection_id?: string

  }) => api.post<DocumentUploadResponse>('/api/document/documents', body),



  getDocument: (id: string) => api.get<Document>(`/api/document/documents/${id}`),



  updateDocument: (id: string, body: { title?: string; enabled?: boolean }) =>

    api.patch<Document>(`/api/document/documents/${id}`, body),



  updateStatus: (id: string, status: Document['status']) =>

    api.patch<Document>(`/api/document/documents/${id}/status`, { status }),



  deleteDocument: (id: string) => api.delete(`/api/document/documents/${id}`),

  reindexDocument: (id: string) =>
    api.post<Document>(`/api/document/documents/${id}/reindex`, undefined, { timeout: 180000 }),
}


