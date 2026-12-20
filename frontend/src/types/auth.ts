export interface User {
  id: string
  email: string
  is_active: boolean
}

export interface TokenResponse {
  access_token: string
  token_type: string
}

export interface GoogleAuthResponse extends TokenResponse {
  is_new_user: boolean
  email: string
}

export interface RegisterRequest {
  email: string
  password: string
}

export interface LoginRequest {
  email: string
  password: string
}

export interface GoogleAuthRequest {
  id_token: string
}