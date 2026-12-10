'use client'

import { useMemo, useState } from 'react'
import Link from 'next/link'
import Image from 'next/image'
import { FilmIcon, SearchIcon, SearchXIcon, SparklesIcon, TriangleAlertIcon } from 'lucide-react'
import { isTerminal, type Job } from '@/lib/api'
import { formatDate, STATUS_LABELS } from '@/lib/format'
import { useJobs } from '@/hooks/use-jobs'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Empty, EmptyContent, EmptyDescription, EmptyHeader, EmptyMedia, EmptyTitle } from '@/components/ui/empty'
import { Input } from '@/components/ui/input'
import { Skeleton } from '@/components/ui/skeleton'
import { Spinner } from '@/components/ui/spinner'
import { ToggleGroup, ToggleGroupItem } from '@/components/ui/toggle-group'

type Filter = 'all' | 'done' | 'failed'

export function LibraryGrid() {
  const { jobs, error, isLoading } = useJobs()
  const [query, setQuery] = useState('')
  const [filter, setFilter] = useState<Filter>('all')

  const visible = useMemo(() => {
    const q = query.trim().toLowerCase()
    return (jobs ?? []).filter(
      (job:any) =>
        (filter === 'all' || job.status === filter) &&
        (!q || job.prompt.toLowerCase().includes(q)),
    )
  }, [jobs, query, filter])

  return (
    <div className="flex flex-col gap-6">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div className="relative w-full sm:max-w-xs">
          <SearchIcon
            aria-hidden="true"
            className="pointer-events-none absolute top-1/2 left-2.5 size-4 -translate-y-1/2 text-muted-foreground"
          />
          <Input
            type="search"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Search your videos"
            aria-label="Search your videos"
            className="pl-8"
          />
        </div>
        <ToggleGroup
          aria-label="Filter by status"
          variant="outline"
          value={[filter]}
          onValueChange={(value) => value[0] && setFilter(value[0] as Filter)}
        >
          <ToggleGroupItem value="all">All</ToggleGroupItem>
          <ToggleGroupItem value="done">Done</ToggleGroupItem>
          <ToggleGroupItem value="failed">Failed</ToggleGroupItem>
        </ToggleGroup>
      </div>

      {isLoading ? (
        <GridSkeleton />
      ) : error ? (
        <Empty className="border">
          <EmptyHeader>
            <EmptyMedia variant="icon">
              <TriangleAlertIcon />
            </EmptyMedia>
            <EmptyTitle>Couldn&apos;t load your library</EmptyTitle>
            <EmptyDescription>{error.message}</EmptyDescription>
          </EmptyHeader>
        </Empty>
      ) : !jobs?.length ? (
        <Empty className="border border-dashed">
          <EmptyHeader>
            <EmptyMedia variant="icon">
              <FilmIcon />
            </EmptyMedia>
            <EmptyTitle>No videos yet</EmptyTitle>
            <EmptyDescription>Your generated explainers will show up here.</EmptyDescription>
          </EmptyHeader>
          <EmptyContent>
            <Button nativeButton={false} render={<Link href="/" />}>
              <SparklesIcon data-icon="inline-start" />
              Generate your first video
            </Button>
          </EmptyContent>
        </Empty>
      ) : !visible.length ? (
        <Empty className="border border-dashed">
          <EmptyHeader>
            <EmptyMedia variant="icon">
              <SearchXIcon />
            </EmptyMedia>
            <EmptyTitle>No matches</EmptyTitle>
            <EmptyDescription>Try a different search or filter.</EmptyDescription>
          </EmptyHeader>
          <EmptyContent>
            <Button
              variant="outline"
              onClick={() => {
                setQuery('')
                setFilter('all')
              }}
            >
              Clear filters
            </Button>
          </EmptyContent>
        </Empty>
      ) : (
        <ul className="grid grid-cols-1 gap-5 sm:grid-cols-2 lg:grid-cols-3">
          {visible.map((job:any) => (
            <li key={job.id}>
              <LibraryItem job={job} />
            </li>
          ))}
        </ul>
      )}
    </div>
  )
}

function StatusBadge({ job }: { job: Job }) {
  if (job.status === 'done') return <Badge variant="secondary">Done</Badge>
  if (job.status === 'failed') return <Badge variant="destructive">Failed</Badge>
  return (
    <Badge variant="outline">
      <Spinner data-icon="inline-start" />
      {STATUS_LABELS[job.status]}
    </Badge>
  )
}

function LibraryItem({ job }: { job: Job }) {
  return (
    <Link
      href={`/v/${job.id}`}
      className="group flex flex-col gap-3 rounded-xl outline-none focus-visible:ring-3 focus-visible:ring-ring/50"
    >
      <div className="relative aspect-video overflow-hidden rounded-xl border bg-muted">
        {job.thumbnailUrl ? (
          <Image
            src={job.thumbnailUrl}
            alt=""
            fill
            sizes="(min-width: 1024px) 33vw, (min-width: 640px) 50vw, 100vw"
            className="object-cover transition-transform duration-500 group-hover:scale-[1.03]"
          />
        ) : (
          <div className="flex size-full items-center justify-center text-muted-foreground">
            {isTerminal(job.status) ? <FilmIcon className="size-6" aria-hidden="true" /> : <Spinner />}
          </div>
        )}
        <div className="absolute top-2 left-2">
          <StatusBadge job={job} />
        </div>
      </div>
      <div className="flex flex-col gap-1 px-0.5">
        <h2 className="line-clamp-2 font-medium text-pretty group-hover:text-primary">{job.prompt}</h2>
        <p className="text-sm text-muted-foreground">
          <time dateTime={job.createdAt}>{formatDate(job.createdAt)}</time>
        </p>
      </div>
    </Link>
  )
}

function GridSkeleton() {
  return (
    <ul aria-label="Loading videos" className="grid grid-cols-1 gap-5 sm:grid-cols-2 lg:grid-cols-3">
      {Array.from({ length: 6 }, (_, i) => (
        <li key={i} className="flex flex-col gap-3">
          <Skeleton className="aspect-video w-full rounded-xl" />
          <Skeleton className="h-5 w-3/4" />
          <Skeleton className="h-4 w-24" />
        </li>
      ))}
    </ul>
  )
}