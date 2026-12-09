import { api } from './client'

// Reddit account creation by hand (backend: app/pipelines/reddit/manual.py).
// The backend opens the persona's proxied, fingerprinted browser on its own
// machine; the person signs up there, and the dashboard collects the result.

export type ManualRunStatus =
  | 'running'              // choosing the proxy, opening the browser
  | 'browser_open'         // the person is working in the window
  | 'waiting_credentials'  // window closed, account not saved yet
  | 'completed'
  | 'failed'
  | 'discarded'

export interface PersonaCheck {
  signal: string        // e.g. webgl_renderer, timezone, languages, webrtc_no_leak
  where: string         // page | iframe | worker | shared_worker | headers | network
  expected: unknown
  actual: unknown
  ok: boolean
  critical: boolean     // exposes the real machine, place or automation
}

export interface ManualRun {
  identity_id: string
  display_name: string
  username: string
  location: string
  email: string | null
  email_password: string | null
  url: string
  existing_account: string | null
  status: ManualRunStatus
  step_index: number
  steps: { name: string; manual: boolean }[]
  proxy: {
    label: string
    newly_claimed: boolean
    exit_ip: string
    country: string
    timezone: string
    isp: string
    hosting: boolean
  } | null
  fingerprint: {
    browser: string
    channel: string
    os: string
    screen: string
    viewport: string
    gpu: string
    locale: string
    timezone: string
    profile_dir: string
  } | null
  warnings: string[]
  account: { bot_id: string; username: string } | null
  // Every signal read from inside the window (page, iframe, workers, WebRTC)
  // compared with the persona, before any site is opened. A critical mismatch
  // stops the session. Null until the browser has started.
  persona_check: PersonaCheck[] | null
  browser_open: boolean
  error: string | null
  logs: string[]
  started_at: string
  updated_at: string
}

const BASE = '/api/pipelines/reddit/manual'

export const getManualRuns = async () => (await api.get<ManualRun[]>(BASE)).data

// Proxies a persona may use: its own, or still free. Only those in the
// persona's country when there are any (filtered_by_country).
export interface ProxyOption {
  id: string
  label: string
  provider: string
  type: string
  protocol: string
  country: string
  city: string | null
  healthy: boolean
  own: boolean            // already held by this persona
  account_proxy: boolean  // the IP its Reddit account was made from
  // Assigned to another persona (username) but no Reddit account is tied to it,
  // so it is not reserved: picking it moves it to this persona.
  assigned_to: string | null
  last_checked: string | null
}

export interface ProxyOptions {
  country: string
  providers: string[]     // only these providers are ever used for accounts (Webshare)
  filtered_by_country: boolean
  available: number
  in_country: number
  options: ProxyOption[]
}

export const getProxyOptions = async (identityId: string) =>
  (await api.get<ProxyOptions>(`${BASE}/personas/${identityId}/proxies`)).data

// proxyId empty = automatic: the persona's own proxy first, else the best free one.
export const startManualRun = async (identityId: string, url?: string, proxyId?: string) =>
  (await api.post<ManualRun>(BASE, {
    identity_id: identityId, url: url || undefined, proxy_id: proxyId || undefined,
  })).data

export const submitManualCredentials = async (identityId: string, username: string, password: string) =>
  (await api.post<ManualRun>(`${BASE}/${identityId}/credentials`, { username, password })).data

export const closeManualBrowser = async (identityId: string) =>
  (await api.post(`${BASE}/${identityId}/close-browser`)).data

export const discardManualRun = async (identityId: string) =>
  (await api.post<ManualRun>(`${BASE}/${identityId}/discard`)).data

export const forgetManualRun = async (identityId: string) => api.delete(`${BASE}/${identityId}`)

// A Reddit account made elsewhere, added to the fleet by hand (Fleet page).
export const addExistingAccount = async (body: {
  identity_id: string
  username: string
  password: string
  reddit_created?: string | null
  note?: string
}) => (await api.post<{ bot_id: string; username: string }>(`${BASE}/existing`, body)).data
