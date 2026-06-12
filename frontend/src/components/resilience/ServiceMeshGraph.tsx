import { motion } from 'framer-motion'
import type { LucideIcon } from 'lucide-react'
import {
  Bell,
  FileText,
  HeartPulse,
  MessageSquare,
  Network,
  Shield,
  Sparkles,
  Users,
} from 'lucide-react'
import type { CompromiserService, HealerServiceStatus } from '@/api/resilience'

type VisualState = 'healthy' | 'compromised' | 'unhealthy' | 'healing' | 'neutral'

interface NodeDef {
  id: string
  label: string
  x: number
  y: number
  icon: LucideIcon
  role: 'gateway' | 'service' | 'healer'
}

interface EdgeDef {
  id: string
  from: string
  to: string
  kind: 'gateway' | 'flow' | 'monitor'
}

const W = 960
const H = 420

const NODES: NodeDef[] = [
  { id: 'kong', label: 'Kong', x: 480, y: 52, icon: Network, role: 'gateway' },
  { id: 'auth-service', label: 'Auth', x: 100, y: 188, icon: Shield, role: 'service' },
  { id: 'user-service', label: 'User', x: 260, y: 188, icon: Users, role: 'service' },
  { id: 'document-service', label: 'Document', x: 420, y: 188, icon: FileText, role: 'service' },
  { id: 'ai-service', label: 'AI', x: 580, y: 188, icon: Sparkles, role: 'service' },
  { id: 'chat-service', label: 'Chat', x: 740, y: 188, icon: MessageSquare, role: 'service' },
  { id: 'notification-service', label: 'Notify', x: 900, y: 188, icon: Bell, role: 'service' },
  { id: 'healer', label: 'Healer', x: 480, y: 348, icon: HeartPulse, role: 'healer' },
]

const EDGES: EdgeDef[] = [
  ...['auth-service', 'user-service', 'document-service', 'ai-service', 'chat-service', 'notification-service'].map(
    (id) => ({ id: `gw-${id}`, from: 'kong', to: id, kind: 'gateway' as const }),
  ),
  { id: 'flow-auth-user', from: 'auth-service', to: 'user-service', kind: 'flow' },
  { id: 'flow-user-doc', from: 'user-service', to: 'document-service', kind: 'flow' },
  { id: 'flow-doc-ai', from: 'document-service', to: 'ai-service', kind: 'flow' },
  { id: 'flow-ai-chat', from: 'ai-service', to: 'chat-service', kind: 'flow' },
  { id: 'flow-doc-notify', from: 'document-service', to: 'notification-service', kind: 'flow' },
  ...['auth-service', 'user-service', 'document-service', 'ai-service', 'chat-service', 'notification-service'].map(
    (id) => ({ id: `mon-${id}`, from: 'healer', to: id, kind: 'monitor' as const }),
  ),
]

const NODE_MAP = Object.fromEntries(NODES.map((n) => [n.id, n])) as Record<string, NodeDef>

const PALETTE: Record<
  VisualState,
  { stroke: string; fill: string; glow: string; nodeStroke: string; nodeBg: string }
> = {
  healthy: {
    stroke: '#34d399',
    fill: '#6ee7b7',
    glow: 'rgba(52,211,153,0.25)',
    nodeStroke: '#34d399',
    nodeBg: 'rgba(16,185,129,0.12)',
  },
  compromised: {
    stroke: '#f87171',
    fill: '#fca5a5',
    glow: 'rgba(248,113,113,0.35)',
    nodeStroke: '#ef4444',
    nodeBg: 'rgba(239,68,68,0.18)',
  },
  unhealthy: {
    stroke: '#dc2626',
    fill: '#f87171',
    glow: 'rgba(220,38,38,0.2)',
    nodeStroke: '#dc2626',
    nodeBg: 'rgba(127,29,29,0.25)',
  },
  healing: {
    stroke: '#fbbf24',
    fill: '#fde68a',
    glow: 'rgba(251,191,36,0.3)',
    nodeStroke: '#f59e0b',
    nodeBg: 'rgba(245,158,11,0.14)',
  },
  neutral: {
    stroke: '#22d3ee',
    fill: '#67e8f9',
    glow: 'rgba(34,211,238,0.2)',
    nodeStroke: '#06b6d4',
    nodeBg: 'rgba(6,182,212,0.1)',
  },
}

function nodeState(
  node: NodeDef,
  compromiser?: CompromiserService,
  health?: HealerServiceStatus,
  healerRunning?: boolean,
  anyHealing?: boolean,
): VisualState {
  if (node.role === 'gateway') return 'neutral'
  if (node.role === 'healer') {
    if (anyHealing) return 'healing'
    return healerRunning ? 'healthy' : 'neutral'
  }
  if (compromiser?.compromised) return 'compromised'
  if (health?.status === 'healing') return 'healing'
  if (health?.status === 'unhealthy') return 'unhealthy'
  return 'healthy'
}

