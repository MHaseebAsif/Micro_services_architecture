import api from './client'
import type { LoginResponse, PermissionInfo, RoleInfo, SignupResponse } from '@/types'

export const authApi = {
  signup: (body: { name: string; email: string; password: string }) =>
    api.post<SignupResponse>('/api/auth/signup', body),

  verifyOtp: (body: { email: string; otp: string }) =>
    api.post('/api/auth/verify-otp', body),

  resendOtp: (body: { email: string; purpose: string }) =>
    api.post('/api/auth/resend-otp', body),

  login: (body: { email: string; password: string }) =>
    api.post<LoginResponse>('/api/auth/login', body),

  refresh: (refresh_token: string) =>
    api.post<{ access_token: string; refresh_token: string }>('/api/auth/refresh', { refresh_token }),

  logout: () => api.post('/api/auth/logout'),

  forgotPassword: (email: string) =>
    api.post('/api/auth/forgot-password', { email }),

  resetPassword: (body: { token: string; new_password: string }) =>
    api.post('/api/auth/reset-password', body),

  jwks: () => api.get('/api/auth/.well-known/jwks.json'),

  myRoles: () => api.get<RoleInfo>('/api/auth/me/roles'),

  myPermissions: () => api.get<PermissionInfo>('/api/auth/me/permissions'),
}
