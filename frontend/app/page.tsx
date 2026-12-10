
import { Suspense } from 'react'
import { GenerateView } from '@/components/generate/generate-view'
import { ProtectedRoute } from '@/components/auth/protected-route'

export default function HomePage() {
  return (
    <ProtectedRoute>
      <Suspense>
        <GenerateView />
      </Suspense>
    </ProtectedRoute>
  )
}