function edgeState(from: NodeDef, to: NodeDef, getState: (id: string) => VisualState): VisualState {
  const toState = to.role === 'healer' ? getState(to.id) : getState(to.id)
  const fromState = getState(from.id)
  if (toState === 'compromised' || fromState === 'compromised') return 'compromised'
  if (toState === 'healing' || fromState === 'healing') return 'healing'
  if (toState === 'unhealthy' || fromState === 'unhealthy') return 'unhealthy'
  return to.role === 'gateway' || from.role === 'gateway' ? 'neutral' : 'healthy'
}

/** Orthogonal workflow path — clean n8n / pipeline style */
function workflowPath(from: NodeDef, to: NodeDef, kind: EdgeDef['kind']): string {
  const pad = kind === 'gateway' ? 28 : kind === 'monitor' ? 24 : 36

  if (kind === 'gateway') {
    const busY = 118
    return `M ${from.x} ${from.y + pad} L ${from.x} ${busY} L ${to.x} ${busY} L ${to.x} ${to.y - pad}`
  }

  if (kind === 'monitor') {
    const busY = 278
    return `M ${from.x} ${from.y - pad} L ${from.x} ${busY} L ${to.x} ${busY} L ${to.x} ${to.y + pad}`
  }

  // horizontal flow between services
  return `M ${from.x + pad} ${from.y} L ${to.x - pad} ${to.y}`
}

interface ServiceMeshGraphProps {
  compromiserItems: CompromiserService[]
  healerServices: HealerServiceStatus[]
  healerRunning?: boolean
  onSelectService?: (name: string) => void
  selectedService?: string | null
}

