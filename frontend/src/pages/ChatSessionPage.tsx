import { useEffect, useRef, useState } from 'react'
import { useParams } from 'react-router-dom'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { motion, AnimatePresence } from 'framer-motion'
import { Send, Bot, User } from 'lucide-react'
import { toast } from 'sonner'
import { chatApi } from '@/api/chat'
import { useAuthStore } from '@/store/authStore'
import { getApiErrorMessage } from '@/lib/utils'
import { PageTransition } from '@/components/motion/PageTransition'
import { Button } from '@/components/ui/Button'
import { PageLoader } from '@/components/ui/Spinner'
import type { ChatMessage } from '@/types'

export function ChatSessionPage() {
  const { sessionId } = useParams<{ sessionId: string }>()
  const { userId, tenantId } = useAuthStore()
  const queryClient = useQueryClient()
  const [input, setInput] = useState('')
  const bottomRef = useRef<HTMLDivElement>(null)

  const { data: history, isLoading } = useQuery({
    queryKey: ['chat-history', sessionId, tenantId],
    queryFn: async () => (await chatApi.getHistory(sessionId!, tenantId!)).data,
    enabled: !!sessionId && !!tenantId,
    refetchInterval: 5000,
  })

  const messages: ChatMessage[] = history?.messages ?? []

  const sendMutation = useMutation({
    mutationFn: (content: string) =>
      chatApi.sendMessage(sessionId!, tenantId!, { content, user_id: userId! }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['chat-history', sessionId, tenantId] })
      setInput('')
    },
    onError: (err) => toast.error(getApiErrorMessage(err)),
  })

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages.length])

  if (isLoading) return <PageLoader />

  return (
    <PageTransition>
      <h1 className="font-display text-2xl font-bold text-white">{history?.title ?? 'Chat session'}</h1>

      <div className="glass mt-6 flex h-[calc(100vh-280px)] min-h-[400px] flex-col rounded-2xl">
        <div className="flex-1 space-y-4 overflow-y-auto p-4">
          <AnimatePresence initial={false}>
            {messages.map((msg, i) => (
              <motion.div
                key={msg.id ?? i}
                initial={{ opacity: 0, y: 12 }}
                animate={{ opacity: 1, y: 0 }}
                className={`flex gap-3 ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}
              >
                {msg.role !== 'user' && (
                  <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-lg bg-violet-500/20">
                    <Bot className="h-4 w-4 text-violet-400" />
                  </div>
                )}
                <div
                  className={`max-w-[75%] rounded-2xl px-4 py-3 text-sm ${
                    msg.role === 'user'
                      ? 'bg-gradient-to-r from-accent-500/30 to-violet-500/20 text-white'
                      : 'bg-white/5 text-slate-200'
                  }`}
                >
                  {msg.content}
                </div>
                {msg.role === 'user' && (
                  <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-lg bg-accent-500/20">
                    <User className="h-4 w-4 text-accent-400" />
                  </div>
                )}
              </motion.div>
            ))}
          </AnimatePresence>
          <div ref={bottomRef} />
        </div>

        <form
          onSubmit={(e) => {
            e.preventDefault()
            if (input.trim()) sendMutation.mutate(input.trim())
          }}
          className="flex gap-2 border-t border-white/10 p-4"
        >
          <input
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder="Ask about your knowledge base…"
            className="flex-1 rounded-xl border border-white/10 bg-white/5 px-4 py-3 text-sm text-white placeholder:text-slate-500 focus:border-accent-400/50 focus:outline-none"
          />
          <Button type="submit" loading={sendMutation.isPending} asMotion>
            <Send className="h-4 w-4" />
          </Button>
        </form>
      </div>
    </PageTransition>
  )
}
