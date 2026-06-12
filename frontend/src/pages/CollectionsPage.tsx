import { useState } from 'react'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { FolderOpen, Plus } from 'lucide-react'
import { toast } from 'sonner'
import { documentsApi } from '@/api/documents'
import { getApiErrorMessage } from '@/lib/utils'
import { PageTransition } from '@/components/motion/PageTransition'
import { Card } from '@/components/ui/Card'
import { Button } from '@/components/ui/Button'
import { Input } from '@/components/ui/Input'
import { Modal } from '@/components/ui/Modal'
import { EmptyState } from '@/components/ui/EmptyState'
import { PageLoader } from '@/components/ui/Spinner'

export function CollectionsPage() {
  const queryClient = useQueryClient()
  const [open, setOpen] = useState(false)
  const [name, setName] = useState('')
  const [description, setDescription] = useState('')

  const { data: collections, isLoading } = useQuery({
    queryKey: ['collections'],
    queryFn: async () => (await documentsApi.listCollections()).data,
  })

  const createMutation = useMutation({
    mutationFn: () => documentsApi.createCollection({ name, description }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['collections'] })
      setOpen(false)
      setName('')
      setDescription('')
      toast.success('Collection created')
    },
    onError: (err) => toast.error(getApiErrorMessage(err)),
  })

  const deleteMutation = useMutation({
    mutationFn: (id: string) => documentsApi.deleteCollection(id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['collections'] })
      toast.success('Collection deleted')
    },
    onError: (err) => toast.error(getApiErrorMessage(err)),
  })

  if (isLoading) return <PageLoader />

  return (
    <PageTransition>
      <div className="mb-8 flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="font-display text-3xl font-bold text-white">Collections</h1>
          <p className="mt-1 text-slate-400">Organize documents into logical groups</p>
        </div>
        <Button onClick={() => setOpen(true)} asMotion>
          <Plus className="h-4 w-4" /> New collection
        </Button>
      </div>

      {!collections?.length ? (
        <EmptyState
          icon={FolderOpen}
          title="No collections"
          description="Create a collection to group related documents."
          action={
            <Button onClick={() => setOpen(true)}>
              <Plus className="h-4 w-4" /> Create collection
            </Button>
          }
        />
      ) : (
        <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
          {collections.map((c, i) => (
            <Card key={c.id} delay={i * 0.05} className="text-left">
              <h3 className="font-display font-semibold text-white">{c.name}</h3>
              <p className="mt-2 text-sm text-slate-400">{c.description || 'No description'}</p>
              <p className="mt-3 font-mono text-xs text-slate-600">{c.id}</p>
              <Button
                variant="danger"
                className="mt-4"
                onClick={() => {
                  if (confirm('Delete collection?')) deleteMutation.mutate(c.id)
                }}
              >
                Delete
              </Button>
            </Card>
          ))}
        </div>
      )}

      <Modal open={open} onClose={() => setOpen(false)} title="New collection">
        <form
          onSubmit={(e) => {
            e.preventDefault()
            createMutation.mutate()
          }}
          className="space-y-4"
        >
          <Input label="Name" value={name} onChange={(e) => setName(e.target.value)} required />
          <Input label="Description" value={description} onChange={(e) => setDescription(e.target.value)} />
          <Button type="submit" loading={createMutation.isPending} className="w-full">
            Create
          </Button>
        </form>
      </Modal>
    </PageTransition>
  )
}
