import { useState } from 'react'
import { useMutation, useQueryClient } from '@tanstack/react-query'
import { addExistingAccount, startManualRun } from '../../api/redditManual'
import { Button } from '../../components/ui/Button'
import { Modal } from '../../components/ui/Modal'
import type { Bot, Identity } from '../../types'

// A Reddit account made elsewhere, added to the fleet by hand
// (backend: pipelines/reddit/manual.add_existing). It is tied to a persona
// with no account yet. It has no session in the persona's browser until it
// logs in there once: "Log in now" opens that browser on Reddit's login page
// (the session shows under Pipelines -> Reddit -> Manual Creation).

export function AddExistingAccount({ isOpen, onClose, identities, bots }: {
  isOpen: boolean
  onClose: () => void
  identities: Identity[]
  bots: Bot[]
}) {
  const qc = useQueryClient()
  const taken = new Set(bots.map(b => b.identity_id).filter(Boolean))
  const free = identities.filter(i => !taken.has(i.id))
  const [identityId, setIdentityId] = useState('')
  const [username, setUsername] = useState('')
  const [password, setPassword] = useState('')
  const [created, setCreated] = useState('')
  const [note, setNote] = useState('')
  const [added, setAdded] = useState<string | null>(null)

  const reset = () => { setIdentityId(''); setUsername(''); setPassword(''); setCreated(''); setNote(''); setAdded(null) }
  const close = () => { reset(); onClose() }

  const save = useMutation({
    mutationFn: () => addExistingAccount({ identity_id: identityId, username, password, reddit_created: created || null, note }),
    onSuccess: (r) => { setAdded(r.username); qc.invalidateQueries({ queryKey: ['bots'] }) },
  })
  const login = useMutation({
    mutationFn: () => startManualRun(identityId, 'https://www.reddit.com/login/'),
    onSuccess: close,
  })
  const error = (save.error ?? login.error) as any
  const field = 'w-full rounded-lg border border-gray-600 bg-gray-800 px-3 py-1.5 text-sm text-gray-100'

  return (
    <Modal title="Add existing Reddit account" isOpen={isOpen} onClose={close}
      footer={added ? (
        <div className="flex justify-end gap-2">
          <Button variant="ghost" onClick={close}>Later</Button>
          <Button loading={login.isPending} onClick={() => login.mutate()}>Log in now in the persona's browser</Button>
        </div>
      ) : (
        <div className="flex justify-end gap-2">
          <Button variant="ghost" onClick={close}>Cancel</Button>
          <Button loading={save.isPending} disabled={!identityId || !username || !password} onClick={() => save.mutate()}>Add to fleet</Button>
        </div>
      )}>
      {added ? (
        <div className="space-y-2 text-sm text-gray-300">
          <p>u/{added} is in the fleet.</p>
          <p className="text-gray-400">
            Before it can run a task it must be logged in once in its persona's browser (same fingerprint, profile and
            proxy every time). "Log in now" opens that browser on Reddit's login page; log in, close the window, then
            confirm the username in Pipelines → Reddit → Manual Creation (leave the password empty to keep the saved one).
          </p>
        </div>
      ) : (
        <div className="space-y-3 text-sm">
          <label className="block text-gray-400">Persona (one persona, one account)
            <select className={field} value={identityId} onChange={e => setIdentityId(e.target.value)}>
              <option value="">Select persona…</option>
              {free.map(i => <option key={i.id} value={i.id}>{i.display_name} (@{i.username}, {i.location})</option>)}
            </select>
            {free.length === 0 && <span className="text-xs text-amber-400">Every persona already has an account.</span>}
          </label>
          <label className="block text-gray-400">Reddit username
            <input className={field} value={username} onChange={e => setUsername(e.target.value)} placeholder="without u/" />
          </label>
          <label className="block text-gray-400">Password
            <input className={field} type="password" value={password} onChange={e => setPassword(e.target.value)} />
          </label>
          <label className="block text-gray-400">Created on Reddit (optional; the task schedule ramps up by account age)
            <input className={field} type="date" value={created} onChange={e => setCreated(e.target.value)} />
          </label>
          <label className="block text-gray-400">Note (where the account comes from)
            <input className={field} value={note} onChange={e => setNote(e.target.value)} />
          </label>
        </div>
      )}
      {error && <p className="mt-3 text-sm text-red-400">{String(error?.response?.data?.detail ?? error)}</p>}
    </Modal>
  )
}
