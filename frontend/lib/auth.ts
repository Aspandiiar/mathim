const API_URL = process.env.NEXT_PUBLIC_API_URL?.replace(/\/$/, '')

export interface AuthUser {
  id: number
  email: string
  is_active: boolean
  created_at: string
}

export interface AuthCredentials {
  email: string
  password: string
}

export class AuthError extends Error {
  constructor(
    message: string,
    public status: number,
  ) {
    super(message)
    this.name = 'AuthError'
  }
}

async function authRequest<T>(
  path: string,
  options?: RequestInit,
): Promise<T> {
  if (!API_URL) {
    throw new AuthError('Backend API URL is not configured', 500)
  }

  const response = await fetch(`${API_URL}${path}`, {
    ...options,
    credentials: 'include',
    headers: {
      'Content-Type': 'application/json',
      ...options?.headers,
    },
  })

  if (!response.ok) {
    const errorText = await response.text().catch(() => '')
    throw new AuthError(
      errorText || response.statusText,
      response.status,
    )
  }

  if (response.status === 204) {
    return undefined as T
  }

  return response.json() as Promise<T>
}

// Register a new user
export async function registerUser(
  credentials: AuthCredentials,
): Promise<AuthUser> {
  return authRequest<AuthUser>('/auth/register', {
    method: 'POST',
    body: JSON.stringify(credentials),
  })
}

// Log in and receive an HttpOnly cookie
export async function loginUser(
  credentials: AuthCredentials,
): Promise<AuthUser> {
  return authRequest<AuthUser>('/auth/login', {
    method: 'POST',
    body: JSON.stringify(credentials),
  })
}

// Get the currently authenticated user
export async function getCurrentUser(): Promise<AuthUser> {
  return authRequest<AuthUser>('/auth/me', {
    method: 'GET',
  })
}

// Log out and clear the cookie
export async function logoutUser(): Promise<void> {
  await authRequest<unknown>('/auth/logout', {
    method: 'POST',
  })
}
