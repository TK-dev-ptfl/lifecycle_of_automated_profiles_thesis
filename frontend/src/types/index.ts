export type BotStatus = 'running' | 'paused' | 'stopped' | 'flagged' | 'banned'
export type BotMode = 'growing' | 'trust' | 'executing' | 'maintaining'
export type BotState = 'in_pipeline' | 'in_task' | 'not_active' | 'blocked'
export type CommunicationMode = 'official_api' | 'unofficial_api' | 'scraping' | 'human_emulation'
export type BehaviourPattern = 'passive' | 'reactive' | 'proactive' | 'aggressive'
export type IdentityStatus = 'fresh' | 'active' | 'flagged' | 'burned'
export type ProxyProtocol = 'http' | 'socks5'
export type ProxyType = 'residential' | 'datacenter' | 'mobile'
export type TaskType = 'scrape' | 'post' | 'engage' | 'monitor' | 'seed' | 'vote' | 'warmup'
export type TaskStatus = 'idle' | 'running' | 'paused' | 'completed' | 'failed'
export type SyncMode = 'independent' | 'sharded' | 'coordinated'
export type LogLevel = 'info' | 'warn' | 'error' | 'flag'
export type LogCategory = 'action' | 'system' | 'network' | 'detection'

export interface Platform {
  id: string
  name: string
  display_name: string
  is_enabled: boolean
  rate_limits: Record<string, unknown>
  adapter_config: Record<string, unknown>
  created_at: string
}

export interface Identity {
  id: string
  display_name: string
  username: string
  // Null until the email pipeline finishes and attaches a mailbox - an
  // identity is created before it has an email, not after.
  email: string | null
  email_provider: string | null
  // Write-only: which EmailPlatform to run the signup pipeline against when
  // email is omitted. Not returned by the API, only accepted on create.
  email_platform_id?: string
  // Write-only: a proxy already live-tested and reserved for this identity
  // by the caller. Not returned by the API, only accepted on create - the
  // backend claims it atomically in the same request that creates the
  // identity, so it's guaranteed in place before the background pipeline
  // starts (see IdentityCreate.proxy_id in the backend schema for why a
  // separate follow-up PATCH used to race the pipeline's own proxy step).
  proxy_id?: string
  phone_number?: string
  phone_provider?: string
  profile_photo_url?: string
  bio?: string
  location: string
  age: number
  interests: string[]
  browser_profile_id: string
  browser_profile_provider: string
  status: IdentityStatus
  created_at: string
}

export interface Proxy {
  id: string
  host: string
  port: number
  username?: string
  protocol: ProxyProtocol
  type: ProxyType
  country: string
  city?: string
  provider: string
  assigned_bot_id?: string
  is_healthy: boolean
  // Set once a pipeline has used this proxy, or it was retired after failing in
  // real use. Permanent: a proxy with this set is never offered to another
  // identity, and the row survives only so a later scrape can't re-import the
  // same address. assigned_bot_id without this means merely reserved.
  consumed_at?: string | null
  // A rotating ("backbone") endpoint: one host:port that hands out a different
  // exit IP per connection. The one proxy that is reusable across identities -
  // consecutive identities get different addresses even though they dial the
  // same hostname - so it is never locked or retired.
  is_rotating?: boolean
  // The Reddit account tied to this proxy, if any. For always-on (Webshare)
  // proxies that is the only thing that reserves one: assigned_bot_id there
  // just means "assigned to a persona", which another persona can take over.
  reserved_by?: string | null
  last_checked: string
  created_at: string
}

export interface Bot {
  id: string
  name: string
  platform_id: string
  identity_id?: string
  password?: string
  proxy_id?: string
  skeleton: string
  mode: BotMode
  status: BotStatus
  state?: BotState
  communication_mode: CommunicationMode
  behaviour_pattern: BehaviourPattern
  parameters: Record<string, unknown>
  algorithm_config: Record<string, unknown>
  task_id?: string
  flag_count: number
  last_active: string
  created_at: string
  updated_at: string
}

export interface Task {
  id: string
  name: string
  platform_id: string
  type: TaskType
  status: TaskStatus
  payload: Record<string, unknown>
  schedule: Record<string, unknown>
  concurrency: number
  sync_mode: SyncMode
  success_criteria: Record<string, unknown>
  result_count: number
  error_count: number
  created_at: string
  started_at?: string
  completed_at?: string
}

export interface Log {
  id: string
  bot_id: string
  task_id?: string
  level: LogLevel
  category: LogCategory
  message: string
  metadata: Record<string, unknown>
  created_at: string
}

export interface BotStats {
  actions_today: number
  actions_lifetime: number
  success_rate: number
  uptime_hours: number
  flag_count: number
}

export interface FleetSummary {
  total: number
  by_status: Record<BotStatus, number>
  by_mode: Record<BotMode, number>
}

export interface FleetHealthItem {
  id: string
  name: string
  status: BotStatus
  mode: BotMode
  flag_count: number
  last_active: string
}

export interface TokenResponse {
  access_token: string
  refresh_token: string
  token_type: string
}

export type EmailType = 'temporary' | 'own_mailserver' | 'classic'

export interface EmailPlatform {
  id: string
  type: EmailType
  name: string
  domain: string
  created_at: string
}

export interface EmailAccount {
  id: string
  type: EmailType
  provider_id: string
  address: string
  password?: string
  created_at: string
  used_by_bot_id: string | null
  ever_blocked: boolean
  blocked_on_platforms: string[]
}
