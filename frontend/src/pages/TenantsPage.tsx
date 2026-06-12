import { useState } from 'react'
import { Link } from 'react-router-dom'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { motion } from 'framer-motion'
import { Plus, Users } from 'lucide-react'
import { toast } from 'sonner'
import { tenantsApi } from '@/api/tenants'
import { getApiErrorMessage } from '@/lib/utils'
import { PageTransition } from '@/components/motion/PageTransition'
import { Card } from '@/components/ui/Card'
import { Button } from '@/components/ui/Button'
import { Input } from '@/components/ui/Input'
import { Modal } from '@/components/ui/Modal'
import { EmptyState } from '@/components/ui/EmptyState'
import { PageLoader } from '@/components/ui/Spinner'

export function TenantsPage() {
  const queryClient = useQueryClient()
  const [open, setOpen] = useState(false)
  const [name, setName] = useState('')

  const { data: tenants, isLoading } = useQuery({
    queryKey: ['tenants'],
    queryFn: async () => (await tenantsApi.list()).data,
  })

  const createMutation = useMutation({
    mutationFn: () => tenantsApi.create({ name }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['tenants'] })
      setOpen(false)
      setName('')
      toast.success('Workspace created')
    },
    onError: (err) => toast.error(getApiErrorMessage(err)),
  })

  if (isLoading) return <PageLoader />

  return (
    <PageTransition>
      <div className="mb-8 flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="font-display text-3xl font-bold text-white">Tenants</h1>
          <p className="mt-1 text-slate-400">Manage workspaces and team access</p>
        </div>
        <Button onClick={() => setOpen(true)} asMotion>
          <Plus className="h-4 w-4" /> New workspace
        </Button>
      </div>

      {!tenants?.length ? (
        <EmptyState
          icon={Users}
          title="No workspaces yet"
          description="Create your first tenant workspace to organize documents and team members."
          action={
            <Button onClick={() => setOpen(true)}>
              <Plus className="h-4 w-4" /> Create workspace
            </Button>
          }
        />
      ) : (
        <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
          {tenants.map((tenant, i) => (
            <Link key={tenant.id} to={`/tenants/${tenant.id}`}>
              <Card hover delay={i * 0.05} className="h-full text-left">
                <motion.div whileHover={{ x: 4 }}>
                  <h3 className="font-display text-lg font-semibold text-white">{tenant.name}</h3>
                  <p className="mt-2 font-mono text-xs text-slate-500">{tenant.id}</p>
                </motion.div>
              </Card>
            </Link>
          ))}
        </div>
      )}

      <Modal open={open} onClose={() => setOpen(false)} title="Create workspace">
        <form
          onSubmit={(e) => {
            e.preventDefault()
            createMutation.mutate()
          }}
          className="space-y-4"
        >
          <Input label="Workspace name" value={name} onChange={(e) => setName(e.target.value)} required />
          <Button type="submit" loading={createMutation.isPending} className="w-full">
            Create
          </Button>
        </form>
      </Modal>
    </PageTransition>
  )
}