export function ServiceMeshGraph({
  compromiserItems,
  healerServices,
  healerRunning = true,
  onSelectService,
  selectedService,
}: ServiceMeshGraphProps) {
  const compromiserByName = new Map(compromiserItems.map((s) => [s.name, s]))
  const healerByName = new Map(healerServices.map((s) => [s.name, s]))
  const anyHealing = healerServices.some((s) => s.status === 'healing')

  const getState = (id: string): VisualState => {
    const node = NODE_MAP[id]
    if (!node) return 'neutral'
    return nodeState(
      node,
      compromiserByName.get(id),
      healerByName.get(id),
      healerRunning,
      anyHealing,
    )
  }

  return (
    <div className="overflow-hidden rounded-2xl border border-white/10 bg-gradient-to-b from-surface-900/80 to-surface-950/90 p-4 sm:p-5">
      <div className="mb-3 flex flex-wrap items-center justify-between gap-3">
        <div>
          <p className="font-display text-sm font-semibold text-white">Service Workflow</p>
          <p className="text-xs text-slate-500">Gateway → pipeline → healer monitor</p>
        </div>
        <div className="flex flex-wrap gap-4 text-[11px] text-slate-400">
          {(['healthy', 'compromised', 'healing'] as const).map((s) => (
            <span key={s} className="flex items-center gap-1.5 capitalize">
              <span className="h-2 w-2 rounded-full" style={{ background: PALETTE[s].stroke }} />
              {s}
            </span>
          ))}
        </div>
      </div>

      <svg
        viewBox={`0 0 ${W} ${H}`}
        className="mx-auto w-full max-w-5xl"
        role="img"
        aria-label="Microservices workflow graph"
      >
        <defs>
          <pattern id="mesh-grid" width="24" height="24" patternUnits="userSpaceOnUse">
            <circle cx="1" cy="1" r="0.6" fill="rgba(148,163,184,0.15)" />
          </pattern>
          {(['healthy', 'compromised', 'healing', 'unhealthy', 'neutral'] as const).map((s) => (
            <linearGradient key={s} id={`grad-${s}`} x1="0%" y1="0%" x2="100%" y2="0%">
              <stop offset="0%" stopColor={PALETTE[s].stroke} stopOpacity="0.2" />
              <stop offset="50%" stopColor={PALETTE[s].stroke} stopOpacity="1" />
              <stop offset="100%" stopColor={PALETTE[s].stroke} stopOpacity="0.2" />
            </linearGradient>
          ))}
        </defs>

        <rect x="0" y="0" width={W} height={H} fill="url(#mesh-grid)" opacity="0.5" />

        {/* bus guides */}
        <line x1="60" y1="118" x2="900" y2="118" stroke="rgba(34,211,238,0.08)" strokeWidth="1" />
        <line x1="60" y1="278" x2="900" y2="278" stroke="rgba(251,191,36,0.08)" strokeWidth="1" strokeDasharray="6 8" />

        {/* edges */}
        {EDGES.map((edge) => {
          const from = NODE_MAP[edge.from]
          const to = NODE_MAP[edge.to]
          const state = edgeState(from, to, getState)
          const colors = PALETTE[state]
          const path = workflowPath(from, to, edge.kind)
          const isMonitor = edge.kind === 'monitor'
          const isFlow = edge.kind === 'flow'

          return (
            <g key={edge.id}>
              <path
                d={path}
                fill="none"
                stroke={colors.glow}
                strokeWidth={isMonitor ? 6 : 5}
                strokeLinecap="round"
                strokeLinejoin="round"
                opacity={0.35}
              />
              <motion.path
                d={path}
                fill="none"
                stroke={isMonitor ? colors.stroke : `url(#grad-${state})`}
                strokeWidth={isMonitor ? 1.2 : isFlow ? 2 : 1.5}
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeDasharray={isMonitor ? '5 7' : state === 'compromised' ? '7 5' : undefined}
                strokeOpacity={isMonitor ? 0.45 : state === 'unhealthy' ? 0.4 : 0.85}
                initial={{ pathLength: 0, opacity: 0 }}
                animate={{
                  pathLength: 1,
                  opacity: 1,
                  strokeDashoffset: state === 'compromised' ? [0, -24] : isMonitor ? [0, -24] : 0,
                }}
                transition={{
                  pathLength: { duration: 0.6, ease: 'easeOut' },
                  strokeDashoffset: {
                    repeat: Infinity,
                    duration: state === 'compromised' ? 0.7 : 2.5,
                    ease: 'linear',
                  },
                }}
              />
              {(state === 'healthy' || state === 'healing' || state === 'neutral') && !isMonitor && (
                <circle r="3.5" fill={colors.fill} opacity="0.9">
                  <animateMotion
                    dur={state === 'healing' ? '1.4s' : '2.8s'}
                    repeatCount="indefinite"
                    path={path}
                  />
                  <animate attributeName="opacity" values="0;1;0" dur={state === 'healing' ? '1.4s' : '2.8s'} repeatCount="indefinite" />
                </circle>
              )}
              {state === 'compromised' && !isMonitor && (
                <circle r="3" fill="#ef4444">
                  <animateMotion dur="0.9s" repeatCount="indefinite" path={path} />
                </circle>
              )}
            </g>
          )
        })}

        {/* nodes */}
        {NODES.map((node) => {
          const state = getState(node.id)
          const colors = PALETTE[state]
          const Icon = node.icon
          const isService = node.role === 'service'
          const selected = selectedService === node.id
          const compromised = compromiserByName.get(node.id)?.compromised
          const r = node.role === 'gateway' || node.role === 'healer' ? 34 : 30

          return (
            <g
              key={node.id}
              transform={`translate(${node.x}, ${node.y})`}
              className={isService ? 'cursor-pointer' : undefined}
              onClick={() => isService && onSelectService?.(node.id)}
              role={isService ? 'button' : undefined}
              tabIndex={isService ? 0 : undefined}
              onKeyDown={(e) => {
                if (isService && (e.key === 'Enter' || e.key === ' ')) onSelectService?.(node.id)
              }}
            >
              {state === 'healing' && (
                <motion.circle
                  r={r + 14}
                  fill="none"
                  stroke={colors.stroke}
                  strokeWidth="1.5"
                  animate={{ r: [r + 8, r + 22], opacity: [0.5, 0] }}
                  transition={{ repeat: Infinity, duration: 2, ease: 'easeOut' }}
                />
              )}

              {state === 'compromised' && (
                <motion.circle
                  r={r + 6}
                  fill={colors.glow}
                  animate={{ opacity: [0.25, 0.55, 0.25] }}
                  transition={{ repeat: Infinity, duration: 1.2 }}
                />
              )}

              <rect
                x={-r}
                y={-r}
                width={r * 2}
                height={r * 2}
                rx={node.role === 'gateway' ? 14 : 12}
                fill={colors.nodeBg}
                stroke={selected ? '#fff' : colors.nodeStroke}
                strokeWidth={selected ? 2.5 : 1.8}
                opacity={state === 'unhealthy' ? 0.75 : 1}
              />

              <foreignObject x={-12} y={-22} width={24} height={24} className="pointer-events-none">
                <div className="flex h-6 w-6 items-center justify-center">
                  <Icon className="h-5 w-5" style={{ color: colors.stroke }} />
                </div>
              </foreignObject>

              <text
                y={8}
                textAnchor="middle"
                className="select-none fill-slate-200 text-[11px] font-medium"
                style={{ fontFamily: 'Space Grotesk, system-ui, sans-serif' }}
              >
                {node.label}
              </text>

              <circle cx={r - 8} cy={-r + 8} r={4} fill={colors.fill} stroke="#0a0f1e" strokeWidth="1.5" />

              {compromised && (
                <g>
                  <circle cx={r - 4} cy={r - 4} r="9" fill="#dc2626" stroke="#0a0f1e" strokeWidth="1.5" />
                  <text x={r - 4} y={r - 1} textAnchor="middle" className="fill-white text-[10px] font-bold">
                    !
                  </text>
                </g>
              )}
            </g>
          )
        })}

        <text x={480} y={108} textAnchor="middle" className="fill-slate-600 text-[9px] uppercase tracking-widest">
          API Gateway bus
        </text>
        <text x={480} y={292} textAnchor="middle" className="fill-slate-600 text-[9px] uppercase tracking-widest">
          Healer monitor bus
        </text>
      </svg>
    </div>
  )
}
