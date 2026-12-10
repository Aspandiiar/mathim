import { buildMockCode, pickThumbnail, SAMPLE_VIDEO_URL, SEED_JOBS } from '@/lib/mock-data'

// auth

export interface AuthUser {
    id: number
    email: string
    is_active: boolean
    created_at: string
  }
  
  export interface RegisterData {
    email: string
    password: string
  }
  
  export interface LoginData {
    email: string
    password: string
  }
  
// jobs

export type JobStatus =
  | 'queued'
  | 'planning'
  | 'coding'
  | 'rendering'
  | 'fixing'
  | 'done'
  | 'failed'

export type Duration = 'short' | 'medium' | 'long'
export type Difficulty = 'beginner' | 'intermediate' | 'advanced'

export interface Job {
  id: string
  prompt: string
  status: JobStatus
  attempt: number
  videoUrl?: string
  thumbnailUrl?: string
  code?: string
  error?: string
  renderTimeSec?: number
  createdAt: string
}

export interface CreateJobInput {
  prompt: string
  duration: Duration
  difficulty: Difficulty
  /** Skip the cache and render a fresh video (used by "Regenerate" / "Try again"). */
  force?: boolean
}

export interface CreateJobResult {
  jobId: string
  cached: boolean
}

export interface FeedbackInput {
  rating: 'up' | 'down'
  reasons?: string[]
  comment?: string
}

export const TERMINAL_STATUSES: JobStatus[] = ['done', 'failed']

export function isTerminal(status: JobStatus) {
  return TERMINAL_STATUSES.includes(status)
}

const API_URL = process.env.NEXT_PUBLIC_API_URL?.replace(/\/$/, '')

export class ApiError extends Error {
  constructor(
    message: string,
    public status: number,
  ) {
    super(message)
    this.name = 'ApiError'
  }
}

// backend conn

async function request<T>(path: string, init?: RequestInit): Promise<T> {
    if (!API_URL) {
      throw new ApiError('Backend API URL is not configured', 500)
    }
  
    const res = await fetch(`${API_URL}${path}`, {
      ...init,
      credentials: 'include',
      headers: {
        'Content-Type': 'application/json',
        ...init?.headers,
      },
    })
  
    if (!res.ok) {
      const text = await res.text().catch(() => '')
      throw new ApiError(text || res.statusText, res.status)
    }
  
    if (res.status === 204) return undefined as T
  
    return (await res.json()) as T
  }
  

// register, login

export const authApi = {
    async register(data: RegisterData): Promise<AuthUser> {
      return request<AuthUser>('/auth/register', {
        method: 'POST',
        body: JSON.stringify(data),
      })
    },
  
    async login(data: LoginData): Promise<AuthUser> {
      return request<AuthUser>('/auth/login', {
        method: 'POST',
        body: JSON.stringify(data),
      })
    },
  
    async getMe(): Promise<AuthUser> {
      return request<AuthUser>('/auth/me', {
        method: 'GET',
      })
    },
  
    async logout(): Promise<void> {
      await request<void>('/auth/logout', {
        method: 'POST',
      })
    },
  }
  

export async function createJob(input: CreateJobInput): Promise<CreateJobResult> {
  if (API_URL) return request('/jobs', { method: 'POST', body: JSON.stringify(input) })
  return mock.createJob(input)
}

export async function getJob(jobId: string): Promise<Job> {
  if (API_URL) return request(`/jobs/${encodeURIComponent(jobId)}`)
  return mock.getJob(jobId)
}

export async function listJobs(): Promise<Job[]> {
  if (API_URL) return request('/jobs')
  return mock.listJobs()
}

export async function cancelJob(jobId: string): Promise<void> {
  if (API_URL) return request(`/jobs/${encodeURIComponent(jobId)}/cancel`, { method: 'POST' })
  return mock.cancelJob(jobId)
}

export async function sendFeedback(jobId: string, feedback: FeedbackInput): Promise<void> {
  if (API_URL)
    return request(`/jobs/${encodeURIComponent(jobId)}/feedback`, {
      method: 'POST',
      body: JSON.stringify(feedback),
    })
  return mock.sendFeedback(jobId, feedback)
}

/* ------------------------------------------------------------------ */
/* Mock backend — used when NEXT_PUBLIC_API_URL is not set.            */
/* ------------------------------------------------------------------ */

interface MockTimeline {
  startedAt: number
  /** Cumulative ms offsets at which each status begins. */
  phases: { status: JobStatus; at: number }[]
  outcome: 'done' | 'failed'
  cancelledAt?: number
}

