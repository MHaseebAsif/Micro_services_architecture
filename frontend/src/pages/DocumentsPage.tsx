import { useRef, useState } from 'react'

import { Link } from 'react-router-dom'

import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'

import { FileText, MessageSquare, Upload } from 'lucide-react'

import { toast } from 'sonner'

import { documentsApi } from '@/api/documents'

import { getApiErrorMessage } from '@/lib/utils'

import { PageTransition } from '@/components/motion/PageTransition'

import { Card } from '@/components/ui/Card'

import { Badge } from '@/components/ui/Badge'

import { Button } from '@/components/ui/Button'

import { EmptyState } from '@/components/ui/EmptyState'

import { PageLoader } from '@/components/ui/Spinner'

import type { Document } from '@/types'



const statusVariant: Record<Document['status'], 'warning' | 'accent' | 'success' | 'danger'> = {

  pending: 'warning',

  parsed: 'accent',

  indexed: 'success',

  failed: 'danger',

}



const statusLabel: Record<Document['status'], string> = {

  pending: 'Processing',

  parsed: 'Embedding',

  indexed: 'Ready for chat',

  failed: 'Failed',

}



export function DocumentsPage() {

  const queryClient = useQueryClient()

  const fileInputRef = useRef<HTMLInputElement>(null)

  const [uploading, setUploading] = useState(false)



  const { data: documents, isLoading } = useQuery({

    queryKey: ['documents'],

    queryFn: async () => (await documentsApi.listDocuments()).data,

    refetchInterval: (query) => {

      const items = query.state.data as Document[] | undefined

      return items?.some((doc) => doc.status === 'pending' || doc.status === 'parsed' || doc.status === 'failed') ? 3000 : false

    },

  })



  const toggleMutation = useMutation({

    mutationFn: ({ id, enabled }: { id: string; enabled: boolean }) =>

      documentsApi.updateDocument(id, { enabled }),

    onSuccess: (_, { enabled }) => {

      queryClient.invalidateQueries({ queryKey: ['documents'] })

      toast.success(enabled ? 'Document enabled for chatbot' : 'Document disabled for chatbot')

    },

    onError: (err) => toast.error(getApiErrorMessage(err)),

  })



  const reindexMutation = useMutation({

    mutationFn: (id: string) => documentsApi.reindexDocument(id),

    onSuccess: () => {

      queryClient.invalidateQueries({ queryKey: ['documents'] })

      toast.success('Document indexed and ready for chat')

    },

    onError: (err) => toast.error(getApiErrorMessage(err)),

  })



  const handleFileChange = async (event: React.ChangeEvent<HTMLInputElement>) => {

    const file = event.target.files?.[0]

    if (!file) return



    setUploading(true)

    try {

      await documentsApi.uploadFile(file, file.name)

      queryClient.invalidateQueries({ queryKey: ['documents'] })

      toast.success('Document uploaded and ready for chat')

    } catch (err) {

      toast.error(getApiErrorMessage(err))

    } finally {

      setUploading(false)

      event.target.value = ''

    }

  }



  if (isLoading) return <PageLoader />



  return (

    <PageTransition>

      <div className="mb-8 flex flex-wrap items-center justify-between gap-4">

        <div>

          <h1 className="font-display text-3xl font-bold text-white">Documents</h1>

          <p className="mt-1 max-w-2xl text-slate-400">

            Upload a document, OpenAI will create embeddings automatically, and the chatbot will answer from enabled

            documents only.

          </p>

        </div>

        <div className="flex flex-wrap gap-2">

          <input

            ref={fileInputRef}

            type="file"

            accept=".txt,.md,.pdf,text/plain,text/markdown,application/pdf"

            className="hidden"

            onChange={handleFileChange}

          />

          <Button onClick={() => fileInputRef.current?.click()} loading={uploading} asMotion>

            <Upload className="h-4 w-4" /> Upload document

          </Button>

          <Button variant="outline" asMotion>

            <Link to="/chat" className="flex items-center gap-2">

              <MessageSquare className="h-4 w-4" /> Open chatbot

            </Link>

          </Button>

        </div>

      </div>



      {!documents?.length ? (

        <EmptyState

          icon={FileText}

          title="No documents yet"

          description="Upload a .txt, .md, or .pdf file to start chatting with your knowledge base."

          action={

            <Button onClick={() => fileInputRef.current?.click()} loading={uploading}>

              <Upload className="h-4 w-4" /> Upload document

            </Button>

          }

        />

      ) : (

        <div className="space-y-3">

          {documents.map((doc, i) => (

            <Card key={doc.id} delay={i * 0.03} className="flex flex-col gap-4 text-left lg:flex-row lg:items-center lg:justify-between">

              <Link to={`/documents/${doc.id}`} className="min-w-0 flex-1">

                <h3 className="font-medium text-white">{doc.title}</h3>

                <p className="text-sm text-slate-500">{doc.filename}</p>

              </Link>



              <div className="flex flex-wrap items-center gap-3">

                <Badge variant={statusVariant[doc.status]}>{statusLabel[doc.status]}</Badge>



                {doc.status === 'failed' && (

                  <Button

                    variant="outline"

                    onClick={() => reindexMutation.mutate(doc.id)}

                    loading={reindexMutation.isPending}

                  >

                    Retry indexing

                  </Button>

                )}



                <label className="flex items-center gap-2 rounded-xl border border-white/10 bg-white/5 px-3 py-2 text-sm text-slate-300">

                  <input

                    type="checkbox"

                    checked={doc.enabled}

                    disabled={doc.status !== 'indexed' || toggleMutation.isPending}

                    onChange={(e) => toggleMutation.mutate({ id: doc.id, enabled: e.target.checked })}

                    className="h-4 w-4 rounded border-white/20 bg-transparent accent-accent-500"

                  />

                  Chat enabled

                </label>

              </div>

            </Card>

          ))}

        </div>

      )}

    </PageTransition>

  )

}


