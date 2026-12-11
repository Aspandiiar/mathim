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
  | 'uploading'
  | 'done'
  | 'failed'

export type Duration = 'short' | 'medium' | 'long'
export type Difficulty = 'beginner' | 'intermediate' | 'advanced'

export interface CreateJobInput {
  prompt: string
  duration: Duration
  difficulty: Difficulty
}

interface JobResponse extends CreateJobInput {
  id: string
  status: JobStatus
  attempt: number
  code: string | null
  error: string | null
  video_url: string | null
  created_at: string
  updated_at: string
}

export interface Job extends CreateJobInput {
  id: string
  status: JobStatus
  attempt: number
  code: string | null
  error: string | null
  videoUrl: string | null
  createdAt: string
  updatedAt: string
}

export const TERMINAL_STATUSES: JobStatus[] = ['done', 'failed']

export function isTerminal(status: JobStatus) {
  return TERMINAL_STATUSES.includes(status)
}

export const API_URL = process.env.NEXT_PUBLIC_API_URL?.replace(/\/$/, '') || '/api'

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
    const res = await fetch(`${API_URL}${path}`, {
      ...init,
      credentials: 'include',
      headers: {
        'Content-Type': 'application/json',
        ...init?.headers,
      },
    })
  
    if (!res.ok) {
      const payload = await res.json().catch(() => null)
      throw new ApiError(typeof payload?.detail === 'string' ? payload.detail : res.statusText, res.status)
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
  


function adaptJob({ created_at, updated_at, video_url, ...job }: JobResponse): Job {
  return {
    ...job,
    createdAt: created_at,
    updatedAt: updated_at,
    videoUrl: (video_url || job.status === 'done') ? `${API_URL}/jobs/${job.id}/video` : null,
  }
}

export async function createJob(input: CreateJobInput): Promise<Job> {
  return adaptJob(await request<JobResponse>('/jobs', {
    method: 'POST', body: JSON.stringify(input),
  }))
}

export async function getJob(id: string): Promise<Job> {
  return adaptJob(await request<JobResponse>(`/jobs/${encodeURIComponent(id)}`))
}

export async function listJobs(): Promise<Job[]> {
  return (await request<JobResponse[]>('/jobs')).map(adaptJob)
}
