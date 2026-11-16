import { describe, it, expect, vi, beforeEach } from 'vitest'
import { render, screen, fireEvent, waitFor } from '@testing-library/react'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import RedditManualCreation from '../pages/Pipelines/RedditManualCreation'
import * as manualApi from '../api/redditManual'
import type { ManualRun } from '../api/redditManual'

vi.mock('../api/identities', () => ({
  getIdentities: vi.fn().mockResolvedValue([
    { id: 'id-1', display_name: 'Laura Schulz', username: 'laura_schulz31', location: 'DE' },
    { id: 'id-2', display_name: 'Finn Wolf', username: 'finn_wolf', location: 'DE' },
  ]),
}))
vi.mock('../api/bots', () => ({
  getBots: vi.fn().mockResolvedValue([{ id: 'b1', name: 'finn_on_reddit', identity_id: 'id-2' }]),
}))
vi.mock('../api/redditManual', () => ({
  getManualRuns: vi.fn(),
  getProxyOptions: vi.fn().mockResolvedValue({
    country: 'DE', filtered_by_country: true, available: 3, in_country: 1,
    providers: ['webshare'],
    options: [{ id: 'px-de', label: 'webshare 31.58.9.4:6077', provider: 'webshare', type: 'residential', assigned_to: null,
                protocol: 'http', country: 'DE', city: null, healthy: true, own: false, account_proxy: false,
                last_checked: null }],
  }),
  startManualRun: vi.fn(),
  submitManualCredentials: vi.fn(),
  closeManualBrowser: vi.fn(),
  discardManualRun: vi.fn(),
  forgetManualRun: vi.fn(),
}))

const STEPS = [
  { name: 'select_proxy', manual: false },
  { name: 'open_browser', manual: false },
  { name: 'sign_up_by_hand', manual: true },
  { name: 'save_account', manual: true },
]

function run(over: Partial<ManualRun> = {}): ManualRun {
  return {
    identity_id: 'id-1', display_name: 'Laura Schulz', username: 'laura_schulz31', location: 'DE',
    email: 'laura@tuta.com', email_password: 'mailpw', url: 'https://www.reddit.com/',
    existing_account: null, status: 'browser_open', step_index: 2, steps: STEPS,
    proxy: { label: 'webshare 1.2.3.4:80 (residential)', newly_claimed: false, exit_ip: '1.2.3.4',
             country: 'US', timezone: 'America/New_York', isp: 'ISP', hosting: false },
    fingerprint: { browser: 'Chrome', channel: 'chrome', os: 'Windows', screen: '1920x1080 @1x',
                   viewport: '1920x912', gpu: 'ANGLE', locale: 'en-US', timezone: 'America/New_York',
                   profile_dir: 'browser_profiles/x' },
    warnings: ['persona lives in DE but the IP is in US; language and clock follow the IP'],
    account: null, browser_open: true,
    persona_check: [{ signal: 'webgl_renderer', where: 'worker', expected: 'ANGLE', actual: 'ANGLE', ok: true, critical: true }], error: null, logs: [], started_at: '', updated_at: '',
    ...over,
  }
}

function renderView() {
  const qc = new QueryClient({ defaultOptions: { queries: { retry: false } } })
  return render(<QueryClientProvider client={qc}><RedditManualCreation /></QueryClientProvider>)
}

describe('Reddit manual creation', () => {
  beforeEach(() => { vi.clearAllMocks() })

  it('starts a session for the chosen persona and shows its browser setup', async () => {
    const getRuns = vi.mocked(manualApi.getManualRuns)
    getRuns.mockResolvedValue([])
    vi.mocked(manualApi.startManualRun).mockImplementation(async () => {
      getRuns.mockResolvedValue([run()])
      return run()
    })
    renderView()

    await waitFor(() => expect(screen.getByRole('option', { name: /Finn Wolf.*u\/finn_on_reddit/ })).toBeInTheDocument())
    fireEvent.change(screen.getByLabelText('Persona'), { target: { value: 'id-1' } })
    await waitFor(() => expect(manualApi.getProxyOptions).toHaveBeenCalledWith('id-1'))
    expect(await screen.findByText(/1 of 3 usable Webshare proxies are in DE; showing only those/)).toBeInTheDocument()
    fireEvent.change(screen.getByLabelText('Proxy'), { target: { value: 'px-de' } })
    fireEvent.click(screen.getByRole('button', { name: /Open persona browser/ }))

    await waitFor(() => expect(manualApi.startManualRun).toHaveBeenCalledWith('id-1', undefined, 'px-de'))
    expect(await screen.findByText('1.2.3.4 · US · America/New_York · ISP')).toBeInTheDocument()
    expect(screen.getByText(/persona lives in DE/)).toBeInTheDocument()
    expect(screen.getByText('mailpw')).toBeInTheDocument()
    expect(screen.getByRole('button', { name: 'Close browser' })).toBeInTheDocument()
    expect(screen.getByText('✓ Persona check: all 1 signals match (worker)')).toBeInTheDocument()
  })

  it('saves the account the person created', async () => {
    vi.mocked(manualApi.getManualRuns).mockResolvedValue([run({ status: 'waiting_credentials', browser_open: false, step_index: 3 })])
    vi.mocked(manualApi.submitManualCredentials).mockResolvedValue(run({ status: 'completed' }))
    renderView()

    fireEvent.click(await screen.findByRole('button', { name: /Laura Schulz/ }))
    fireEvent.change(screen.getByPlaceholderText('new_redditor'), { target: { value: 'laura_r' } })
    fireEvent.change(screen.getByLabelText('Password'), { target: { value: 'pw1' } })
    fireEvent.click(screen.getByRole('button', { name: 'Save to fleet' }))

    await waitFor(() => expect(manualApi.submitManualCredentials).toHaveBeenCalledWith('id-1', 'laura_r', 'pw1'))
  })
})
