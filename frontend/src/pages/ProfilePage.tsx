import { useState } from 'react'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { toast } from 'sonner'
import { authApi } from '@/api/auth'
import { usersApi } from '@/api/users'
import { useAuthStore } from '@/store/authStore'
import { getApiErrorMessage, formatDate } from '@/lib/utils'
import { PageTransition } from '@/components/motion/PageTransition'
import { Card } from '@/components/ui/Card'
import { Badge } from '@/components/ui/Badge'
import { Button } from '@/components/ui/Button'
import { Input } from '@/components/ui/Input'
import { PageLoader } from '@/components/ui/Spinner'

export function ProfilePage() {
  const queryClient = useQueryClient()
  const { userId, email, roles } = useAuthStore()
  const [fullName, setFullName] = useState('')

  const { data: profile, isLoading } = useQuery({
    queryKey: ['profile'],
    queryFn: async () => {
      const { data } = await usersApi.me()
      setFullName(data.full_name ?? data.name ?? '')
      return data
    },
  })

  const { data: rolesData } = useQuery({
    queryKey: ['my-roles'],
    queryFn: async () => (await authApi.myRoles()).data,
  })

  const { data: permissions } = useQuery({
    queryKey: ['my-permissions'],
    queryFn: async () => (await authApi.myPermissions()).data,
  })

  const updateMutation = useMutation({
    mutationFn: () => usersApi.updateMe({ full_name: fullName }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['profile'] })
      toast.success('Profile updated')
    },
    onError: (err) => toast.error(getApiErrorMessage(err)),
  })

  if (isLoading) return <PageLoader />

  return (
    <PageTransition>
      <h1 className="font-display text-3xl font-bold text-white">Profile</h1>
      <p className="mt-1 text-slate-400">Manage your account settings</p>

      <div className="mt-8 grid gap-6 lg:grid-cols-2">
        <Card>
          <h2 className="mb-4 font-display font-semibold text-white">Account details</h2>
          <form
            onSubmit={(e) => {
              e.preventDefault()
              updateMutation.mutate()
            }}
            className="space-y-4"
          >
            <Input label="Full name" value={fullName} onChange={(e) => setFullName(e.target.value)} />
            <Input label="Email" value={profile?.email ?? email ?? ''} disabled />
            <Button type="submit" loading={updateMutation.isPending}>
              Save changes
            </Button>
          </form>
        </Card>

        <Card>
          <h2 className="mb-4 font-display font-semibold text-white">Identity</h2>
          <dl className="space-y-3 text-left text-sm">
            <div className="flex justify-between">
              <dt className="text-slate-500">User ID</dt>
              <dd className="font-mono text-slate-300">{userId ?? profile?.id}</dd>
            </div>
            <div className="flex justify-between">
              <dt className="text-slate-500">Verified</dt>
              <dd>
                <Badge variant={profile?.is_verified ? 'success' : 'warning'}>
                  {profile?.is_verified ? 'Yes' : 'Pending'}
                </Badge>
              </dd>
            </div>
            <div className="flex justify-between">
              <dt className="text-slate-500">Joined</dt>
              <dd className="text-slate-300">{formatDate(profile?.created_at)}</dd>
            </div>
          </dl>
        </Card>

        <Card className="lg:col-span-2">
          <h2 className="mb-4 font-display font-semibold text-white">Roles & permissions</h2>
          <div className="grid gap-4 md:grid-cols-2">
            <div>
              <p className="mb-2 text-xs uppercase text-slate-500">Roles</p>
              <div className="flex flex-wrap gap-2">
                {(rolesData?.roles ?? roles).map((r) => (
                  <Badge key={r} variant="violet">
                    {r}
                  </Badge>
                ))}
              </div>
            </div>
            <div>
              <p className="mb-2 text-xs uppercase text-slate-500">Permissions</p>
              <div className="flex flex-wrap gap-1">
                {permissions?.permissions?.map((p) => (
                  <Badge key={p} variant="accent">
                    {p}
                  </Badge>
                ))}
              </div>
            </div>
          </div>
        </Card>
      </div>
    </PageTransition>
  )
}
