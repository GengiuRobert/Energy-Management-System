import api from "./api"

export interface User {
  id: number
  name: string
  role: "admin" | "client"
}

export interface CreateUserRequest {
  name: string
  role: "admin" | "client"
}

export interface UpdateUserRequest {
  name?: string
  role?: "admin" | "client"
}

class UserService {
  async getAllUsers(): Promise<User[]> {
    const response = await api.get<User[]>("/users/all")
    return response.data
  }

  async getUserById(id: number): Promise<User> {
    const response = await api.get<User>(`/users/${id}`)
    return response.data
  }

  async createUser(data: CreateUserRequest): Promise<User> {
    const response = await api.post<User>("/users/", data)
    return response.data
  }

  async updateUser(id: number, data: UpdateUserRequest): Promise<User> {
    const response = await api.put<User>(`/users/${id}`, data)
    return response.data
  }

  async deleteUser(id: number): Promise<void> {
    await api.delete(`/users/${id}`)
  }
}

export const userService = new UserService()
