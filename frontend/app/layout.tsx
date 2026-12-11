import { Analytics } from '@vercel/analytics/next'
import { Suspense } from 'react'
import type { Metadata, Viewport } from 'next'
import localFont from 'next/font/local'
import { ThemeProvider } from '@/components/theme-provider'
import { SiteHeader } from '@/components/site-header'
import { Toaster } from '@/components/ui/sonner'
import { TooltipProvider } from '@/components/ui/tooltip'
import './globals.css'


import { AuthProvider } from '@/components/auth/auth-provider'

const geistSans = localFont({ src: '../node_modules/next/dist/next-devtools/server/font/geist-latin.woff2', variable: '--font-geist-sans' })
const geistMono = localFont({ src: '../node_modules/next/dist/next-devtools/server/font/geist-mono-latin.woff2', variable: '--font-geist-mono' })

export const metadata: Metadata = {
  title: {
    default: 'Mathim — Any math concept, animated',
    template: '%s · Mathim',
  },
  description:
    'Describe a math topic and Mathim turns it into an animated explainer video, rendered with Manim.',

}

export const viewport: Viewport = {
  colorScheme: 'dark light',
  themeColor: [
    { media: '(prefers-color-scheme: light)', color: '#f8f9fb' },
    { media: '(prefers-color-scheme: dark)', color: '#0f1420' },
  ],
}

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode
}>) {
  
return (
  <html
    lang="en"
    suppressHydrationWarning
    className={`${geistSans.variable} ${geistMono.variable} bg-background`}
  >
    <body className="min-h-dvh font-sans antialiased">
      <AuthProvider>
        <ThemeProvider
          attribute="class"
          defaultTheme="dark"
          enableSystem={false}
          disableTransitionOnChange
        >
          <TooltipProvider>
            <a
              href="#main"
              className="sr-only rounded-md bg-primary px-3 py-2 text-primary-foreground focus:not-sr-only focus:fixed focus:top-3 focus:left-3 focus:z-50"
            >
              Skip to content
            </a>

            <Suspense fallback={<div className="h-14" />}><SiteHeader /></Suspense>

            <main
              id="main"
              className="mx-auto w-full max-w-6xl px-4 pb-24 sm:px-6"
            >
              {children}
            </main>

            <Toaster position="bottom-center" />
          </TooltipProvider>
        </ThemeProvider>
      </AuthProvider>

      {process.env.NODE_ENV === 'production' && <Analytics />}
    </body>
  </html>
)
}