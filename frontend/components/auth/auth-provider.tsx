'use client'

import {
  createContext,
  useContext,
  useEffect,
  useState,
  type ReactNode,
} from 'react'

import { authApi, type AuthUser, type LoginData, type RegisterData } from '@/lib/api'

interface AuthContextType {
  user: AuthUser | null
  isLoading: boolean
  login: (data: LoginData) => Promise<void>
  register: (data: RegisterData) => Promise<void>
  logout: () => Promise<void>
}

const AuthContext = createContext<AuthContextType | undefined>(undefined)

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<AuthUser | null>(null)
  const [isLoading, setIsLoading] = useState(true)

  useEffect(() => {
    let cancelled = false

    
    async function checkAuth() {
        console.log('[Auth] Checking session...')
    
        try {
        const currentUser = await authApi.getMe()
    
        console.log('[Auth] User received:', currentUser)
    
        if (!cancelled) {
            setUser(currentUser)
        }
        } catch (error) {
        console.error('[Auth] Session check failed:', error)
    
        if (!cancelled) {
            setUser(null)
        }
        } finally {
        console.log('[Auth] Check finished. Cancelled:', cancelled)
    
        if (!cancelled) {
            setIsLoading(false)
        }
        }
    }
  

    checkAuth()

    return () => {
      cancelled = true
    }
  }, [])

  async function login(data: LoginData) {
    const loggedInUser = await authApi.login(data)
    setUser(loggedInUser)
  }

  async function register(data: RegisterData) {
    await authApi.register(data)
  }

  async function logout() {
    await authApi.logout()
    setUser(null)
  }

  return (
    <AuthContext.Provider
      value={{ user, isLoading, login, register, logout }}
    >
      {children}
    </AuthContext.Provider>
  )
}

export function useAuth() {
  const context = useContext(AuthContext)

  if (!context) {
    throw new Error('useAuth must be used inside AuthProvider')
  }

  return context
}
