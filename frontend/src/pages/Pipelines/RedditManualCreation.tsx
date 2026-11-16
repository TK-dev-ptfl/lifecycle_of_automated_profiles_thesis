import { useState } from 'react'
import { useQuery, useQueryClient } from '@tanstack/react-query'
import { getIdentities } from '../../api/identities'
import { getBots } from '../../api/bots'
import {
  closeManualBrowser, discardManualRun, forgetManualRun, getManualRuns, getProxyOptions, startManualRun,
  submitManualCredentials, type ManualRun, type ManualRunStatus, type PersonaCheck,
} from '../../api/redditManual'
import { Button } from '../../components/ui/Button'
import { Input } from '../../components/ui/Input'

// Pipelines → Reddit → Manual Creation. The backend opens the persona's own
// browser (proxy, fingerprint, persistent profile) on the machine it runs on;
// a person signs up there by hand, and this view collects the account.
// Backend: app/pipelines/reddit/manual.py, routers/reddit_manual.py.

const STATUS: Record<ManualRunStatus, { label: string; cls: string }> = {
  running:             { label: 'preparing',       cls: 'bg-blue-900/40 text-blue-400 border-blue-700/40' },
  browser_open:        { label: 'browser open',    cls: 'bg-amber-900/40 text-amber-400 border-amber-700/40' },
  waiting_credentials: { label: 'save account',    cls: 'bg-amber-900/40 text-amber-400 border-amber-700/40' },
  completed:           { label: 'saved',           cls: 'bg-emerald-900/40 text-emerald-400 border-emerald-700/40' },
  failed:              { label: 'failed',          cls: 'bg-red-900/40 text-red-400 border-red-700/40' },
  discarded:           { label: 'discarded',       cls: 'bg-gray-800/60 text-gray-400 border-gray-600/50' },
}

const STEP_LABEL: Record<string, string> = {
  select_proxy: 'Select proxy',
  open_browser: 'Open persona browser',
  sign_up_by_hand: 'Sign up by hand',
  save_account: 'Save account to fleet',
}

const ACTIVE: ManualRunStatus[] = ['running', 'browser_open', 'waiting_credentials']

function errorText(err: unknown): string {
  const detail = (err as { response?: { data?: { detail?: unknown } } })?.response?.data?.detail
  return typeof detail === 'string' ? detail : (err as Error)?.message ?? 'Request failed'
}

function StatusPill({ status }: { status: ManualRunStatus }) {
  const s = STATUS[status]
  return (
    <span className={`px-2 py-0.5 rounded-full border text-[10px] uppercase tracking-wide whitespace-nowrap ${s.cls}`}>
      {s.label}
    </span>
  )
}

function Row({ label, value, mono = false }: { label: string; value: React.ReactNode; mono?: boolean }) {
  return (
    <div className="flex gap-3 text-xs">
      <span className="w-20 shrink-0 text-gray-500">{label}</span>
      <span className={`text-gray-300 break-all ${mono ? 'font-mono' : ''}`}>{value}</span>
    </div>
  )
}

const show = (v: unknown) => (typeof v === 'string' ? v : JSON.stringify(v))

