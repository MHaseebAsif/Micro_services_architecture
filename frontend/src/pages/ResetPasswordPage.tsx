import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { toast } from 'sonner'
import { authApi } from '@/api/auth'
import { getApiErrorMessage } from '@/lib/utils'
import { Button } from '@/components/ui/Button'
import { Input } from '@/components/ui/Input'

export function ResetPasswordPage() {
  const navigate = useNavigate()
  const [token, setToken] = useState('')
  const [newPassword, setNewPassword] = useState('')
  const [loading, setLoading] = useState(false)

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setLoading(true)
    try {
      await authApi.resetPassword({ token, new_password: newPassword })
      toast.success('Password updated! Sign in with your new password.')
      navigate('/login')
    } catch (err) {
      toast.error(getApiErrorMessage(err))
    } finally {
      setLoading(false)
    }
  }

  return (
    <div>
      <h1 className="font-display text-2xl font-bold text-white">New password</h1>
      <p className="mt-2 text-sm text-slate-400">Paste the token from your reset email</p>

      <form onSubmit={handleSubmit} className="mt-8 space-y-4">
        <Input label="Reset token" value={token} onChange={(e) => setToken(e.target.value)} required />
        <Input
          label="New password"
          type="password"
          value={newPassword}
          onChange={(e) => setNewPassword(e.target.value)}
          required
        />
        <Button type="submit" loading={loading} className="w-full" asMotion>
          Update password
        </Button>
      </form>

      <p className="mt-6 text-center text-sm text-slate-400">
        <Link to="/login" className="text-accent-400 hover:underline">
          Back to sign in
        </Link>
      </p>
    </div>
  )
}
