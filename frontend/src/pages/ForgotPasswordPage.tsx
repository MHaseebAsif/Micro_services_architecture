import { useState } from 'react'
import { Link } from 'react-router-dom'
import { toast } from 'sonner'
import { authApi } from '@/api/auth'
import { getApiErrorMessage } from '@/lib/utils'
import { Button } from '@/components/ui/Button'
import { Input } from '@/components/ui/Input'

export function ForgotPasswordPage() {
  const [email, setEmail] = useState('')
  const [loading, setLoading] = useState(false)
  const [sent, setSent] = useState(false)

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setLoading(true)
    try {
      await authApi.forgotPassword(email)
      setSent(true)
      toast.success('Reset instructions sent if account exists')
    } catch (err) {
      toast.error(getApiErrorMessage(err))
    } finally {
      setLoading(false)
    }
  }

  return (
    <div>
      <h1 className="font-display text-2xl font-bold text-white">Reset password</h1>
      <p className="mt-2 text-sm text-slate-400">
        {sent ? 'Check your email for the reset token' : "We'll send reset instructions to your email"}
      </p>

      {!sent ? (
        <form onSubmit={handleSubmit} className="mt-8 space-y-4">
          <Input label="Email" type="email" value={email} onChange={(e) => setEmail(e.target.value)} required />
          <Button type="submit" loading={loading} className="w-full" asMotion>
            Send reset link
          </Button>
        </form>
      ) : (
        <div className="mt-8">
          <Link to="/reset-password">
            <Button className="w-full">Enter reset token</Button>
          </Link>
        </div>
      )}

      <p className="mt-6 text-center text-sm text-slate-400">
        <Link to="/login" className="text-accent-400 hover:underline">
          Back to sign in
        </Link>
      </p>
    </div>
  )
}
