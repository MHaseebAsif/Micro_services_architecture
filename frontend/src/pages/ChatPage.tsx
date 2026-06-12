import { useState } from 'react'
import { Link } from 'react-router-dom'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { MessageSquare, Plus } from 'lucide-react'
import { toast } from 'sonner'
import { chatApi } from '@/api/chat'
import { useAuthStore } from '@/store/authStore'
import { getApiErrorMessage } from '@/lib/utils'
import { PageTransition } from '@/components/motion/PageTransition'
import { Card } from '@/components/ui/Card'
import { Button } from '@/components/ui/Button'
import { Input } from '@/components/ui/Input'
import { Modal } from '@/components/ui/Modal'
import { EmptyState } from '@/components/ui/EmptyState'
import { PageLoader } from '@/components/ui/Spinner'

export function ChatPage() {
  const queryClient = useQueryClient()
  const { userId, tenantId } = useAuthStore()
  const [open, setOpen] = useState(false)
  const [title, setTitle] = useState('New conversation')

  const { data: sessions, isLoading } = useQuery({
    queryKey: ['chats', tenantId, userId],
    queryFn: async () => (await chatApi.listSessions(tenantId!, userId!)).data,
    enabled: !!tenantId && !!userId,
  })

  const createMutation = useMutation({
    mutationFn: () =>
      chatApi.createSession({
        tenant_id: tenantId!,
        user_id: userId!,
        title,
      }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['chats', tenantId, userId] })
      setOpen(false)
      toast.success('Chat session created')
    },
    onError: (err) => toast.error(getApiErrorMessage(err)),
  })

  if (isLoading) return <PageLoader />

  return (
    <PageTransition>
      <div className="mb-8 flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="font-display text-3xl font-bold text-white">Chat</h1>
          <p className="mt-1 text-slate-400">RAG-powered conversations with your knowledge</p>
        </div>
        <Button onClick={() => setOpen(true)} asMotion>
          <Plus className="h-4 w-4" /> New chat
        </Button>
      </div>

      {!sessions?.length ? (
        <EmptyState
          icon={MessageSquare}
          title="No conversations"
          description="Start a new chat session to query your knowledge base."
          action={
            <Button onClick={() => setOpen(true)}>
              <Plus className="h-4 w-4" /> Start chatting
            </Button>
          }
        />
      ) : (
        <div className="space-y-3">
          {sessions.map((s, i) => (
            <Link key={s.id} to={`/chat/${s.id}`}>
              <Card hover delay={i * 0.03} className="text-left">
                <h3 className="font-medium text-white">{s.title ?? 'Untitled chat'}</h3>
                <p className="mt-1 font-mono text-xs text-slate-500">{s.id}</p>
              </Card>
            </Link>
          ))}
        </div>
      )}

      <Modal open={open} onClose={() => setOpen(false)} title="New chat session">
        <form
          onSubmit={(e) => {
            e.preventDefault()
            createMutation.mutate()
          }}
          className="space-y-4"
        >
          <Input label="Title" value={title} onChange={(e) => setTitle(e.target.value)} />
          <Button type="submit" loading={createMutation.isPending} className="w-full">
            Create
          </Button>
        </form>
      </Modal>
    </PageTransition>
  )
}
