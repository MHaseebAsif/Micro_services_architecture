import { Link } from 'react-router-dom'
import { motion } from 'framer-motion'
import { ArrowRight, Brain, MessageSquare, Shield, Sparkles, Zap } from 'lucide-react'
import { Button } from '@/components/ui/Button'
import { FadeIn, StaggerContainer, StaggerItem } from '@/components/motion/PageTransition'

const features = [
  {
    icon: Brain,
    title: 'Semantic AI Search',
    desc: 'Embed, index, and retrieve knowledge with vector-powered intelligence.',
  },
  {
    icon: MessageSquare,
    title: 'RAG Chat',
    desc: 'Converse with your documents through context-aware AI sessions.',
  },
  {
    icon: Shield,
    title: 'Multi-tenant RBAC',
    desc: 'Enterprise-grade roles, permissions, and workspace isolation.',
  },
  {
    icon: Zap,
    title: 'Real-time Events',
    desc: 'Async notifications and microservice orchestration at scale.',
  },
]

export function LandingPage() {
  return (
    <div className="min-h-screen">
      <header className="mx-auto flex max-w-6xl items-center justify-between px-6 py-6">
        <div className="flex items-center gap-2">
          <div className="rounded-xl bg-gradient-to-br from-accent-500 to-violet-500 p-2">
            <Sparkles className="h-5 w-5 text-white" />
          </div>
          <span className="font-display text-lg font-bold text-white">KnowledgeBase</span>
        </div>
        <div className="flex gap-3">
          <Link to="/login">
            <Button variant="ghost">Sign in</Button>
          </Link>
          <Link to="/signup">
            <Button asMotion>Get started</Button>
          </Link>
        </div>
      </header>

      <section className="mx-auto max-w-6xl px-6 pb-24 pt-16 text-center">
        <FadeIn>
          <motion.div
            initial={{ scale: 0.9, opacity: 0 }}
            animate={{ scale: 1, opacity: 1 }}
            className="mx-auto mb-6 inline-flex items-center gap-2 rounded-full border border-accent-400/30 bg-accent-500/10 px-4 py-1.5 text-sm text-accent-400"
          >
            <Sparkles className="h-4 w-4" />
            AI-Powered Knowledge Platform
          </motion.div>
          <h1 className="font-display text-5xl font-bold leading-tight tracking-tight text-white md:text-7xl">
            Your knowledge,
            <br />
            <span className="gradient-text">supercharged by AI</span>
          </h1>
          <p className="mx-auto mt-6 max-w-2xl text-lg text-slate-400">
            Upload documents, build collections, embed vectors, and chat with your data — all through a
            modern microservices architecture.
          </p>
          <div className="mt-10 flex flex-wrap items-center justify-center gap-4">
            <Link to="/signup">
              <Button asMotion className="px-8 py-3 text-base">
                Start free <ArrowRight className="h-4 w-4" />
              </Button>
            </Link>
            <Link to="/login">
              <Button variant="outline" className="px-8 py-3 text-base">
                Sign in
              </Button>
            </Link>
          </div>
        </FadeIn>

        <motion.div
          initial={{ opacity: 0, y: 40 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.4, duration: 0.8 }}
          className="glass-strong mx-auto mt-20 max-w-4xl rounded-3xl p-2 glow-ring"
        >
          <div className="rounded-2xl bg-surface-900/80 p-8 text-left">
            <div className="mb-4 flex gap-2">
              <div className="h-3 w-3 rounded-full bg-red-400/80" />
              <div className="h-3 w-3 rounded-full bg-amber-400/80" />
              <div className="h-3 w-3 rounded-full bg-emerald-400/80" />
            </div>
            <pre className="overflow-x-auto text-sm text-slate-400">
              <code>{`POST /api/ai/retrieve
{ "query": "quarterly revenue", "tenant_id": "...", "top_k": 5 }

→ Semantic matches from your indexed knowledge base`}</code>
            </pre>
          </div>
        </motion.div>
      </section>

      <section className="mx-auto max-w-6xl px-6 pb-24">
        <StaggerContainer className="grid gap-6 md:grid-cols-2 lg:grid-cols-4">
          {features.map((f) => (
            <StaggerItem key={f.title}>
              <div className="glass h-full rounded-2xl p-6 text-left transition-colors hover:border-accent-400/30">
                <f.icon className="mb-4 h-8 w-8 text-accent-400" />
                <h3 className="font-display font-semibold text-white">{f.title}</h3>
                <p className="mt-2 text-sm text-slate-400">{f.desc}</p>
              </div>
            </StaggerItem>
          ))}
        </StaggerContainer>
      </section>
    </div>
  )
}
