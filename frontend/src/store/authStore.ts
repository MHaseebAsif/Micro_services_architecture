import { create } from 'zustand'
import { persist } from 'zustand/middleware'
import { jwtDecode } from 'jwt-decode'
import type { JwtPayload } from '@/types'

interface AuthState {
  accessToken: string | null
  refreshToken: string | null
  userId: string | null
  email: string | null
  tenantId: string | null
  roles: string[]
  pendingEmail: string | null
  setTokens: (access: string, refresh: string) => void
  setUser: (userId: string, email: string, roles?: string[]) => void
  setPendingEmail: (email: string | null) => void
  setTenantId: (tenantId: string) => void
  logout: () => void
  decodeToken: () => JwtPayload | null
  isAuthenticated: () => boolean
}

function parseRoles(roles: unknown): string[] {
  if (Array.isArray(roles)) return roles.map(String)
  if (typeof roles === 'string') {
    try {
      const parsed = JSON.parse(roles)
      return Array.isArray(parsed) ? parsed.map(String) : [roles]
    } catch {
      return roles.split(',').map((r) => r.trim()).filter(Boolean)
    }
  }
  return []
}

export const useAuthStore = create<AuthState>()(
  persist(
    (set, get) => ({
      accessToken: null,
      refreshToken: null,
      userId: null,
      email: null,
      tenantId: null,
      roles: [],
      pendingEmail: null,

      setTokens: (access, refresh) => {
        let tenantId = get().tenantId
        let userId = get().userId
        let roles = get().roles
        try {
          const payload = jwtDecode<JwtPayload>(access)
          userId = payload.sub
          tenantId = payload.tenant_id ?? tenantId
          roles = parseRoles(payload.roles ?? roles)
        } catch {
          /* keep existing */
        }
        set({ accessToken: access, refreshToken: refresh, userId, tenantId, roles })
      },

      setUser: (userId, email, roles = []) => set({ userId, email, roles }),

      setPendingEmail: (email) => set({ pendingEmail: email }),

      setTenantId: (tenantId) => set({ tenantId }),

      logout: () =>
        set({
          accessToken: null,
          refreshToken: null,
          userId: null,
          email: null,
          tenantId: null,
          roles: [],
        }),

      decodeToken: () => {
        const token = get().accessToken
        if (!token) return null
        try {
          return jwtDecode<JwtPayload>(token)
        } catch {
          return null
        }
      },

      isAuthenticated: () => {
        const token = get().accessToken
        if (!token) return false
        try {
          const payload = jwtDecode<JwtPayload>(token)
          return payload.exp * 1000 > Date.now()
        } catch {
          return false
        }
      },
    }),
    { name: 'kb-auth' },
  ),
)
