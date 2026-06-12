import { useState } from 'react'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { motion } from 'framer-motion'
import {
  Activity,
  AlertTriangle,
  HeartPulse,
  RefreshCw,
  ShieldAlert,
  ShieldCheck,
  Skull,
} from 'lucide-react'
import { toast } from 'sonner'
import { compromiserApi, healerApi, type CompromiseMode, type HealthState } from '@/api/resilience'
import { getApiErrorMessage } from '@/lib/utils'
import { PageTransition } from '@/components/motion/PageTransition'
import { ServiceMeshGraph } from '@/components/resilience/ServiceMeshGraph'
import { Card } from '@/components/ui/Card'
import { Badge } from '@/components/ui/Badge'
import { Button } from '@/components/ui/Button'
import { PageLoader } from '@/components/ui/Spinner'

const healthVariant: Record<HealthState, 'success' | 'danger' | 'warning'> = {
  healthy: 'success',
  unhealthy: 'danger',
  healing: 'warning',
}

const healthLabel: Record<HealthState, string> = {
  healthy: 'Healthy',
  unhealthy: 'Unhealthy',
  healing: 'Healing',
}

export function ResiliencePage() {
  const queryClient = useQueryClient()
  const [selectedService, setSelectedService] = useState<string | null>(null)

  const { data: compromiser, isLoading: loadingCompromiser } = useQuery({
    queryKey: ['compromiser-services'],
    queryFn: async () => (await compromiserApi.listServices()).data,
    refetchInterval: 5000,
  })

  const { data: healer, isLoading: loadingHealer } = useQuery({
    queryKey: ['healer-status'],
    queryFn: async () => (await healerApi.status()).data,
    refetchInterval: 5000,
  })

  const compromiseMutation = useMutation({
    mutationFn: ({ name, mode }: { name: string; mode: CompromiseMode }) =>
      compromiserApi.compromise(name, mode),
    onSuccess: (res, { name }) => {
      setSelectedService(name)
      queryClient.invalidateQueries({ queryKey: ['compromiser-services'] })
      queryClient.invalidateQueries({ queryKey: ['healer-status'] })
      toast.success(res.data.message)
    },
    onError: (err) => toast.error(getApiErrorMessage(err)),
  })

  const restoreMutation = useMutation({
    mutationFn: (name: string) => compromiserApi.restore(name),
    onSuccess: (res) => {
      queryClient.invalidateQueries({ queryKey: ['compromiser-services'] })
      toast.success(res.data.message)
    },
    onError: (err) => toast.error(getApiErrorMessage(err)),
  })

  const healMutation = useMutation({
    mutationFn: (name: string) => healerApi.manualHeal(name),
    onSuccess: (res) => {
      queryClient.invalidateQueries({ queryKey: ['healer-status'] })
      toast.success(res.data.message)
    },
    onError: (err) => toast.error(getApiErrorMessage(err)),
  })

  if (loadingCompromiser || loadingHealer) return <PageLoader />

  const healerByName = new Map(healer?.services.map((s) => [s.name, s]))
  const sortedItems = [...(compromiser?.items ?? [])].sort((a, b) => {
    if (selectedService === a.name) return -1
    if (selectedService === b.name) return 1
    if (a.compromised !== b.compromised) return a.compromised ? -1 : 1
    return 0
  })

  return (
    <PageTransition>
      <div className="mb-6">
        <h1 className="font-display text-3xl font-bold text-white">System Resilience</h1>
        <p className="mt-1 text-slate-400">
          Connected service mesh — watch compromise & heal animations live
        </p>
      </div>

      <div className="mb-6 grid gap-4 sm:grid-cols-4">
        <Card className="text-left">
          <div className="flex items-center gap-3">
            <ShieldCheck className="h-5 w-5 text-emerald-400" />
            <div>
              <p className="text-xs text-slate-500">Healthy</p>
              <p className="text-2xl font-bold text-white">{healer?.healthy_count ?? 0}</p>
            </div>
          </div>
        </Card>
        <Card className="text-left">
          <div className="flex items-center gap-3">
            <AlertTriangle className="h-5 w-5 text-red-400" />
            <div>
              <p className="text-xs text-slate-500">Unhealthy</p>
              <p className="text-2xl font-bold text-white">{healer?.unhealthy_count ?? 0}</p>
            </div>
          </div>
        </Card>
        <Card className="text-left">
          <div className="flex items-center gap-3">
            <HeartPulse className="h-5 w-5 text-amber-400" />
            <div>
              <p className="text-xs text-slate-500">Healing</p>
              <p className="text-2xl font-bold text-white">{healer?.healing_count ?? 0}</p>
            </div>
          </div>
        </Card>
        <Card className="text-left">
          <div className="flex items-center gap-3">
            <Activity className="h-5 w-5 text-accent-400" />
            <div>
              <p className="text-xs text-slate-500">Healer ping</p>
              <p className="text-2xl font-bold text-white">
                {healer?.ping_interval_seconds ?? 5}s
              </p>
            </div>
          </div>
        </Card>
      </div>

      <div className="mb-8">
        <ServiceMeshGraph
          compromiserItems={compromiser?.items ?? []}
          healerServices={healer?.services ?? []}
          healerRunning={healer?.running}
          selectedService={selectedService}
          onSelectService={setSelectedService}
        />
      </div>

      <p className="mb-3 text-sm font-medium text-slate-400">Service controls</p>
      <div className="space-y-4">
        {sortedItems.map((service, i) => {
          const health = healerByName.get(service.name)
          const status = health?.status ?? 'healthy'
          const isSelected = selectedService === service.name

          return (
            <motion.div
              key={service.name}
              layout
              initial={{ opacity: 0, y: 8 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: i * 0.03 }}
            >
              <Card
                className={`text-left transition-all ${
                  isSelected ? 'ring-1 ring-accent-400/40' : ''
                } ${service.compromised ? 'border-red-500/30' : ''} ${
                  status === 'healing' ? 'border-amber-400/30' : ''
                }`}
              >
                <div className="flex flex-wrap items-start justify-between gap-4">
                  <div className="min-w-0 flex-1">
                    <div className="flex flex-wrap items-center gap-2">
                      <h3 className="font-medium text-white">{service.display_name}</h3>
                      <Badge variant={healthVariant[status]}>{healthLabel[status]}</Badge>
                      {service.compromised && (
                        <motion.span
                          animate={{ opacity: [1, 0.5, 1] }}
                          transition={{ repeat: Infinity, duration: 0.8 }}
                        >
                          <Badge variant="danger">
                            <Skull className="mr-1 inline h-3 w-3" />
                            {service.compromise_mode}
                          </Badge>
                        </motion.span>
                      )}
                      {status === 'healing' && (
                        <motion.span
                          animate={{ scale: [1, 1.05, 1] }}
                          transition={{ repeat: Infinity, duration: 1.2 }}
                        >
                          <Badge variant="warning">Recovering…</Badge>
                        </motion.span>
                      )}
                    </div>
                    <p className="mt-1 text-sm text-slate-500">
                      {service.name} · port {service.port}
                      {service.response_ms != null && ` · ${service.response_ms}ms`}
                    </p>
                    {health?.last_error && status !== 'healthy' && (
                      <p className="mt-2 text-xs text-red-400">{health.last_error}</p>
                    )}
                    {health?.heal_count ? (
                      <p className="mt-1 text-xs text-emerald-500/80">
                        Healed {health.heal_count}x
                        {health.heal_method ? ` via ${health.heal_method}` : ''}
                      </p>
                    ) : null}
                  </div>

                  <div className="flex flex-wrap gap-2">
                    {!service.compromised ? (
                      <>
                        <Button
                          variant="danger"
                          loading={compromiseMutation.isPending}
                          onClick={() =>
                            compromiseMutation.mutate({ name: service.name, mode: 'both' })
                          }
                        >
                          <ShieldAlert className="h-4 w-4" />
                          Compromise
                        </Button>
                        <Button
                          variant="outline"
                          loading={compromiseMutation.isPending}
                          onClick={() =>
                            compromiseMutation.mutate({ name: service.name, mode: 'load' })
                          }
                        >
                          Load
                        </Button>
                        <Button
                          variant="outline"
                          loading={compromiseMutation.isPending}
                          onClick={() =>
                            compromiseMutation.mutate({ name: service.name, mode: 'injection' })
                          }
                        >
                          Inject
                        </Button>
                      </>
                    ) : (
                      <Button
                        variant="secondary"
                        loading={restoreMutation.isPending}
                        onClick={() => restoreMutation.mutate(service.name)}
                      >
                        <RefreshCw className="h-4 w-4" />
                        Stop attack
                      </Button>
                    )}
                    {(status === 'unhealthy' || status === 'healing') && (
                      <Button
                        variant="outline"
                        loading={healMutation.isPending}
                        onClick={() => healMutation.mutate(service.name)}
                      >
                        <HeartPulse className="h-4 w-4" />
                        Heal now
                      </Button>
                    )}
                  </div>
                </div>
              </Card>
            </motion.div>
          )
        })}
      </div>
    </PageTransition>
  )
}
