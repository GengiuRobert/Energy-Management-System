"use client"

import type React from "react"
import { Outlet, NavLink } from "react-router-dom"
import { useAuth } from "../context/AuthContext"
import { Users, Cpu, LogOut, Zap } from "lucide-react"
import ChatWidget from "../components/ChatWidget"
import "./AdminLayout.css"

const AdminLayout: React.FC = () => {
  const { user, logout } = useAuth()

  return (
    <div className="admin-layout">
      <aside className="sidebar">
        <div className="sidebar-header">
          <div className="logo">
            <Zap size={24} />
          </div>
          <h2>EMS Admin</h2>
        </div>

        <nav className="sidebar-nav">
          <NavLink to="/admin/users" className={({ isActive }) => (isActive ? "nav-link active" : "nav-link")}>
            <Users size={20} />
            <span>Users</span>
          </NavLink>
          <NavLink to="/admin/devices" className={({ isActive }) => (isActive ? "nav-link active" : "nav-link")}>
            <Cpu size={20} />
            <span>Devices</span>
          </NavLink>
        </nav>

        <div className="sidebar-footer">
          <div className="user-info">
            <div className="user-avatar">{user?.username.charAt(0).toUpperCase()}</div>
            <div className="user-details">
              <p className="user-name">{user?.username}</p>
              <p className="user-role">Administrator</p>
            </div>
          </div>
          <button onClick={logout} className="logout-button">
            <LogOut size={18} />
          </button>
        </div>
      </aside>

      <main className="main-content">
        <Outlet />
      </main>

      {user && <ChatWidget userId={user.id} role={user.role} />}

    </div>
  )
}

export default AdminLayout
