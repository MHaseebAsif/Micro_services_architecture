import { Navigate, Outlet } from 'react-router-dom'
import { useAuthStore } from '@/store/authStore'

export function ProtectedRoute() {
  const authenticated = useAuthStore((s) => s.isAuthenticated())
  if (!authenticated) {
    return <Navigate to="/login" replace />
  }
  return <Outlet />
}

export function PublicRoute() {
  const authenticated = useAuthStore((s) => s.isAuthenticated())
  if (authenticated) {
    return <Navigate to="/dashboard" replace />
  }
  return <Outlet />
}
