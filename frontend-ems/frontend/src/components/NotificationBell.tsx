import React, { useState, useEffect, useRef } from "react"
import { Bell, X } from "lucide-react"
import "./NotificationBell.css"

interface Notification {
  id: number
  type: string
  device_id: number
  device_name: string
  consumption: number
  limit: number
  timestamp: string
  message: string
  isRead: boolean
}

interface NotificationBellProps {
  userId: number | undefined
}

const NotificationBell: React.FC<NotificationBellProps> = ({ userId }) => {
  const [notifications, setNotifications] = useState<Notification[]>([])
  const [isOpen, setIsOpen] = useState(false)
  const [isConnected, setIsConnected] = useState(false)
  const ws = useRef<WebSocket | null>(null)

  const unreadCount = notifications.filter(n => !n.isRead).length

  useEffect(() => {
    if (!userId) return

    const socketUrl = `ws://localhost/communication/ws/${userId}?role=client`
    console.log(`NotificationBell connecting to: ${socketUrl}`)
    
    const socket = new WebSocket(socketUrl)

    socket.onopen = () => {
      console.log("NotificationBell: Connected to WebSocket")
      setIsConnected(true)
    }

    socket.onmessage = (event) => {
      const data = event.data
      
      try {
        const messageObject = JSON.parse(data)
        
        if (messageObject.type === "overconsumption") {
          const newNotification: Notification = {
            id: messageObject.notification_id,
            type: messageObject.type,
            device_id: messageObject.device_id,
            device_name: messageObject.device_name,
            consumption: messageObject.consumption,
            limit: messageObject.limit,
            timestamp: messageObject.timestamp,
            message: messageObject.message,
            isRead: false
          }
          
          setNotifications(prev => [newNotification, ...prev])
          
          if (Notification.permission === "granted") {
            new Notification("⚠️ Energy Consumption Alert", {
              body: `${messageObject.device_name}: ${messageObject.consumption} kWh (limit: ${messageObject.limit} kWh)`,
              icon: "/favicon.ico"
            })
          }
          
          console.log("NotificationBell: Received overconsumption alert", messageObject)
        }
      } catch (e) {
        console.error("NotificationBell: Error parsing message", e)
      }
    }

    socket.onclose = () => {
      console.log("NotificationBell: Disconnected")
      setIsConnected(false)
    }

    socket.onerror = (error) => {
      console.error("NotificationBell: WebSocket Error", error)
    }

    ws.current = socket

    if (Notification.permission === "default") {
      Notification.requestPermission()
    }

    return () => {
      if (ws.current) {
        ws.current.close()
      }
    }
  }, [userId])

  const markAsRead = (notificationId: number) => {
    setNotifications(prev =>
      prev.map(n => (n.id === notificationId ? { ...n, isRead: true } : n))
    )
  }

  const markAllAsRead = () => {
    setNotifications(prev => prev.map(n => ({ ...n, isRead: true })))
  }

  const clearNotification = (notificationId: number) => {
    setNotifications(prev => prev.filter(n => n.id !== notificationId))
  }

  const clearAll = () => {
    setNotifications([])
  }

  const formatTimestamp = (timestamp: string) => {
    const date = new Date(timestamp)
    const now = new Date()
    const diff = now.getTime() - date.getTime()
    const minutes = Math.floor(diff / 60000)
    
    if (minutes < 1) return "Just now"
    if (minutes < 60) return `${minutes}m ago`
    if (minutes < 1440) return `${Math.floor(minutes / 60)}h ago`
    return date.toLocaleDateString()
  }

  return (
    <div className="notification-bell">
      <button 
        className="bell-button" 
        onClick={() => setIsOpen(!isOpen)}
        aria-label="Notifications"
      >
        <Bell size={20} />
        {unreadCount > 0 && (
          <span className="notification-badge">{unreadCount > 9 ? "9+" : unreadCount}</span>
        )}
      </button>

      {isOpen && (
        <div className="notification-dropdown">
          <div className="notification-header">
            <h3>Notifications</h3>
            <div className="notification-actions">
              {unreadCount > 0 && (
                <button onClick={markAllAsRead} className="action-btn">
                  Mark all read
                </button>
              )}
              {notifications.length > 0 && (
                <button onClick={clearAll} className="action-btn">
                  Clear all
                </button>
              )}
              <button onClick={() => setIsOpen(false)} className="close-btn">
                <X size={18} />
              </button>
            </div>
          </div>

          <div className="notification-list">
            {notifications.length === 0 ? (
              <div className="no-notifications">
                <Bell size={40} />
                <p>No notifications</p>
              </div>
            ) : (
              notifications.map(notif => (
                <div
                  key={notif.id}
                  className={`notification-item ${notif.isRead ? "read" : "unread"}`}
                  onClick={() => markAsRead(notif.id)}
                >
                  <div className="notification-icon">
                    ⚠️
                  </div>
                  <div className="notification-content">
                    <div className="notification-title">
                      {notif.device_name} - Overconsumption
                    </div>
                    <div className="notification-message">
                      {notif.consumption} kWh / {notif.limit} kWh limit exceeded
                    </div>
                    <div className="notification-time">
                      {formatTimestamp(notif.timestamp)}
                    </div>
                  </div>
                  <button
                    className="notification-close"
                    onClick={(e) => {
                      e.stopPropagation()
                      clearNotification(notif.id)
                    }}
                  >
                    <X size={16} />
                  </button>
                </div>
              ))
            )}
          </div>

          {!isConnected && (
            <div className="notification-footer">
              <span className="connection-status">● Connecting...</span>
            </div>
          )}
        </div>
      )}
    </div>
  )
}

export default NotificationBell