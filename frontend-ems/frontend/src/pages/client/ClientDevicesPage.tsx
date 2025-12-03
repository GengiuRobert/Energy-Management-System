"use client"

import type React from "react"
import { useState, useEffect } from "react"
import { deviceService, type Device } from "../../services/deviceService"
import { Cpu, Activity, AlertCircle } from "lucide-react"
import { Link } from "react-router-dom"
import "./ClientDevicesPage.css"

const ClientDevicesPage: React.FC = () => {
  const [devices, setDevices] = useState<Device[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState("")

  useEffect(() => {
    loadDevices()
  }, [])

  const loadDevices = async () => {
    try {
      setLoading(true)
      const data = await deviceService.getMyDevices()
      setDevices(data)
      setError("")
    } catch (err: any) {
      setError(err.response?.data?.detail || "Failed to load devices")
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="client-page">
      <div className="page-header">
        <div>
          <h1>My Devices</h1>
          <p>View your assigned energy monitoring devices</p>
        </div>
      </div>

      {error && (
        <div className="error-banner">
          <AlertCircle size={16} />
          <span>{error}</span>
        </div>
      )}

      {loading ? (
        <div className="loading">Loading your devices...</div>
      ) : devices.length === 0 ? (
        <div className="empty-state">
          <Cpu size={48} />
          <h3>No Devices Assigned</h3>
          <p>You don't have any devices assigned to your account yet.</p>
        </div>
      ) : (
        <div className="devices-grid">
          {devices.map((device) => (
            <Link
              key={device.id}
              to={`/client/devices/${device.id}`}
              className="device-card-link"
              state={{ deviceName: device.name }}
            >
              <div className="device-card"> 
                <div className="device-header">
                  <div className="device-icon">
                    <Cpu size={24} />
                  </div>
                  <span className={`badge badge-${device.status}`}>{device.status}</span>
                </div>
                <h3>{device.name}</h3>
                {device.description && <p className="device-description">{device.description}</p>}
                <div className="device-stats">
                  <div className="stat">
                    <Activity size={16} />
                    <div>
                      <span className="stat-label">Max Consumption</span>
                      <span className="stat-value">{device.max_consumption} kW</span>
                    </div>
                  </div>
                </div>
              </div>
            </Link>
          ))}
        </div>
      )}
    </div>
  )
}

export default ClientDevicesPage
