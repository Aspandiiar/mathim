'use client'

import { useState, type FormEvent } from 'react'
import { useRouter } from 'next/navigation'
import { createJob, type Difficulty, type Duration } from '@/lib/api'
import { Button } from '@/components/ui/button'
import { HeroCurve } from "./hero-curve";

export function GenerateView() {
  const router = useRouter()
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const data = new FormData(event.currentTarget)
    setBusy(true)
    setError('')
    try {
      const job = await createJob({
        prompt: String(data.get('prompt')).trim(),
        difficulty: data.get('difficulty') as Difficulty,
        duration: data.get('duration') as Duration,
      })
      router.push(`/v/${job.id}`)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Could not create job')
      setBusy(false)
    }
  }

  return (
    <div className="flex flex-col gap-10 pt-10 sm:pt-16">
      <section aria-labelledby="hero-title" className="mx-auto flex w-full max-w-3xl flex-col gap-8">
        <div className="flex flex-col gap-4 text-center">
          <HeroCurve />
          <h1
            id="hero-title"
            className="text-4xl font-semibold tracking-tight text-balance sm:text-5xl md:text-6xl"
          >
            Any math concept, <span className="text-primary">animated.</span>
          </h1>
          <p className="mx-auto max-w-xl leading-relaxed text-pretty text-muted-foreground sm:text-lg">
            Describe a topic in plain words. Mathim plans the scene, writes the Manim code, and
            renders an explainer video for your library.
          </p>
        </div>
        <form onSubmit={submit} className="grid gap-4 rounded-xl border bg-card p-5">
          <label className="grid gap-2 font-medium">Math topic
            <textarea className="min-h-24 rounded-lg border bg-background p-3" name="prompt" required minLength={10} maxLength={2000} placeholder="Show how the slope of a parabola changes along its curve." />
          </label>
          <div className="flex flex-wrap items-end gap-4">
            <label className="grid gap-1 text-sm">Difficulty
              <select className="rounded-md border bg-background p-2" name="difficulty">
                <option value="beginner">Beginner</option><option value="intermediate">Intermediate</option><option value="advanced">Advanced</option>
              </select>
            </label>
            <label className="grid gap-1 text-sm">Target duration
              <select className="rounded-md border bg-background p-2" name="duration">
                <option value="short">15 seconds</option><option value="medium">30 seconds</option><option value="long">60 seconds</option>
              </select>
            </label>
            <Button type="submit" disabled={busy} className="sm:ml-auto">{busy ? 'Submitting…' : 'Generate video'}</Button>
          </div>
          {error && <p role="alert" className="text-destructive">{error}</p>}
        </form>
      </section>
    </div>
  );
}