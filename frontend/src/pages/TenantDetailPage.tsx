import { useState } from 'react'
import { useNavigate, useParams } from 'react-router-dom'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { toast } from 'sonner'
import { tenantsApi } from '@/api/tenants'
import { getApiErrorMessage } from '@/lib/utils'
import { PageTransition } from '@/components/motion/PageTransition'
import { Card } from '@/components/ui/Card'
import { Badge } from '@/components/ui/Badge'
import { Button } from '@/components/ui/Button'
import { Input } from '@/components/ui/Input'
import { Modal } from '@/components/ui/Modal'
import { PageLoader } from '@/components/ui/Spinner'

export function TenantDetailPage() {
  const { tenantId } = useParams<{ tenantId: string }>()
  const navigate = useNavigate()
  const queryClient = useQueryClient()
  const [editName, setEditName] = useState('')
  const [memberUserId, setMemberUserId] = useState('')
  const [memberRole, setMemberRole] = useState('member')
  const [addOpen, setAddOpen] = useState(false)

  const { data: tenant, isLoading } = useQuery({
    queryKey: ['tenant', tenantId],
    queryFn: async () => {
      const { data } = await tenantsApi.get(tenantId!)
      setEditName(data.name)
      return data
    },
    enabled: !!tenantId,
  })

  const { data: members } = useQuery({
    queryKey: ['tenant-members', tenantId],
    queryFn: async () => (await tenantsApi.members(tenantId!)).data,
    enabled: !!tenantId,
  })

  const { data: rbac } = useQuery({
    queryKey: ['tenant-rbac', tenantId],
    queryFn: async () => (await tenantsApi.rbac(tenantId!)).data,
    enabled: !!tenantId,
  })

  const updateMutation = useMutation({
    mutationFn: () => tenantsApi.update(tenantId!, { name: editName }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['tenant', tenantId] })
      toast.success('Workspace updated')
    },
    onError: (err) => toast.error(getApiErrorMessage(err)),
  })

  const deleteMutation = useMutation({
    mutationFn: () => tenantsApi.delete(tenantId!),
    onSuccess: () => {
      toast.success('Workspace deleted')
      navigate('/tenants')
    },
    onError: (err) => toast.error(getApiErrorMessage(err)),
  })

  const addMemberMutation = useMutation({
    mutationFn: () => tenantsApi.addMember(tenantId!, { user_id: memberUserId, role: memberRole }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['tenant-members', tenantId] })
      setAddOpen(false)
      setMemberUserId('')
      toast.success('Member added')
    },
    onError: (err) => toast.error(getApiErrorMessage(err)),
  })

  if (isLoading) return <PageLoader />

  return (
    <PageTransition>
      <h1 className="font-display text-3xl font-bold text-white">{tenant?.name}</h1>
      <p className="mt-1 font-mono text-sm text-slate-500">{tenantId}</p>

      <div className="mt-8 grid gap-6 lg:grid-cols-2">
        <Card>
          <h2 className="mb-4 font-display font-semibold text-white">Settings</h2>
          <form
            onSubmit={(e) => {
              e.preventDefault()
              updateMutation.mutate()
            }}
            className="space-y-4"
          >
            <Input label="Name" value={editName} onChange={(e) => setEditName(e.target.value)} />
            <div className="flex gap-2">
              <Button type="submit" loading={updateMutation.isPending}>
                Save
              </Button>
              <Button
                variant="danger"
                type="button"
                onClick={() => {
                  if (confirm('Delete this workspace?')) deleteMutation.mutate()
                }}
                loading={deleteMutation.isPending}
              >
                Delete
              </Button>
            </div>
          </form>
        </Card>

        <Card>
          <h2 className="mb-4 font-display font-semibold text-white">Your RBAC</h2>
          {rbac && (
            <div className="space-y-3 text-left">
              <p>
                Role: <Badge variant="violet">{rbac.role}</Badge>
              </p>
              <div className="flex flex-wrap gap-1">
                {rbac.permissions.map((p) => (
                  <Badge key={p} variant="accent">
                    {p}
                  </Badge>
                ))}
              </div>
            </div>
          )}
        </Card>

        <Card className="lg:col-span-2">
          <div className="mb-4 flex items-center justify-between">
            <h2 className="font-display font-semibold text-white">Members</h2>
            <Button variant="secondary" onClick={() => setAddOpen(true)}>
              Add member
            </Button>
          </div>
          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead>
                <tr className="border-b border-white/10 text-slate-500">
                  <th className="pb-3 pr-4">User ID</th>
                  <th className="pb-3">Role</th>
                </tr>
              </thead>
              <tbody>
                {members?.map((m) => (
                  <tr key={m.id} className="border-b border-white/5">
                    <td className="py-3 font-mono text-slate-300">{m.user_id}</td>
                    <td className="py-3">
                      <Badge>{m.role}</Badge>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </Card>
      </div>

      <Modal open={addOpen} onClose={() => setAddOpen(false)} title="Add member">
        <form
          onSubmit={(e) => {
            e.preventDefault()
            addMemberMutation.mutate()
          }}
          className="space-y-4"
        >
          <Input
            label="User ID (UUID)"
            value={memberUserId}
            onChange={(e) => setMemberUserId(e.target.value)}
            required
          />
          <Input label="Role" value={memberRole} onChange={(e) => setMemberRole(e.target.value)} />
          <Button type="submit" loading={addMemberMutation.isPending} className="w-full">
            Add
          </Button>
        </form>
      </Modal>
    </PageTransition>
  )
}
