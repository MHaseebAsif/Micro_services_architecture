import axios, { type AxiosError, type InternalAxiosRequestConfig } from 'axios'
import { useAuthStore } from '@/store/authStore'

const baseURL = import.meta.env.VITE_API_URL || ''

export const api = axios.create({
  baseURL,
  headers: { 'Content-Type': 'application/json' },
  timeout: 60000,
})

let refreshPromise: Promise<string | null> | null = null

async function refreshAccessToken(): Promise<string | null> {
  const { refreshToken, setTokens, logout } = useAuthStore.getState()
  if (!refreshToken) {
    logout()
    return null
  }
  try {
    const { data } = await axios.post<{ access_token: string; refresh_token: string }>(
      `${baseURL}/api/auth/refresh`,
      { refresh_token: refreshToken },
    )
    setTokens(data.access_token, data.refresh_token)
    return data.access_token
  } catch {
    logout()
    return null
  }
}

api.interceptors.request.use((config: InternalAxiosRequestConfig) => {
  const token = useAuthStore.getState().accessToken
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

const GATEWAY_RETRY_STATUSES = new Set([502, 503, 504])
const GATEWAY_MAX_RETRIES = 4

function wait(ms: number) {
  return new Promise((resolve) => setTimeout(resolve, ms))
}

api.interceptors.response.use(
  (response) => response,
  async (error: AxiosError) => {
    const original = error.config as InternalAxiosRequestConfig & {
      _retry?: boolean
      _gatewayRetry?: number
    }
    if (!original) return Promise.reject(error)

    const status = error.response?.status
    if (status && GATEWAY_RETRY_STATUSES.has(status)) {
      original._gatewayRetry = (original._gatewayRetry ?? 0) + 1
      if (original._gatewayRetry <= GATEWAY_MAX_RETRIES) {
        await wait(original._gatewayRetry * 1500)
        return api(original)
      }
    }

    if (status === 401 && !original._retry) {
      original._retry = true
      if (!refreshPromise) {
        refreshPromise = refreshAccessToken().finally(() => {
          refreshPromise = null
        })
      }
      const newToken = await refreshPromise
      if (newToken) {
        original.headers.Authorization = `Bearer ${newToken}`
        return api(original)
      }
    }
    return Promise.reject(error)
  },
)

export default api