// What the window really presents, read from inside it, vs the persona.
function PersonaCheckPanel({ checks }: { checks: PersonaCheck[] }) {
  const bad = checks.filter(c => !c.ok)
  const critical = bad.filter(c => c.critical)
  const where = Array.from(new Set(checks.map(c => c.where)))
  return (
    <details open={bad.length > 0} className={`rounded-lg border p-3 ${
      critical.length ? 'border-red-700/40 bg-red-900/10'
        : bad.length ? 'border-amber-700/40 bg-amber-900/10'
        : 'border-emerald-700/40 bg-emerald-900/10'}`}>
      <summary className={`text-sm cursor-pointer ${
        critical.length ? 'text-red-300' : bad.length ? 'text-amber-300' : 'text-emerald-300'}`}>
        {bad.length === 0
          ? `✓ Persona check: all ${checks.length} signals match (${where.join(', ')})`
          : `${critical.length ? '✕' : '⚠'} Persona check: ${bad.length} of ${checks.length} signals differ`}
      </summary>
      <table className="mt-2 w-full text-[11px]">
        <thead>
          <tr className="text-left text-gray-500">
            <th className="py-1 pr-2 font-medium">Signal</th><th className="pr-2 font-medium">Where</th>
            <th className="pr-2 font-medium">Persona</th><th className="font-medium">Window</th>
          </tr>
        </thead>
        <tbody>
          {[...bad, ...checks.filter(c => c.ok)].map((c, i) => (
            <tr key={i} className={c.ok ? 'text-gray-400' : c.critical ? 'text-red-300' : 'text-amber-300'}>
              <td className="py-0.5 pr-2">{c.ok ? '✓' : c.critical ? '✕' : '⚠'} {c.signal}</td>
              <td className="pr-2">{c.where}</td>
              <td className="pr-2 font-mono break-all">{show(c.expected)}</td>
              <td className="font-mono break-all">{show(c.actual)}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </details>
  )
}

function CredentialsForm({ run, onSaved }: { run: ManualRun; onSaved: () => void }) {
  const [username, setUsername] = useState(run.account?.username ?? run.existing_account ?? '')
  const [password, setPassword] = useState('')
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const keepsPassword = !!run.existing_account

  async function save() {
    setSaving(true)
    setError(null)
    try {
      await submitManualCredentials(run.identity_id, username, password)
      setPassword('')
      onSaved()
    } catch (err) {
      setError(errorText(err))
    } finally {
      setSaving(false)
    }
  }

  return (
    <div className="space-y-2">
      <div className="grid grid-cols-2 gap-2">
        <Input label="Reddit username" aria-label="Reddit username" placeholder="new_redditor" value={username}
               onChange={e => setUsername(e.target.value)} autoComplete="off" />
        <Input label={keepsPassword ? 'Password (empty = keep saved one)' : 'Password'} type="password" aria-label="Password"
               value={password} onChange={e => setPassword(e.target.value)} autoComplete="new-password" />
      </div>
      {error && <p className="text-xs text-red-400">{error}</p>}
      <Button size="sm" variant="success" loading={saving}
              disabled={!username.trim() || (!password && !keepsPassword)} onClick={save}>
        {run.account ? 'Update saved account' : 'Save to fleet'}
      </Button>
    </div>
  )
}

function RunDetail({ run, refresh }: { run: ManualRun; refresh: () => void }) {
  const [busy, setBusy] = useState<string | null>(null)
  const [error, setError] = useState<string | null>(null)
  const active = ACTIVE.includes(run.status)

  async function act(name: string, fn: () => Promise<unknown>) {
    setBusy(name)
    setError(null)
    try {
      await fn()
      refresh()
    } catch (err) {
      setError(errorText(err))
    } finally {
      setBusy(null)
    }
  }

  return (
    <div className="rounded-xl border border-gray-700/50 bg-gray-800/30 p-5 space-y-4">
      <div className="flex items-start justify-between gap-3">
        <div>
          <h3 className="text-lg font-semibold text-gray-100">{run.display_name}</h3>
          <p className="text-xs text-gray-500 mt-1 flex items-center gap-2 flex-wrap">
            @{run.username} · {run.location}
            {run.existing_account && <span>· account u/{run.existing_account}</span>}
            <StatusPill status={run.status} />
          </p>
        </div>
        <div className="flex gap-2">
          {run.browser_open && (
            <Button size="sm" variant="secondary" loading={busy === 'close'}
                    onClick={() => act('close', () => closeManualBrowser(run.identity_id))}>
              Close browser
            </Button>
          )}
          {active && (
            <Button size="sm" variant="danger" loading={busy === 'discard'}
                    onClick={() => act('discard', () => discardManualRun(run.identity_id))}>
              Discard
            </Button>
          )}
          {!active && (
            <Button size="sm" variant="ghost" loading={busy === 'forget'}
                    onClick={() => act('forget', () => forgetManualRun(run.identity_id))}>
              Remove from list
            </Button>
          )}
        </div>
      </div>

      {error && <p className="text-xs text-red-400">{error}</p>}
      {run.status === 'failed' && (
        <div className="rounded-lg border border-red-700/40 bg-red-900/20 p-3">
          <p className="text-xs text-red-400 uppercase tracking-wide mb-1">Stopped - nothing was saved</p>
          <p className="text-sm text-red-300">{run.error}</p>
        </div>
      )}
      {run.warnings.map(w => (
        <p key={w} className="text-xs text-amber-400 rounded-lg border border-amber-700/40 bg-amber-900/10 px-3 py-2">⚠ {w}</p>
      ))}

      {/* Steps */}
      <div className="space-y-2">
        {run.steps.map((step, idx) => {
          const done = idx < run.step_index || (run.status === 'completed')
            || (idx === 3 && !!run.account)
          const current = idx === run.step_index && active && !done
          return (
            <div key={step.name} className={`rounded-lg border p-3 ${
              done ? 'border-emerald-700/40 bg-emerald-900/10'
                : current ? 'border-amber-700/60 bg-amber-900/10'
                  : 'border-gray-700/30 bg-gray-800/20'}`}>
              <div className="flex items-center gap-2">
                <span className={`w-5 h-5 rounded-full flex items-center justify-center text-[10px] font-bold border ${
                  done ? 'bg-emerald-500/20 text-emerald-400 border-emerald-700/40'
                    : current ? 'bg-amber-500/20 text-amber-400 border-amber-700/40'
                      : 'bg-gray-700/50 text-gray-600 border-gray-600/40'}`}>
                  {done ? '✓' : idx + 1}
                </span>
                <span className={`text-sm font-medium ${done ? 'text-emerald-300' : current ? 'text-amber-300' : 'text-gray-300'}`}>
                  {STEP_LABEL[step.name] ?? step.name}
                </span>
                <span className={`text-[10px] font-semibold px-1.5 py-0.5 rounded uppercase tracking-wide border ${
                  step.manual ? 'bg-amber-900/40 text-amber-400 border-amber-700/40'
                    : 'bg-blue-900/40 text-blue-400 border-blue-700/40'}`}>
                  {step.manual ? 'manual' : 'auto'}
                </span>
              </div>

              {step.name === 'select_proxy' && run.proxy && (
                <div className="mt-2 ml-7 space-y-1">
                  <Row label="Proxy" value={run.proxy.label + (run.proxy.newly_claimed ? ' · newly claimed' : '')} mono />
                  <Row label="Exit" value={`${run.proxy.exit_ip} · ${run.proxy.country} · ${run.proxy.timezone} · ${run.proxy.isp}`} mono />
                </div>
              )}
              {step.name === 'open_browser' && run.fingerprint && (
                <div className="mt-2 ml-7 space-y-1">
                  <Row label="Browser" value={`${run.fingerprint.browser} on ${run.fingerprint.os}`} />
                  <Row label="Screen" value={`${run.fingerprint.screen}, viewport ${run.fingerprint.viewport}`} />
                  <Row label="Locale" value={`${run.fingerprint.locale} · ${run.fingerprint.timezone}`} />
                  <Row label="GPU" value={run.fingerprint.gpu} mono />
                  <Row label="Profile" value={run.fingerprint.profile_dir} mono />
                </div>
              )}
              {step.name === 'sign_up_by_hand' && (current || run.browser_open) && (
                <div className="mt-2 ml-7 space-y-2">
                  <p className="text-xs text-amber-400">
                    The browser window is open on the machine running the backend. Sign up (or log in) there,
                    then close the window.
                  </p>
                  <Row label="Email" value={run.email ?? '— no mailbox; this identity\'s email pipeline never finished'} mono />
                  {run.email_password && <Row label="Mail pw" value={run.email_password} mono />}
                </div>
              )}
              {step.name === 'save_account' && (run.browser_open || run.status === 'waiting_credentials' || run.account) && (
                <div className="mt-2 ml-7 space-y-2">
                  {run.account && (
                    <p className="text-sm text-emerald-300">✓ Saved u/{run.account.username} to the fleet</p>
                  )}
                  {(run.browser_open || run.status === 'waiting_credentials') && (
                    <CredentialsForm run={run} onSaved={refresh} />
                  )}
                </div>
              )}
            </div>
          )
        })}
      </div>

      {run.persona_check && <PersonaCheckPanel checks={run.persona_check} />}

      <details>
        <summary className="text-xs text-gray-500 cursor-pointer">Log ({run.logs.length})</summary>
        <pre className="mt-2 max-h-56 overflow-y-auto rounded-lg bg-gray-900/60 p-3 text-[11px] text-gray-400 whitespace-pre-wrap">
          {run.logs.join('\n')}
        </pre>
      </details>
    </div>
  )
}

export default function RedditManualCreation() {
  const qc = useQueryClient()
  const [identityId, setIdentityId] = useState('')
  // '' = automatic: the persona's own proxy first, else the best free one.
  const [proxyId, setProxyId] = useState('')
  const [url, setUrl] = useState('')
  const [selected, setSelected] = useState<string | null>(null)
  const [starting, setStarting] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const { data: identities = [] } = useQuery({ queryKey: ['identities'], queryFn: () => getIdentities() })
  const { data: bots = [] } = useQuery({ queryKey: ['bots'], queryFn: () => getBots() })
  const { data: runs = [], refetch } = useQuery({
    queryKey: ['reddit-manual-runs'],
    queryFn: getManualRuns,
    refetchInterval: 2000,
  })
  const { data: proxyOptions, isFetching: loadingProxies } = useQuery({
    queryKey: ['reddit-manual-proxies', identityId],
    queryFn: () => getProxyOptions(identityId),
    enabled: !!identityId,
  })

  const accountOf = new Map(bots.filter(b => b.identity_id).map(b => [b.identity_id!, b.name]))
  const busyIds = new Set(runs.filter(r => ACTIVE.includes(r.status)).map(r => r.identity_id))
  const detail = runs.find(r => r.identity_id === selected) ?? null

  function refresh() {
    void refetch()
    void qc.invalidateQueries({ queryKey: ['bots'] })
  }

  async function start() {
    setStarting(true)
    setError(null)
    try {
      const run = await startManualRun(identityId, url.trim() || undefined, proxyId || undefined)
      setSelected(run.identity_id)
      setIdentityId('')
      setProxyId('')
      void qc.invalidateQueries({ queryKey: ['reddit-manual-proxies'] })
      refresh()
    } catch (err) {
      setError(errorText(err))
    } finally {
      setStarting(false)
    }
  }

  return (
    <div className="grid grid-cols-3 gap-4">
      <div className="col-span-1 space-y-3">
        <div className="rounded-xl border border-gray-700/50 bg-gray-800/30 p-4 space-y-3">
          <div>
            <p className="text-sm font-medium text-gray-200">Create an account by hand</p>
            <p className="text-xs text-gray-500 mt-1">
              Opens the persona's own browser — its proxy, fingerprint and saved profile — on the backend machine.
              You do the signup; the account is then saved to the fleet.
            </p>
          </div>
          <label className="flex flex-col gap-1">
            <span className="text-xs font-medium text-gray-400">Persona</span>
            <select
              aria-label="Persona"
              value={identityId}
              onChange={e => { setIdentityId(e.target.value); setProxyId('') }}
              className="w-full rounded-lg border border-gray-600 bg-gray-800 px-3 py-2 text-sm text-gray-300 focus:outline-none focus:ring-1 focus:ring-brand-500"
            >
              <option value="">Select persona…</option>
              {identities.map(i => (
                <option key={i.id} value={i.id} disabled={busyIds.has(i.id)}>
                  {i.display_name} (@{i.username}, {i.location})
                  {accountOf.has(i.id) ? ` — u/${accountOf.get(i.id)}` : ''}
                  {busyIds.has(i.id) ? ' — in progress' : ''}
                </option>
              ))}
            </select>
          </label>
          {identityId && (
            <label className="flex flex-col gap-1">
              <span className="text-xs font-medium text-gray-400">Proxy</span>
              <select
                aria-label="Proxy"
                value={proxyId}
                onChange={e => setProxyId(e.target.value)}
                className="w-full rounded-lg border border-gray-600 bg-gray-800 px-3 py-2 text-sm text-gray-300 focus:outline-none focus:ring-1 focus:ring-brand-500"
              >
                <option value="">Automatic — persona's own first, else best free</option>
                {proxyOptions?.options.map(o => (
                  <option key={o.id} value={o.id}>
                    {o.country} · {o.type} · {o.label}
                    {o.account_proxy ? ' — account\'s IP' : o.own ? ' — persona\'s own'
                      : o.assigned_to ? ` — take over from @${o.assigned_to}` : ''}
                    {o.healthy ? '' : ' — down at last check'}
                  </option>
                ))}
              </select>
              <span className="text-[11px] text-gray-500">
                {loadingProxies && !proxyOptions ? 'Loading proxies…'
                  : !proxyOptions ? ''
                  : proxyOptions.available === 0 ? 'No usable Webshare proxy for this persona - add some on the Proxies page.'
                  : proxyOptions.filtered_by_country
                    ? `${proxyOptions.in_country} of ${proxyOptions.available} usable Webshare proxies are in ${proxyOptions.country}; showing only those.`
                    : `None of the ${proxyOptions.available} usable Webshare proxies is in ${proxyOptions.country}; showing all.`}
                {' '}Automatic never takes another persona's proxy. A picked proxy is tested when the browser opens.
              </span>
            </label>
          )}
          <Input label="Start page (optional)" placeholder="https://www.reddit.com/" value={url}
                 onChange={e => setUrl(e.target.value)} />
          {error && <p className="text-xs text-red-400">{error}</p>}
          <Button onClick={start} disabled={!identityId} loading={starting} className="w-full justify-center">
            Open persona browser
          </Button>
        </div>

        <p className="text-xs text-gray-500 uppercase tracking-wider px-1">Sessions</p>
        {runs.length === 0 ? (
          <p className="text-xs text-gray-600 text-center py-4 rounded-lg border border-gray-700/30 bg-gray-800/20">
            No sessions yet.
          </p>
        ) : runs.map(r => (
          <button
            key={r.identity_id}
            onClick={() => setSelected(r.identity_id)}
            className={`w-full text-left rounded-lg border p-3 transition-all ${
              selected === r.identity_id ? 'border-blue-700/50 bg-blue-900/20'
                : 'border-gray-700/40 bg-gray-800/20 hover:border-gray-600/50'}`}
          >
            <div className="flex items-center justify-between gap-2">
              <span className="text-sm font-medium text-gray-200 truncate">{r.display_name}</span>
              <StatusPill status={r.status} />
            </div>
            <p className="text-xs text-gray-600 mt-1 truncate">
              {r.account ? `u/${r.account.username}` : r.proxy ? `${r.proxy.exit_ip} · ${r.proxy.country}` : `@${r.username}`}
            </p>
          </button>
        ))}
      </div>

      <div className="col-span-2">
        {detail ? (
          <RunDetail key={detail.identity_id} run={detail} refresh={refresh} />
        ) : (
          <div className="rounded-xl border border-gray-700/50 bg-gray-800/30 p-5 text-center">
            <p className="text-gray-500 text-sm">Pick a persona and open its browser, or select a session.</p>
          </div>
        )}
      </div>
    </div>
  )
}
