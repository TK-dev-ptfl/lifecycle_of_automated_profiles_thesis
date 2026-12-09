import { api } from './client'

// Read-only record of how the Reddit accounts ran their tasks
// (backend: routers/monitoring.py over the bots' logs).

export interface MonitoredAccount {
  bot_id: string
  name: string
  created_at: string | null
  task: string | null
  task_status: string | null
  state: string
  since: string | null
  layer: string
  sessions: { planned: number; done: number; missed: number; skipped: number; failed: number }
  next_session: string | null
  barrier_at: string | null
  barrier: string | null
  last_check_at: string | null
}

export interface MonitoredEvent {
  id: string
  at: string | null
  account: string | null
  level: 'info' | 'warn' | 'error' | 'flag'
  category: 'action' | 'system' | 'network' | 'detection'
  message: string
  evidence: string | null
}

export interface RunsOverview {
  accounts: MonitoredAccount[]
  events: MonitoredEvent[]
  current_session: { name: string; task: string; session: number | null; phase: string; last?: string } | null
}

export const getRuns = async () => (await api.get<RunsOverview>('/api/monitoring/runs')).data

export const downloadRunsCsv = async () => {
  const { data } = await api.get<string>('/api/monitoring/runs.csv', { responseType: 'text' })
  const url = URL.createObjectURL(new Blob([data], { type: 'text/csv' }))
  const a = document.createElement('a')
  a.href = url
  a.download = `reddit-runs-${new Date().toISOString().slice(0, 10)}.csv`
  a.click()
  URL.revokeObjectURL(url)
}
