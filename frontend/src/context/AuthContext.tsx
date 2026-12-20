
import {
  useCallback,
  useEffect,
  useState,
  type ReactNode,
} from 'react'

import { authService } from '../services/authService'
import type { User } from '../types/auth'
import { AuthContext } from './AuthContextDefinition'

const TOKEN_KEY = 'snapsearch_access_token'

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null)
  const [isLoading, setIsLoading] = useState(true)

  const logout = useCallback(() => {
    sessionStorage.removeItem(TOKEN_KEY)
    setUser(null)
  }, [])

  useEffect(() => {
    const restoreSession = async () => {
      const token = sessionStorage.getItem(TOKEN_KEY)

      if (!token) {
        setIsLoading(false)
        return
      }

      try {
        const currentUser = await authService.getCurrentUser()
        setUser(currentUser)
      } catch {
        sessionStorage.removeItem(TOKEN_KEY)
        setUser(null)
      } finally {
        setIsLoading(false)
      }
    }

    void restoreSession()
  }, [])

  const login = async (email: string, password: string) => {
    const response = await authService.login({ email, password })
    sessionStorage.setItem(TOKEN_KEY, response.access_token)

    try {
      const currentUser = await authService.getCurrentUser()
      setUser(currentUser)
    } catch (error) {
      logout()
      throw error
    }
  }

  const register = async (email: string, password: string) => {
    return authService.register({ email, password })
  }

  const googleLogin = async (idToken: string) => {
    const response = await authService.googleLogin({ id_token: idToken })
    sessionStorage.setItem(TOKEN_KEY, response.access_token)

    try {
      const currentUser = await authService.getCurrentUser()
      setUser(currentUser)
    } catch (error) {
      logout()
      throw error
    }
  }

  return (
    <AuthContext.Provider
      value={{
        user,
        isAuthenticated: Boolean(user),
        isLoading,
        login,
        register,
        googleLogin,
        logout,
      }}
    >
      {children}
    </AuthContext.Provider>
  )
}
