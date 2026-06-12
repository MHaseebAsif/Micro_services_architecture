import { useState } from 'react'
import { useMutation, useQuery } from '@tanstack/react-query'
import { motion, AnimatePresence } from 'framer-motion'
import { Brain, Search, Layers } from 'lucide-react'
import { toast } from 'sonner'
import { aiApi } from '@/api/ai'
import { documentsApi } from '@/api/documents'
import { useAuthStore } from '@/store/authStore'
import { getApiErrorMessage } from '@/lib/utils'
import { PageTransition } from '@/components/motion/PageTransition'
import { Card } from '@/components/ui/Card'
import { Button } from '@/components/ui/Button'
import { Input } from '@/components/ui/Input'
import { Badge } from '@/components/ui/Badge'

function uuid() {
  return crypto.randomUUID()
}

export function AIPage() {
  const { tenantId } = useAuthStore()
  const [embedText, setEmbedText] = useState('Knowledge base semantic search integration test.')
  const [query, setQuery] = useState('integration test')
  const [chunkId, setChunkId] = useState('')
  const [embedResult, setEmbedResult] = useState<string | null>(null)
  const [retrieveResults, setRetrieveResults] = useState<{ text: string; score?: number }[]>([])

  const { data: documents } = useQuery({
    queryKey: ['documents'],
    queryFn: async () => (await documentsApi.listDocuments()).data,
  })

  const documentId = documents?.[0]?.id ?? ''

  const embedMutation = useMutation({
    mutationFn: async () => {
      const id = uuid()
      const { data } = await aiApi.embed({
        text: embedText,
        tenant_id: tenantId!,
        document_id: documentId || uuid(),
        chunk_id: id,
      })
      setChunkId(data.chunk_id ?? id)
      return data
    },
    onSuccess: () => {
      setEmbedResult('Embedding created successfully')
      toast.success('Text embedded')
    },
    onError: (err) => toast.error(getApiErrorMessage(err)),
  })

  const retrieveMutation = useMutation({
    mutationFn: async () => {
      const { data } = await aiApi.retrieve({
        query,
        tenant_id: tenantId!,
        top_k: 5,
      })
      setRetrieveResults(data.results ?? [])
      return data
    },
    onSuccess: () => toast.success('Retrieval complete'),
    onError: (err) => toast.error(getApiErrorMessage(err)),
  })

  const indexMutation = useMutation({
    mutationFn: () =>
      aiApi.index({
        document_id: documentId || uuid(),
        tenant_id: tenantId!,
        chunk_ids: chunkId ? [chunkId] : [uuid()],
      }),
    onSuccess: () => toast.success('Chunks indexed'),
    onError: (err) => toast.error(getApiErrorMessage(err)),
  })

  const tabs = [
    { id: 'embed', icon: Layers, label: 'Embed' },
    { id: 'retrieve', icon: Search, label: 'Retrieve' },
    { id: 'index', icon: Brain, label: 'Index' },
  ] as const
  const [tab, setTab] = useState<(typeof tabs)[number]['id']>('embed')

  return (
    <PageTransition>
      <h1 className="font-display text-3xl font-bold text-white">AI Studio</h1>
      <p className="mt-1 text-slate-400">Embed, retrieve, and index vector knowledge</p>

      <div className="mt-6 flex gap-2">
        {tabs.map(({ id, icon: Icon, label }) => (
          <Button
            key={id}
            variant={tab === id ? 'primary' : 'secondary'}
            onClick={() => setTab(id)}
          >
            <Icon className="h-4 w-4" /> {label}
          </Button>
        ))}
      </div>

      <AnimatePresence mode="wait">
        <motion.div
          key={tab}
          initial={{ opacity: 0, x: 20 }}
          animate={{ opacity: 1, x: 0 }}
          exit={{ opacity: 0, x: -20 }}
          className="mt-6"
        >
          {tab === 'embed' && (
            <Card>
              <Input
                label="Text to embed"
                value={embedText}
                onChange={(e) => setEmbedText(e.target.value)}
              />
              <p className="mt-2 text-xs text-slate-500">
                Document: {documentId || 'none — upload a document first'}
              </p>
              <Button
                className="mt-4"
                onClick={() => embedMutation.mutate()}
                loading={embedMutation.isPending}
                disabled={!tenantId}
              >
                Generate embedding
              </Button>
              {embedResult && (
                <motion.p
                  initial={{ opacity: 0 }}
                  animate={{ opacity: 1 }}
                  className="mt-4 text-sm text-emerald-400"
                >
                  {embedResult} · chunk: {chunkId.slice(0, 8)}…
                </motion.p>
              )}
            </Card>
          )}

          {tab === 'retrieve' && (
            <Card>
              <Input label="Search query" value={query} onChange={(e) => setQuery(e.target.value)} />
              <Button
                className="mt-4"
                onClick={() => retrieveMutation.mutate()}
                loading={retrieveMutation.isPending}
                disabled={!tenantId}
              >
                Search knowledge base
              </Button>
              {retrieveResults.length > 0 && (
                <div className="mt-6 space-y-3">
                  {retrieveResults.map((r, i) => (
                    <motion.div
                      key={i}
                      initial={{ opacity: 0, y: 10 }}
                      animate={{ opacity: 1, y: 0 }}
                      transition={{ delay: i * 0.05 }}
                      className="rounded-xl border border-white/10 bg-white/[0.02] p-4 text-left"
                    >
                      <div className="mb-2 flex justify-between">
                        <Badge variant="accent">Match {i + 1}</Badge>
                        {r.score != null && (
                          <span className="text-xs text-slate-500">score: {r.score.toFixed(4)}</span>
                        )}
                      </div>
                      <p className="text-sm text-slate-300">{r.text}</p>
                    </motion.div>
                  ))}
                </div>
              )}
            </Card>
          )}

          {tab === 'index' && (
            <Card>
              <Input
                label="Chunk ID to index"
                value={chunkId}
                onChange={(e) => setChunkId(e.target.value)}
                hint="Use chunk ID from embed step"
              />
              <Button
                className="mt-4"
                onClick={() => indexMutation.mutate()}
                loading={indexMutation.isPending}
                disabled={!tenantId}
              >
                Index chunks
              </Button>
            </Card>
          )}
        </motion.div>
      </AnimatePresence>
    </PageTransition>
  )
}
