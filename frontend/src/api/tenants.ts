import api from './client'
import type { RBACInfo, Tenant, TenantMember } from '@/types'

export const tenantsApi = {
  list: () => api.get<Tenant[]>('/api/tenants'),

  create: (body: { name: string }) => api.post<Tenant>('/api/tenants', body),

  get: (tenantId: string) => api.get<Tenant>(`/api/tenants/${tenantId}`),

  update: (tenantId: string, body: { name?: string }) =>
    api.patch<Tenant>(`/api/tenants/${tenantId}`, body),

  delete: (tenantId: string) => api.delete(`/api/tenants/${tenantId}`),

  members: (tenantId: string) => api.get<TenantMember[]>(`/api/tenants/${tenantId}/members`),

  addMember: (tenantId: string, body: { user_id: string; role: string }) =>
    api.post<TenantMember>(`/api/tenants/${tenantId}/members`, body),

  changeRole: (tenantId: string, memberUserId: string, body: { role: string }) =>
    api.patch<TenantMember>(`/api/tenants/${tenantId}/members/${memberUserId}`, body),

  rbac: (tenantId: string) => api.get<RBACInfo>(`/api/tenants/${tenantId}/rbac`),
}
