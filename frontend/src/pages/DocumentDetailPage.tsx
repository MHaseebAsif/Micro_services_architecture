import { useNavigate, useParams } from 'react-router-dom'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { toast } from 'sonner'
import { documentsApi } from '@/api/documents'
import { getApiErrorMessage, formatDate } from '@/lib/utils'
import { PageTransition } from '@/components/motion/PageTransition'
import { Card } from '@/components/ui/Card'
import { Badge } from '@/components/ui/Badge'
import { Button } from '@/components/ui/Button'
import { PageLoader } from '@/components/ui/Spinner'
import type { Document } from '@/types'

const statusLabel: Record<Document['status'], string> = {
  pending: 'Processing upload',
  parsed: 'Creating embeddings',
  indexed: 'Ready for chat',
  failed: 'Indexing failed',
}

export function DocumentDetailPage() {
  const { documentId } = useParams<{ documentId: string }>()
  const navigate = useNavigate()
  const queryClient = useQueryClient()

  const { data: doc, isLoading } = useQuery({
    queryKey: ['document', documentId],
    queryFn: async () => (await documentsApi.getDocument(documentId!)).data,
    enabled: !!documentId,
    refetchInterval: (query) => {
      const item = query.state.data as Document | undefined
      return item && (item.status === 'pending' || item.status === 'parsed') ? 3000 : false
    },
  })

  const toggleMutation = useMutation({
    mutationFn: (enabled: boolean) => documentsApi.updateDocument(documentId!, { enabled }),
    onSuccess: (_, enabled) => {
      queryClient.invalidateQueries({ queryKey: ['document', documentId] })
      queryClient.invalidateQueries({ queryKey: ['documents'] })
      toast.success(enabled ? 'Document enabled for chatbot' : 'Document disabled for chatbot')
    },
    onError: (err) => toast.error(getApiErrorMessage(err)),
  })

  const deleteMutation = useMutation({
    mutationFn: () => documentsApi.deleteDocument(documentId!),
    onSuccess: () => {
      toast.success('Document deleted')
      navigate('/documents')
    },
    onError: (err) => toast.error(getApiErrorMessage(err)),
  })

  if (isLoading) return <PageLoader />

  return (
    <PageTransition>
      <div className="mb-8 flex flex-wrap items-start justify-between gap-4">
        <div>
          <h1 className="font-display text-3xl font-bold text-white">{doc?.title}</h1>
          <p className="mt-1 font-mono text-sm text-slate-500">{documentId}</p>
        </div>
        <Badge variant="accent">{doc ? statusLabel[doc.status] : 'Unknown'}</Badge>
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        <Card>
          <h2 className="mb-4 font-display font-semibold text-white">Details</h2>
          <dl className="space-y-3 text-left text-sm">
            <div className="flex justify-between gap-4">
              <dt className="text-slate-500">Filename</dt>
              <dd className="text-slate-300">{doc?.filename}</dd>
            </div>
            <div className="flex justify-between gap-4">
              <dt className="text-slate-500">MIME type</dt>
              <dd className="text-slate-300">{doc?.mime_type}</dd>
            </div>
            <div className="flex justify-between gap-4">
              <dt className="text-slate-500">Size</dt>
              <dd className="text-slate-300">{doc?.file_size} bytes</dd>
            </div>
            <div className="flex justify-between gap-4">
              <dt className="text-slate-500">Created</dt>
              <dd className="text-slate-300">{formatDate(doc?.created_at)}</dd>
            </div>
          </dl>
        </Card>

        <Card>
          <h2 className="mb-4 font-display font-semibold text-white">Chatbot access</h2>
          <p className="mb-4 text-sm text-slate-400">
            When enabled, the chatbot can use this document to answer questions. Disable it to exclude this document
            from chat responses.
          </p>
          <label className="mb-6 flex items-center gap-3 rounded-xl border border-white/10 bg-white/5 px-4 py-3 text-sm text-slate-300">
            <input
              type="checkbox"
              checked={doc?.enabled ?? false}
              disabled={doc?.status !== 'indexed' || toggleMutation.isPending}
              onChange={(e) => toggleMutation.mutate(e.target.checked)}
              className="h-4 w-4 rounded border-white/20 bg-transparent accent-accent-500"
            />
            Use in chatbot
          </label>
          <Button
            variant="danger"
            onClick={() => {
              if (confirm('Delete document?')) deleteMutation.mutate()
            }}
            loading={deleteMutation.isPending}
          >
            Delete document
          </Button>
        </Card>
      </div>
    </PageTransition>
  )
}
