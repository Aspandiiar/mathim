import type { JobStatus } from '@/lib/api'

export const STATUS_LABELS: Record<JobStatus, string> = {
  queued: 'Queued',
  planning: 'Planning scene',
  coding: 'Writing code',
  rendering: 'Rendering',
  fixing: 'Fixing errors',
  uploading: 'Uploading video',
  done: 'Done',
  failed: 'Failed',
}

export function formatClock(totalSeconds: number) {
  const s = Math.max(0, Math.floor(totalSeconds))
  const m = Math.floor(s / 60)
  return `${m}:${String(s % 60).padStart(2, '0')}`
}

export function formatSeconds(totalSeconds: number) {
  const s = Math.round(totalSeconds)
  if (s < 60) return `${s}s`
  const m = Math.floor(s / 60)
  const rest = s % 60
  return rest ? `${m}m ${rest}s` : `${m}m`
}

const dateFormatter = new Intl.DateTimeFormat('en', {
  month: 'short',
  day: 'numeric',
  year: 'numeric',
})
const dateTimeFormatter = new Intl.DateTimeFormat('en', {
  month: 'short',
  day: 'numeric',
  year: 'numeric',
  hour: 'numeric',
  minute: '2-digit',
})

export const formatDate = (iso: string) => dateFormatter.format(new Date(iso))
export const formatDateTime = (iso: string) => dateTimeFormatter.format(new Date(iso))

export function shareUrl(jobId: string) {
  return `${window.location.origin}/v/${jobId}`
}
