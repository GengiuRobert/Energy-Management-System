import api from "./api"

export interface LoginRequest {
  username: string
  password: string
}

export interface RegisterRequest {
  username: string
  password: string
  role: string
}

export interface AuthResponse {
  access_token: string
  token_type: string
}

class AuthService {
  async login(credentials: LoginRequest): Promise<AuthResponse> {
    const response = await api.post<AuthResponse>("/auth/login", credentials)
    return response.data
  }

  async register(data: RegisterRequest): Promise<AuthResponse> {
    const response = await api.post<AuthResponse>("/auth/register", data)
    return response.data
  }

  async deleteAccount(userId: number, token:string): Promise<void> {
    const response = await api.delete(`auth/users/${userId}`,{
      headers : {
        Authorization : `Bearer ${token}`
      }
    })
  }
}

export const authService = new AuthService()
