'use client'

import useSWR from 'swr'
import { listJobs, isTerminal, type Job } from '@/lib/api'

export const JOBS_KEY = 'jobs'

export function useJobs() {
  const { data, error, isLoading, mutate } = useSWR<Job[]>(JOBS_KEY, listJobs, {
    refreshInterval: (latest:any) => (latest?.some((j:any) => !isTerminal(j.status)) ? 4000 : 0),
  })
  return { jobs: data, error: error as Error | undefined, isLoading, mutate }
}