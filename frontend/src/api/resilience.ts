import { api } from './client'

export type CompromiseMode = 'injection' | 'load' | 'both'

export interface CompromiserService {
  name: string
  display_name: string
  port: number
  base_url: string
  compromised: boolean
  compromise_mode: string | null
  compromised_at: string | null
  reachable: boolean
  response_ms: number | null
}

export type HealthState = 'healthy' | 'unhealthy' | 'healing'

export interface HealerServiceStatus {
  name: string
  display_name: string
  port: number
  status: HealthState
  last_ping_at: string | null
  last_success_at: string | null
  last_failure_at: string | null
  consecutive_failures: number
  response_ms: number | null
  last_error: string | null
  heal_count: number
  last_heal_at: string | null
  heal_method: string | null
}

export interface HealerStatus {
  running: boolean
  ping_interval_seconds: number
  heal_mode: string
  services: HealerServiceStatus[]
  healthy_count: number
  unhealthy_count: number
  healing_count: number
}

export const compromiserApi = {
  listServices: () =>
    api.get<{ items: CompromiserService[]; total: number }>('/api/compromiser/services'),

  compromise: (name: string, mode: CompromiseMode = 'both') =>
    api.post<{ name: string; mode: string; message: string }>(
      `/api/compromiser/services/${name}/compromise`,
      { mode },
    ),

  restore: (name: string) =>
    api.post<{ name: string; message: string }>(`/api/compromiser/services/${name}/restore`),
}

export const healerApi = {
  status: () => api.get<HealerStatus>('/api/healer/status'),

  manualHeal: (name: string) =>
    api.post<{ name: string; message: string; status: HealthState }>(
      `/api/healer/services/${name}/heal`,
    ),
}
