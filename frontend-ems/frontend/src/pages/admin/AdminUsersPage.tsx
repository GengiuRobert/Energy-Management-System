"use client"

import type React from "react"
import { useState, useEffect, useContext } from "react"
import { userService, type User } from "../../services/userService"
import { authService } from "../../services/authService"
import { AuthContext } from "../../context/AuthContext"
import { Plus, Edit2, Trash2, Search, AlertCircle } from "lucide-react"
import "./AdminUsersPage.css"

const AdminUsersPage: React.FC = () => {
  const [users, setUsers] = useState<User[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState("")
  const [searchTerm, setSearchTerm] = useState("")
  const [showModal, setShowModal] = useState(false)
  const [editingUser, setEditingUser] = useState<User | null>(null)
  const [formData, setFormData] = useState({ name: "", role: "client" as "admin" | "client", password: "" })

  const token = useContext(AuthContext)?.token

  useEffect(() => {
    loadUsers()
  }, [])

  const loadUsers = async () => {
    try {
      setLoading(true)
      const data = await userService.getAllUsers()
      setUsers(data)
      setError("")
    } catch (err: any) {
      setError(err.response?.data?.detail || "Failed to load users")
    } finally {
      setLoading(false)
    }
  }

  const handleCreate = async () => {
    try {
      await authService.register({ username: formData.name, password: formData.password, role: formData.role })
      await loadUsers()
      setShowModal(false)
      setFormData({ name: "", role: "client", password: "" })
    } catch (err: any) {
      setError(err.response?.data?.detail || "Failed to create user")
    }
  }

  const handleUpdate = async () => {
    if (!editingUser) return
    try {
      const updated = await userService.updateUser(editingUser.id, { name: formData.name, role: formData.role })
      setUsers(users.map((u) => (u.id === updated.id ? updated : u)))
      setShowModal(false)
      setEditingUser(null)
      setFormData({ name: "", role: "client", password: "" })
    } catch (err: any) {
      setError(err.response?.data?.detail || "Failed to update user")
    }
  }

  const handleDelete = async (id: number) => {
    if (!token) {
      console.error("Admin token not available");
      setError("Authentication token is missing. Please log in again.")
      return;
    }

    if (!window.confirm("Are you sure you want to delete this user?")) return
    
    try {
      await authService.deleteAccount(id,token)
      setUsers(users.filter((u) => u.id !== id))
    } catch (err: any) {
      setError(err.response?.data?.detail || "Failed to delete user")
    }
  }

  const openCreateModal = () => {
    setEditingUser(null)
    setFormData({ name: "", role: "client", password: "" })
    setSearchTerm("")
    setShowModal(true)
  }

  const openEditModal = (user: User) => {
    setEditingUser(user)
    setFormData({ name: user.name, role: user.role, password: "" })
    setShowModal(true)
  }

  const filteredUsers = users.filter((u) => u.name.toLowerCase().includes(searchTerm.toLowerCase()))

  return (
    <div className="admin-page">
      <div className="page-header">
        <div>
          <h1>Users Management</h1>
          <p>Manage system users and their roles</p>
        </div>
        <button onClick={openCreateModal} className="btn-primary">
          <Plus size={18} />
          <span>Add User</span>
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
          placeholder="Search users..."
          value={searchTerm}
          onChange={(e) => setSearchTerm(e.target.value)}
          autoComplete="nope"
        />
      </div>

      {loading ? (
        <div className="loading">Loading users...</div>
      ) : (
        <div className="table-container">
          <table className="data-table">
            <thead>
              <tr>
                <th>ID</th>
                <th>Name</th>
                <th>Role</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {filteredUsers.map((user) => (
                <tr key={user.id}>
                  <td>{user.id}</td>
                  <td>{user.name}</td>
                  <td>
                    <span className={`badge badge-${user.role}`}>{user.role}</span>
                  </td>
                  <td>
                    <div className="action-buttons">
                      <button onClick={() => openEditModal(user)} className="btn-icon">
                        <Edit2 size={16} />
                      </button>
                      <button onClick={() => handleDelete(user.id)} className="btn-icon btn-danger">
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
        <div
          className="modal-overlay"
          onClick={() => {
            setShowModal(false)
            setSearchTerm("")
          }}
        >
          <div className="modal" onClick={(e) => e.stopPropagation()}>
            <h2>{editingUser ? "Edit User" : "Create User"}</h2>
            <div className="form-group">
              <label>Name</label>
              <input
                type="text"
                value={formData.name}
                onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                placeholder="Enter name"
                autoComplete="nope"
              />
            </div>
            {!editingUser && (
              <div className="form-group">
                <label>Password</label>
                <input
                  type="password"
                  value={formData.password}
                  onChange={(e) => setFormData({ ...formData, password: e.target.value })}
                  placeholder="Enter password"
                  autoComplete="nope"
                />
              </div>
            )}
            <div className="form-group">
              <label>Role</label>
              <select
                value={formData.role}
                onChange={(e) => setFormData({ ...formData, role: e.target.value as "admin" | "client" })}
              >
                <option value="client">Client</option>
                <option value="admin">Admin</option>
              </select>
            </div>
            <div className="modal-actions">
              <button
                onClick={() => {
                  setShowModal(false)
                  setSearchTerm("")
                }}
                className="btn-secondary"
              >
                Cancel
              </button>
              <button onClick={editingUser ? handleUpdate : handleCreate} className="btn-primary">
                {editingUser ? "Update" : "Create"}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}

export default AdminUsersPage
