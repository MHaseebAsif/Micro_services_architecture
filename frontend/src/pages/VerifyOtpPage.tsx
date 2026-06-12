import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { toast } from 'sonner'
import { authApi } from '@/api/auth'
import { useAuthStore } from '@/store/authStore'
import { getApiErrorMessage } from '@/lib/utils'
import { Button } from '@/components/ui/Button'
import { Input } from '@/components/ui/Input'

export function VerifyOtpPage() {
  const navigate = useNavigate()
  const { pendingEmail, setPendingEmail } = useAuthStore()
  const [email, setEmail] = useState(pendingEmail ?? '')
  const [otp, setOtp] = useState('')
  const [loading, setLoading] = useState(false)
  const [resending, setResending] = useState(false)

  const handleVerify = async (e: React.FormEvent) => {
    e.preventDefault()
    setLoading(true)
    try {
      await authApi.verifyOtp({ email, otp })
      setPendingEmail(null)
      toast.success('Email verified! You can now sign in.')
      navigate('/login')
    } catch (err) {
      toast.error(getApiErrorMessage(err))
    } finally {
      setLoading(false)
    }
  }

  const handleResend = async () => {
    setResending(true)
    try {
      await authApi.resendOtp({ email, purpose: 'signup' })
      toast.success('OTP resent to your email')
    } catch (err) {
      toast.error(getApiErrorMessage(err))
    } finally {
      setResending(false)
    }
  }

  return (
    <div>
      <h1 className="font-display text-2xl font-bold text-white">Verify email</h1>
      <p className="mt-2 text-sm text-slate-400">Enter the 6-digit code sent to your email</p>
      <p className="mt-1 text-xs text-slate-500">
        Check your inbox and spam folder. OTP is sent to the email you signed up with.
      </p>

      <form onSubmit={handleVerify} className="mt-8 space-y-4">
        <Input label="Email" type="email" value={email} onChange={(e) => setEmail(e.target.value)} required />
        <Input
          label="OTP code"
          value={otp}
          onChange={(e) => setOtp(e.target.value.replace(/\D/g, '').slice(0, 6))}
          placeholder="000000"
          maxLength={6}
          required
        />
        <Button type="submit" loading={loading} className="w-full" asMotion>
          Verify
        </Button>
      </form>

      <div className="mt-4 flex flex-col gap-2 text-center text-sm">
        <button
          type="button"
          onClick={handleResend}
          disabled={resending}
          className="text-accent-400 hover:underline disabled:opacity-50"
        >
          {resending ? 'Sending…' : 'Resend OTP'}
        </button>
        <Link to="/login" className="text-slate-400 hover:text-white">
          Back to sign in
        </Link>
      </div>
    </div>
  )
}
