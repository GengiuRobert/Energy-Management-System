import api from "./api";

export interface HourlyData {
  hour: number
  consumption: number
}

class MonitoringService {
 
  async getConsumption(deviceId: number, date: string): Promise<HourlyData[]> {
    const response = await api.get<HourlyData[]>(`/monitoring/by-device/${deviceId}`, {
      params: { date_str: date }
    })
    return response.data
  }
}

export const monitoringService = new MonitoringService()