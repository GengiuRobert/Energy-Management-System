"use client"

import type React from "react"
import { useState, useEffect } from "react"
import { deviceService, type Device } from "../../services/deviceService"
import { userService, type User } from "../../services/userService"
import { Plus, Edit2, Trash2, Search, AlertCircle } from "lucide-react"
import "../admin/AdminUsersPage.css"

const AdminDevicesPage: React.FC = () => {
  const [devices, setDevices] = useState<Device[]>([])
  const [users, setUsers] = useState<User[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState("")
  const [searchTerm, setSearchTerm] = useState("")
  const [showModal, setShowModal] = useState(false)
  const [editingDevice, setEditingDevice] = useState<Device | null>(null)
  const [formData, setFormData] = useState({
    name: "",
    max_consumption: 0,
    description: "",
    status: "active" as "active" | "inactive",
    user_id: undefined as number | undefined,
  })

  useEffect(() => {
    loadData()
  }, [])

  const loadData = async () => {
    try {
      setLoading(true)
      const [devicesData, usersData] = await Promise.all([deviceService.getAllDevices(), userService.getAllUsers()])
      setDevices(devicesData)
      setUsers(usersData.filter((u) => u.role === "client"))
      setError("")
    } catch (err: any) {
      setError(err.response?.data?.detail || "Failed to load data")
    } finally {
      setLoading(false)
    }
  }

  const handleCreate = async () => {
    try {
      const newDevice = await deviceService.createDevice(formData)
      setDevices([...devices, newDevice])
      setShowModal(false)
      resetForm()
    } catch (err: any) {
      setError(err.response?.data?.detail || "Failed to create device")
    }
  }

  const handleUpdate = async () => {
    if (!editingDevice) return
    try {
      const updated = await deviceService.updateDevice(editingDevice.id, formData)
      setDevices(devices.map((d) => (d.id === updated.id ? updated : d)))
      setShowModal(false)
      setEditingDevice(null)
      resetForm()
    } catch (err: any) {
      setError(err.response?.data?.detail || "Failed to update device")
    }
  }

  const handleDelete = async (id: number) => {
    if (!window.confirm("Are you sure you want to delete this device?")) return
    try {
      await deviceService.deleteDevice(id)
      setDevices(devices.filter((d) => d.id !== id))
    } catch (err: any) {
      setError(err.response?.data?.detail || "Failed to delete device")
    }
  }

  const resetForm = () => {
    setFormData({
      name: "",
      max_consumption: 0,
      description: "",
      status: "active",
      user_id: 0,
    })
  }

  const openCreateModal = () => {
    setEditingDevice(null)
    resetForm()
    setShowModal(true)
  }

  const openEditModal = (device: Device) => {
    setEditingDevice(device)
    setFormData({
      name: device.name,
      max_consumption: device.max_consumption,
      description: device.description || "",
      status: device.status,
      user_id: device.user_id,
    })
    setShowModal(true)
  }

  const getUserName = (userId?: number) => {
    if (!userId) return "Unassigned"
    const user = users.find((u) => u.id === userId)
    return user ? user.name : "Unknown"
  }

  const filteredDevices = devices.filter((d) => d.name.toLowerCase().includes(searchTerm.toLowerCase()))

  return (
    <div className="admin-page">
      <div className="page-header">
        <div>
          <h1>Devices Management</h1>
          <p>Manage energy monitoring devices</p>
        </div>
        <button onClick={openCreateModal} className="btn-primary">
          <Plus size={18} />
          <span>Add Device</span>
        </button>
      </div>

      {error && (
        <div className="error-banner">
          <AlertCircle size={16} />
          <span>{error}</span>
        </div>
      )}

      <div className="search-bar">
        <Search size={18} />
        <input
          type="text"
          placeholder="Search devices..."
          value={searchTerm}
          onChange={(e) => setSearchTerm(e.target.value)}
        />
      </div>

      {loading ? (
        <div className="loading">Loading devices...</div>
      ) : (
        <div className="table-container">
          <table className="data-table">
            <thead>
              <tr>
                <th>ID</th>
                <th>Name</th>
                <th>Max Consumption (kW)</th>
                <th>Status</th>
                <th>Assigned To</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {filteredDevices.map((device) => (
                <tr key={device.id}>
                  <td>{device.id}</td>
                  <td>{device.name}</td>
                  <td>{device.max_consumption}</td>
                  <td>
                    <span className={`badge badge-${device.status}`}>{device.status}</span>
                  </td>
                  <td>{getUserName(device.user_id)}</td>
                  <td>
                    <div className="action-buttons">
                      <button onClick={() => openEditModal(device)} className="btn-icon">
                        <Edit2 size={16} />
                      </button>
                      <button onClick={() => handleDelete(device.id)} className="btn-icon btn-danger">
                        <Trash2 size={16} />
                      </button>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {showModal && (
        <div className="modal-overlay" onClick={() => setShowModal(false)}>
          <div className="modal" onClick={(e) => e.stopPropagation()}>
            <h2>{editingDevice ? "Edit Device" : "Create Device"}</h2>
            <div className="form-group">
              <label>Name</label>
              <input
                type="text"
                value={formData.name}
                onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                placeholder="Enter device name"
              />
            </div>
            <div className="form-group">
              <label>Max Consumption (kW)</label>
              <input
                type="number"
                value={formData.max_consumption}
                onChange={(e) => setFormData({ ...formData, max_consumption: Number.parseFloat(e.target.value) })}
                placeholder="Enter max consumption"
                step="0.1"
              />
            </div>
            <div className="form-group">
              <label>Description</label>
              <textarea
                value={formData.description}
                onChange={(e) => setFormData({ ...formData, description: e.target.value })}
                placeholder="Enter description (optional)"
              />
            </div>
            <div className="form-group">
              <label>Status</label>
              <select
                value={formData.status}
                onChange={(e) => setFormData({ ...formData, status: e.target.value as "active" | "inactive" })}
              >
                <option value="active">Active</option>
                <option value="inactive">Inactive</option>
              </select>
            </div>
            <div className="form-group">
              <label>Assign to User</label>
              <select
                value={formData.user_id || ""}
                onChange={(e) =>
                  setFormData({ ...formData, user_id: e.target.value ? Number.parseInt(e.target.value) : 0 })
                }
              >
                <option value="">Unassigned</option>
                {users.map((user) => (
                  <option key={user.id} value={user.id}>
                    {user.name}
                  </option>
                ))}
              </select>
            </div>
            <div className="modal-actions">
              <button onClick={() => setShowModal(false)} className="btn-secondary">
                Cancel
              </button>
              <button onClick={editingDevice ? handleUpdate : handleCreate} className="btn-primary">
                {editingDevice ? "Update" : "Create"}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}

export default AdminDevicesPage
