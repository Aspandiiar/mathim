
'use client'

import { useState } from 'react'
import Link from 'next/link'
import { usePathname, useRouter } from 'next/navigation'
import { cn } from '@/lib/utils'
import { ThemeToggle } from '@/components/theme-toggle'
import { useAuth } from '@/components/auth/auth-provider'

const NAV = [
  { href: '/', label: 'Generate' },
  { href: '/library', label: 'Library' },
]

function Logo() {
  return (
    <svg viewBox="0 0 32 32" aria-hidden="true" className="size-7">
      <rect width="32" height="32" rx="8" className="fill-primary/15" />
      <path
        d="M6 22c3-9 6-12 10-6s7 3 10-6"
        fill="none"
        strokeWidth="2.25"
        strokeLinecap="round"
        className="stroke-primary"
      />
      <circle cx="16" cy="16" r="2.5" className="fill-amber" />
    </svg>
  )
}

export function SiteHeader() {
  const pathname = usePathname()
  const router = useRouter()
  const { user, isLoading, logout } = useAuth()

  const [isLoggingOut, setIsLoggingOut] = useState(false)
  const [logoutError, setLogoutError] = useState('')

  async function handleLogout() {
    setIsLoggingOut(true)
    setLogoutError('')

    try {
      await logout()
      router.push('/login')
    } catch {
      setLogoutError('Could not log out. Please try again.')
    } finally {
      setIsLoggingOut(false)
    }
  }

  return (
    <header className="sticky top-0 z-40 border-b border-border/60 bg-background/80 backdrop-blur-md">
      <div className="mx-auto flex h-14 w-full max-w-6xl items-center justify-between gap-4 px-4 sm:px-6">
        <Link
          href="/"
          className="flex items-center gap-2 rounded-md text-base font-semibold tracking-tight focus-visible:ring-3 focus-visible:ring-ring/50 focus-visible:outline-none"
        >
          <Logo />
          Mathim
        </Link>

        <div className="flex items-center gap-1">
          <nav aria-label="Main" className="flex items-center gap-1">
            {NAV.map((item) => {
              const active =
                item.href === '/'
                  ? pathname === '/'
                  : pathname.startsWith(item.href)

              return (
                <Link
                  key={item.href}
                  href={item.href}
                  aria-current={active ? 'page' : undefined}
                  className={cn(
                    'rounded-md px-3 py-1.5 text-sm text-muted-foreground transition-colors hover:text-foreground focus-visible:ring-3 focus-visible:ring-ring/50 focus-visible:outline-none',
                    active && 'bg-muted text-foreground',
                  )}
                >
                  {item.label}
                </Link>
              )
            })}
          </nav>

          {!isLoading && (
            <div className="ml-2 flex items-center gap-2">
              {user ? (
                <>
                  <span className="hidden max-w-40 truncate text-sm text-muted-foreground sm:block">
                    {user.email}
                  </span>

                  <button
                    type="button"
                    onClick={handleLogout}
                    disabled={isLoggingOut}
                    className="rounded-md px-3 py-1.5 text-sm font-medium text-muted-foreground transition-colors hover:bg-muted hover:text-foreground disabled:opacity-50"
                  >
                    {isLoggingOut ? 'Logging out...' : 'Logout'}
                  </button>
                </>
              ) : (
                <>
                  <Link
                    href="/login"
                    className="rounded-md px-3 py-1.5 text-sm text-muted-foreground transition-colors hover:text-foreground"
                  >
                    Sign in
                  </Link>

                  <Link
                    href="/register"
                    className="rounded-md bg-primary px-3 py-1.5 text-sm font-medium text-primary-foreground transition-opacity hover:opacity-90"
                  >
                    Get started
                  </Link>
                </>
              )}
            </div>
          )}

          <ThemeToggle />
        </div>
      </div>

      {logoutError && (
        <p role="alert" className="px-4 pb-2 text-right text-xs text-destructive">
          {logoutError}
        </p>
      )}
    </header>
  )
}
