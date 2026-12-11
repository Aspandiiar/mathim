'use client'

import { Suspense, useEffect } from 'react'
import Link from 'next/link'
import { useParams } from 'next/navigation'
import useSWR from 'swr'
import { ProtectedRoute } from '@/components/auth/protected-route'
import { useAuth } from '@/components/auth/auth-provider'
import { API_URL, getJob, isTerminal } from '@/lib/api'
import { STATUS_LABELS } from '@/lib/format'

function JobDetail() {
  const { id } = useParams<{ id: string }>()
  const { user } = useAuth()
  const { data: job, error, mutate } = useSWR(['job', user?.id, id], () => getJob(id), {
    refreshInterval: (latest) => latest && !isTerminal(latest.status) ? 5000 : 0,
  })
  const active = !!job && !isTerminal(job.status)
  useEffect(() => {
    if (!active) return
    const events = new EventSource(`${API_URL}/jobs/${encodeURIComponent(id)}/events`, { withCredentials: true })
    events.addEventListener('status', () => { void mutate() })
    return () => events.close()
  }, [active, id, mutate])

  if (error) return <p className="py-12" role="alert">{error.message}</p>
  if (!job) return <p className="py-12" role="status">Loading animation…</p>

  return (
    <section className="mx-auto grid max-w-3xl gap-5 pt-10">
      <Link href="/library" className="text-sm text-muted-foreground">← Library</Link>
      <h1 className="text-3xl font-semibold">{job.prompt}</h1>
      <p role="status">{STATUS_LABELS[job.status]} · {job.difficulty} · {job.duration}{job.attempt > 0 && ` · Attempt ${job.attempt + 1}`}</p>
      {job.status === 'done' && job.videoUrl && <video className="aspect-video w-full rounded-xl border bg-black" controls playsInline preload="metadata" src={job.videoUrl} />}
      {job.error && <pre role="alert" className="whitespace-pre-wrap break-words rounded-lg border p-4 text-destructive">{job.error}</pre>}
      {job.code && <details className="rounded-lg border p-4">
        <summary className="cursor-pointer font-medium">Generated Python code</summary>
        <pre className="mt-4 max-h-96 overflow-auto text-sm"><code>{job.code}</code></pre>
      </details>}
    </section>
  )
}

export default function JobPage() {
  return <ProtectedRoute><Suspense><JobDetail /></Suspense></ProtectedRoute>
}
