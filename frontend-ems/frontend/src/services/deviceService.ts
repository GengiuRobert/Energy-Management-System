import api from "./api"

export interface Device {
  id: number
  name: string
  max_consumption: number
  description?: string
  status: "active" | "inactive"
  user_id?: number
}

export interface CreateDeviceRequest {
  name: string
  max_consumption: number
  description?: string
  status?: "active" | "inactive"
  user_id?: number
}

export interface UpdateDeviceRequest {
  name?: string
  max_consumption?: number
  description?: string
  status?: "active" | "inactive"
  user_id?: number
}

class DeviceService {
  async getAllDevices(): Promise<Device[]> {
    const response = await api.get<Device[]>("/devices/all")
    return response.data
  }

  async getMyDevices(): Promise<Device[]> {
    const response = await api.get<Device[]>("/devices/my-devices")
    return response.data
  }

  async getDeviceById(id: number): Promise<Device> {
    const response = await api.get<Device>(`/devices/${id}`)
    return response.data
  }

  async createDevice(data: CreateDeviceRequest): Promise<Device> {
    const response = await api.post<Device>("/devices/", data)
    return response.data
  }

  async updateDevice(id: number, data: UpdateDeviceRequest): Promise<Device> {
    const response = await api.put<Device>(`/devices/${id}`, data)
    return response.data
  }

  async deleteDevice(id: number): Promise<void> {
    await api.delete(`/devices/${id}`)
  }
}

export const deviceService = new DeviceService()
