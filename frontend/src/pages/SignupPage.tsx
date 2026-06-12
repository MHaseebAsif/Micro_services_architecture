import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { toast } from 'sonner'
import { authApi } from '@/api/auth'
import { useAuthStore } from '@/store/authStore'
import { getApiErrorMessage } from '@/lib/utils'
import { Button } from '@/components/ui/Button'
import { Input } from '@/components/ui/Input'

export function SignupPage() {
  const navigate = useNavigate()
  const setPendingEmail = useAuthStore((s) => s.setPendingEmail)
  const [name, setName] = useState('')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [loading, setLoading] = useState(false)

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setLoading(true)
    try {
      await authApi.signup({ name, email, password })
      setPendingEmail(email)
      toast.success('Account created! Check your email for OTP.')
      navigate('/verify-otp')
    } catch (err) {
      toast.error(getApiErrorMessage(err))
    } finally {
      setLoading(false)
    }
  }

  return (
    <div>
      <h1 className="font-display text-2xl font-bold text-white">Create account</h1>
      <p className="mt-2 text-sm text-slate-400">Start building your AI knowledge base</p>

      <form onSubmit={handleSubmit} className="mt-8 space-y-4">
        <Input label="Full name" value={name} onChange={(e) => setName(e.target.value)} required />
        <Input label="Email" type="email" value={email} onChange={(e) => setEmail(e.target.value)} required />
        <Input
          label="Password"
          type="password"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          required
          hint="Min 8 characters with uppercase, lowercase, and number"
        />
        <Button type="submit" loading={loading} className="w-full" asMotion>
          Create account
        </Button>
      </form>

      <p className="mt-6 text-center text-sm text-slate-400">
        Already have an account?{' '}
        <Link to="/login" className="text-accent-400 hover:underline">
          Sign in
        </Link>
      </p>
    </div>
  )
}
