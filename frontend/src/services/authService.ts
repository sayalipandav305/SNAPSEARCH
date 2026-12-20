import api from './api'
import type {
  User,
  TokenResponse,
  GoogleAuthResponse,
  RegisterRequest,
  LoginRequest,
  GoogleAuthRequest,
} from '../types/auth'

export const authService = {
  async register(data: RegisterRequest): Promise<User> {
    const response = await api.post<User>('/auth/register', data)
    return response.data
  },

  async login(data: LoginRequest): Promise<TokenResponse> {
    const response = await api.post<TokenResponse>('/auth/login', data)
    return response.data
  },

  async googleLogin(data: GoogleAuthRequest): Promise<GoogleAuthResponse> {
    const response = await api.post<GoogleAuthResponse>(
      '/auth/google',
      data,
    )
    return response.data
  },

  async getCurrentUser(): Promise<User> {
    const response = await api.get<User>('/auth/me')
    return response.data
  },
}