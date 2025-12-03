"use client"

import type React from "react"
import { Outlet } from "react-router-dom"
import { useAuth } from "../context/AuthContext"
import { LogOut, Zap } from "lucide-react"
import ChatWidget from "../components/ChatWidget"
import "./ClientLayout.css"
import NotificationBell from "../components/NotificationBell"

const ClientLayout: React.FC = () => {
  const { user, logout } = useAuth()

  return (
    <div className="client-layout">
      <header className="client-header">
        <div className="header-left">
          <div className="logo">
            <Zap size={24} />
          </div>
          <h1>Energy Management System</h1>
        </div>

        <div className="header-right">
          <NotificationBell userId={user?.id} />
          <div className="user-info">
            <div className="user-avatar">{user?.username.charAt(0).toUpperCase()}</div>
            <div className="user-details">
              <p className="user-name">{user?.username}</p>
              <p className="user-role">Client</p>
            </div>
          </div>
          <button onClick={logout} className="logout-button">
            <LogOut size={18} />
            <span>Logout</span>
          </button>
        </div>
      </header>

      <main className="client-main">
        <Outlet />
      </main>

      {user && <ChatWidget userId={user.id} role={user.role} />}
    </div>
  )
}

export default ClientLayout