interface MockRecord {
  job: Job
  timeline?: MockTimeline
  duration: Duration
}

const wait = (ms: number) => new Promise((r) => setTimeout(r, ms))
const jitter = (base: number, spread = 0.35) =>
  Math.round(base * (1 - spread / 2 + Math.random() * spread))

const normalize = (prompt: string) => prompt.trim().toLowerCase().replace(/\s+/g, ' ')

function buildTimeline(prompt: string): MockTimeline {
  const willFix = Math.random() < 0.4
  const forceFail = /\b(fail|impossible)\b/i.test(prompt)
  const willFail = forceFail || Math.random() < 0.08

  const steps: [JobStatus, number][] = [
    ['queued', jitter(1800)],
    ['planning', jitter(4000)],
    ['coding', jitter(4500)],
    ['rendering', jitter(6000)],
  ]
  if (willFix || willFail) steps.push(['fixing', jitter(4500)])

  let at = 0
  const phases = steps.map(([status, length]) => {
    const phase = { status, at }
    at += length
    return phase
  })
  const outcome = willFail ? 'failed' : 'done'
  phases.push({ status: outcome, at })

  return { startedAt: Date.now(), phases, outcome }
}

function resolveTimeline(record: MockRecord): Job {
  const { job, timeline } = record
  if (!timeline || isTerminal(job.status)) return job

  if (timeline.cancelledAt) {
    record.job = { ...job, status: 'failed', error: 'This job was cancelled.' }
    return record.job
  }

  const elapsed = Date.now() - timeline.startedAt
  const current = [...timeline.phases].reverse().find((p) => elapsed >= p.at)!
  const reachedFixing = timeline.phases.some((p) => p.status === 'fixing' && elapsed >= p.at)
  const attempt = reachedFixing ? 2 : 1

  if (current.status === 'done') {
    record.job = {
      ...job,
      status: 'done',
      attempt,
      videoUrl: SAMPLE_VIDEO_URL,
      thumbnailUrl: pickThumbnail(job.prompt),
      code: buildMockCode(job.prompt),
      renderTimeSec: Math.round(current.at / 1000),
    }
  } else if (current.status === 'failed') {
    record.job = {
      ...job,
      status: 'failed',
      attempt,
      code: buildMockCode(job.prompt),
      error:
        "We couldn't render this scene after a couple of attempts — Manim hit a layout error it couldn't fix automatically.",
    }
  } else {
    record.job = { ...job, status: current.status, attempt }
  }
  return record.job
}

const mock = (() => {
  const store = new Map<string, MockRecord>(
    SEED_JOBS.map((job) => [job.id, { job, duration: 'medium' as Duration }]),
  )

  return {
    async createJob({ prompt, duration, force }: CreateJobInput): Promise<CreateJobResult> {
      await wait(jitter(500))
      const key = normalize(prompt)
      const existing = !force && [...store.values()].find(
        (r) => r.job.status === 'done' && normalize(r.job.prompt) === key && r.duration === duration,
      )
      if (existing) return { jobId: existing.job.id, cached: true }

      const id = crypto.randomUUID().slice(0, 8)
      store.set(id, {
        duration,
        job: {
          id,
          prompt: prompt.trim(),
          status: 'queued',
          attempt: 1,
          createdAt: new Date().toISOString(),
        },
        timeline: buildTimeline(prompt),
      })
      return { jobId: id, cached: false }
    },

    async getJob(jobId: string): Promise<Job> {
      await wait(jitter(250))
      const record = store.get(jobId)
      if (!record) throw new ApiError('Video not found', 404)
      return { ...resolveTimeline(record) }
    },

    async listJobs(): Promise<Job[]> {
      await wait(jitter(700))
      return [...store.values()]
        .map((r) => ({ ...resolveTimeline(r) }))
        .sort((a, b) => b.createdAt.localeCompare(a.createdAt))
    },

    async cancelJob(jobId: string): Promise<void> {
      await wait(jitter(300))
      const record = store.get(jobId)
      if (!record) throw new ApiError('Video not found', 404)
      if (record.timeline && !isTerminal(record.job.status)) {
        record.timeline.cancelledAt = Date.now()
      }
    },

    async sendFeedback(jobId: string, _feedback: FeedbackInput): Promise<void> {
      await wait(jitter(400))
      if (!store.has(jobId)) throw new ApiError('Video not found', 404)
    },
  }
})()
