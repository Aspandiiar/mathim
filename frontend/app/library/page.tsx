import type { Metadata } from 'next'
import { LibraryGrid } from '@/components/library/library-grid'
import { ProtectedRoute } from '@/components/auth/protected-route'

export const metadata: Metadata = {
  title: 'Library',
  description: 'Your previously generated math explainer videos.',
}

export default function LibraryPage() {
  return (
    <ProtectedRoute>
      <div className="flex flex-col gap-8 pt-10">
        <header className="flex flex-col gap-2">
          <h1 className="text-3xl font-semibold tracking-tight">Library</h1>
          <p className="text-muted-foreground">
            Every explainer you&apos;ve generated, in one place.
          </p>
        </header>
        <LibraryGrid />
      </div>
    </ProtectedRoute>
  )
}
