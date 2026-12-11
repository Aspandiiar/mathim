'use client'

import useSWR from 'swr'
import { listJobs, isTerminal, type Job } from '@/lib/api'

import { useAuth } from '@/components/auth/auth-provider'

export function useJobs() {
  const { user } = useAuth()
  const { data, error, isLoading, mutate } = useSWR<Job[]>(user ? ['jobs', user.id] : null, listJobs, {
    refreshInterval: (latest) => (latest?.some((j) => !isTerminal(j.status)) ? 4000 : 0),
  })
  return { jobs: data, error: error as Error | undefined, isLoading, mutate }
}
