import { useState } from 'react'
import { useMutation, useQueryClient } from '@tanstack/react-query'
import { formatDistanceToNow } from 'date-fns'
import { recordStatusCheck } from '../../api/bots'
import { Badge } from '../../components/ui/Badge'
import { Button } from '../../components/ui/Button'
import type { Bot } from '../../types'

// The account's lifecycle state, and a status check done by hand
// (backend: monitoring/health_checker.manual_check). A shadowban can only be
// seen this way: the profile is missing from a separate, logged-out window
// while the account itself still logs in. Every check is logged and shows on
// the Monitoring page.

const STATES = ['active', 'shadowbanned', 'suspended', 'restricted', 'extra_verification', 'logged_out', 'creation_failed']

export function StatusCheck({ bot }: { bot: Bot }) {
  const qc = useQueryClient()
  const life = ((bot.parameters ?? {}) as Record<string, any>).lifecycle as { state?: string; since?: string } | undefined
  const [state, setState] = useState('active')
  const [karma, setKarma] = useState('')
  const [note, setNote] = useState('')
  const [evidence, setEvidence] = useState('')
  const save = useMutation({
    mutationFn: () => recordStatusCheck(bot.id, { state, karma: karma === '' ? null : Number(karma), note, evidence }),
    onSuccess: () => {
      setNote(''); setEvidence(''); setKarma('')
      qc.invalidateQueries({ queryKey: ['bot', bot.id] })
      qc.invalidateQueries({ queryKey: ['bot-logs', bot.id] })
    },
  })
  const field = 'rounded-lg border border-gray-600 bg-gray-800 px-2.5 py-1.5 text-sm text-gray-100'

  return (
    <div className="rounded-xl border border-gray-700/50 bg-gray-900/40 p-4 space-y-3">
      <div className="flex items-center justify-between">
        <p className="text-xs font-semibold uppercase tracking-wider text-gray-500">Account state</p>
        <div className="flex items-center gap-2 text-xs text-gray-500">
          <Badge label={life?.state ?? 'created'} variant={!life?.state || life.state === 'active' || life.state === 'created' ? 'gray' : 'danger'} />
          {life?.since && formatDistanceToNow(new Date(life.since), { addSuffix: true })}
        </div>
      </div>
      <p className="text-xs text-gray-500">
        Status check by hand, once a day: open <span className="font-mono">reddit.com/user/{bot.name}</span> in a separate,
        logged-out window. Missing there while the account still logs in = shadowbanned.
      </p>
      <div className="grid grid-cols-4 gap-2">
        <select className={field} value={state} onChange={e => setState(e.target.value)}>
          {STATES.map(s => <option key={s} value={s}>{s}</option>)}
        </select>
        <input className={field} placeholder="karma" value={karma} onChange={e => setKarma(e.target.value.replace(/[^0-9-]/g, ''))} />
        <input className={`${field} col-span-2`} placeholder="what you saw, verbatim" value={note} onChange={e => setNote(e.target.value)} />
        <input className={`${field} col-span-3`} placeholder="evidence: screenshot file or link" value={evidence} onChange={e => setEvidence(e.target.value)} />
        <Button size="sm" onClick={() => save.mutate()} loading={save.isPending}>Record check</Button>
      </div>
      {save.isError && <p className="text-xs text-red-400">{String((save.error as any)?.response?.data?.detail ?? save.error)}</p>}
    </div>
  )
}
