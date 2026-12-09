import { useQuery } from '@tanstack/react-query'
import { format, formatDistanceToNow } from 'date-fns'
import { downloadRunsCsv, getRuns } from '../../api/monitoring'
import { Card } from '../../components/ui/Card'
import { Badge } from '../../components/ui/Badge'
import { Button } from '../../components/ui/Button'

// Observes the Reddit accounts: how they ran their tasks on schedule, and when
// each got blocked or shadowbanned. Nothing is controlled from here - tasks are
// run from Tasks, accounts live in Fleet, status checks by hand are entered on
// the account's page.

type Variant = 'success' | 'warning' | 'danger' | 'info' | 'gray' | 'purple'

function stateVariant(state: string): Variant {
  if (state === 'active') return 'success'
  if (state === 'created' || state === 'unknown') return 'gray'
  if (state === 'logged_out' || state === 'restricted' || state === 'extra_verification') return 'warning'
  return 'danger'
}

const levelVariant: Record<string, Variant> = { info: 'gray', warn: 'warning', error: 'danger', flag: 'danger' }
const when = (iso?: string | null) => (iso ? format(new Date(iso), 'd MMM HH:mm') : '—')
const ago = (iso?: string | null) => (iso ? formatDistanceToNow(new Date(iso), { addSuffix: true }) : '')

export default function MonitoringPage() {
  const { data, error } = useQuery({ queryKey: ['monitoring-runs'], queryFn: getRuns, refetchInterval: 10_000 })
  const accounts = data?.accounts ?? []
  const events = data?.events ?? []
  const current = data?.current_session

  return (
    <div className="space-y-5">
      <Card title="Reddit accounts" action={
        <Button size="sm" variant="secondary" onClick={() => downloadRunsCsv()}>Export log (CSV)</Button>}
        noPad>
        {current && (
          <p className="border-b border-gray-700/50 px-5 py-2 text-sm text-blue-300">
            Running now: u/{current.name}, task {current.task}, session {current.session ?? '(by hand)'}, {current.phase}
            {current.last ? ` - ${current.last}` : ''}
          </p>
        )}
        <table className="w-full text-sm">
          <thead className="border-b border-gray-700/60 text-left text-xs uppercase text-gray-500">
            <tr>
              <th className="px-4 py-2">Account</th>
              <th className="px-4 py-2">Task</th>
              <th className="px-4 py-2">State</th>
              <th className="px-4 py-2">Sessions run / planned</th>
              <th className="px-4 py-2">Missed · skipped · failed</th>
              <th className="px-4 py-2">Next session</th>
              <th className="px-4 py-2">Blocked / shadowbanned</th>
              <th className="px-4 py-2">Last check by hand</th>
            </tr>
          </thead>
          <tbody>
            {accounts.map((a) => (
              <tr key={a.bot_id} className="border-b border-gray-800 align-top">
                <td className="px-4 py-2 font-medium text-gray-100">u/{a.name}
                  <div className="text-xs font-normal text-gray-500">created {when(a.created_at)}</div></td>
                <td className="px-4 py-2 text-gray-300">{a.task ?? <span className="text-gray-500">none (idle)</span>}
                  {a.task_status && <div className="text-xs text-gray-500">{a.task_status}</div>}</td>
                <td className="px-4 py-2"><Badge label={a.state} variant={stateVariant(a.state)} />
                  <div className="text-xs text-gray-500">{ago(a.since)}{a.layer ? ` · ${a.layer}` : ''}</div></td>
                <td className="px-4 py-2 text-gray-300">{a.sessions.done} / {a.sessions.planned}</td>
                <td className="px-4 py-2 text-gray-300">{a.sessions.missed} · {a.sessions.skipped} · {a.sessions.failed}</td>
                <td className="px-4 py-2 text-gray-300">{when(a.next_session)}<div className="text-xs text-gray-500">{ago(a.next_session)}</div></td>
                <td className="px-4 py-2 text-xs">{a.barrier_at
                  ? <><span className="text-red-300">{when(a.barrier_at)}</span><div className="text-gray-500">{a.barrier}</div></>
                  : <span className="text-gray-500">—</span>}</td>
                <td className="px-4 py-2 text-xs text-gray-300">{a.last_check_at ? when(a.last_check_at) : <span className="text-amber-400">never</span>}</td>
              </tr>
            ))}
            {accounts.length === 0 && (
              <tr><td colSpan={8} className="px-4 py-6 text-center text-gray-500">No Reddit accounts yet.</td></tr>
            )}
          </tbody>
        </table>
        {error && <p className="px-5 py-2 text-sm text-red-400">{String(error)}</p>}
      </Card>

      <Card title="Run log" noPad>
        <ul className="max-h-[32rem] divide-y divide-gray-800 overflow-y-auto text-sm">
          {events.map((e) => (
            <li key={e.id} className="flex gap-3 px-5 py-2">
              <span className="w-24 shrink-0 text-xs text-gray-500">{when(e.at)}</span>
              <span className="w-32 shrink-0 truncate text-gray-200">u/{e.account}</span>
              <Badge label={e.level === 'flag' ? 'barrier' : e.category} variant={levelVariant[e.level]} />
              <span className="text-gray-300">{e.message}
                {e.evidence && <span className="block font-mono text-xs text-gray-500">{e.evidence}</span>}</span>
            </li>
          ))}
          {events.length === 0 && <li className="px-5 py-6 text-center text-gray-500">Nothing has run yet.</li>}
        </ul>
      </Card>
    </div>
  )
}
