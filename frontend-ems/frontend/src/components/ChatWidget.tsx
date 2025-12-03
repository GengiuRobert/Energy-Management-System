import React, { useState, useEffect, useRef } from "react"
import { Send, MessageCircle, X, User } from "lucide-react"
import "./ChatWidget.css"

interface ChatMessage {
  sender: "me" | "system" | "admin" | "client"
  text: string
  timestamp: number
  fromUser?: string
  toUser?: string
}

interface ChatWidgetProps {
  userId: number | undefined
  role: string | undefined
}

const ChatWidget: React.FC<ChatWidgetProps> = ({ userId, role }) => {
  const [isOpen, setIsOpen] = useState(false)
  const [messages, setMessages] = useState<ChatMessage[]>([])
  const [inputValue, setInputValue] = useState("")
  const [isConnected, setIsConnected] = useState(false)
  const [activeClientId, setActiveClientId] = useState<string | null>(null)
  const [availableClients, setAvailableClients] = useState<Set<string>>(new Set())
  const [showClientSelector, setShowClientSelector] = useState(false)
  const [aiMode, setAiMode] = useState(false)

  const ws = useRef<WebSocket | null>(null)
  const messagesEndRef = useRef<HTMLDivElement>(null)

  const isClient = role === 'client';
  const isAdmin = role === 'admin';
  const displayRole = isAdmin ? 'Administrator' : 'Support';

  useEffect(() => {
    if (!userId) return;

    if (isOpen && !ws.current) {

      const socketUrl = `ws://localhost/communication/ws/${userId}?role=${role}`;

      console.log(`Attempting to connect to: ${socketUrl}`);
      const socket = new WebSocket(socketUrl)

      socket.onopen = () => {
        console.log("Connected to Chat Service")
        setIsConnected(true)
        if (isClient) {
          addMessage("system", "Hello! Type a message and our support system will respond or forward it to an administrator.")
        } else {
          addMessage("system", "Hello Administrator. You are now listening for client messages.")
        }
      }

      socket.onmessage = (event) => {
        const data = event.data
        console.log("Received:", data)

        try {
          const messageObject = JSON.parse(data);

          if (messageObject.type === "overconsumption") {
            return;
          }

          if (messageObject.from_user && messageObject.message) {
            const clientId = messageObject.from_user.toString()
            addMessage("client", messageObject.message, clientId)

            setAvailableClients(prev => new Set(prev).add(clientId))

            setActiveClientId(prev => prev === null ? clientId : prev)
          } else {
            addMessage("system", JSON.stringify(messageObject))
          }
        } catch {
          if (data.startsWith("System:")) {
            addMessage("system", data.replace("System: ", ""))
          } else if (data.startsWith("Admin:")) {
            addMessage("admin", data.replace("Admin: ", ""))
          } else if (data.startsWith("AI:")) {
            addMessage("system", data.replace("AI: ", "🤖 "))
          } else if (data.startsWith("Error:")) {
            addMessage("system", data)
          } else {
            addMessage("admin", data)
          }
        }
      }

      socket.onclose = () => {
        console.log("Disconnected from Chat Service")
        setIsConnected(false)
        ws.current = null
      }

      socket.onerror = (error) => {
        console.error("WebSocket Error:", error)
        setIsConnected(false);
      }

      ws.current = socket
    }

    return () => {
      if (!isOpen && ws.current) {
        ws.current.close()
        ws.current = null
      }
    }
  }, [isOpen, userId, role])

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" })
  }, [messages])

  const addMessage = (sender: "me" | "system" | "admin" | "client", text: string, fromUser?: string, toUser?: string) => {
    setMessages((prev) => [...prev, { sender, text, timestamp: Date.now(), fromUser, toUser }])
  }

  const handleSend = () => {
    if (!inputValue.trim() || !ws.current || !isConnected) return

    if (isAdmin) {
      if (!activeClientId) {
        addMessage("system", "Error: No active client selected. Wait for a client to send a message first.")
        return
      }

      const messageToSend = JSON.stringify({
        to_user: activeClientId,
        message: inputValue
      })

      ws.current.send(messageToSend)
      addMessage("me", inputValue, undefined, activeClientId)
      console.log("Admin sent:", messageToSend)
    } else {
      const messageToSend = JSON.stringify({
        message: inputValue,
        ai_mode: aiMode 
      })

      console.log("Client sending:", messageToSend)  
      ws.current.send(messageToSend)
      addMessage("me", inputValue)
    }

    setInputValue("")
  }

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === "Enter") handleSend()
  }

  const handleClientSelect = (clientId: string) => {
    setActiveClientId(clientId)
    setShowClientSelector(false)
  }

  const displayedMessages = isAdmin && activeClientId
    ? messages.filter(msg => {
      if (msg.sender === "system") return true;

      if (msg.sender === "client" && msg.fromUser === activeClientId) return true;

      if (msg.sender === "me" && msg.toUser === activeClientId) return true;

      if (msg.sender === "admin") return true;

      return false;
    })
    : messages

  return (
    <div className={`chat-widget ${isOpen ? "open" : ""}`}>
      {!isOpen && (
        <button className="chat-toggle-btn" onClick={() => setIsOpen(true)}>
          <MessageCircle size={24} />
        </button>
      )}

      {isOpen && (
        <div className="chat-window">
          <div className="chat-header">
            <div style={{ flex: 1 }}>
              <h3>{displayRole} Chat</h3>
              {isClient && (
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginTop: '4px' }}>
                  <small style={{ opacity: 0.8, fontSize: '0.85em' }}>
                    {aiMode ? '🤖 AI Assistant' : '📋 Rule-based'}
                  </small>
                  <button
                    onClick={() => { setAiMode(!aiMode) }}
                    style={{
                      background: aiMode ? '#10b981' : 'transparent',
                      border: '1px solid ' + (aiMode ? '#10b981' : '#3b82f6'),
                      color: aiMode ? '#fff' : '#3b82f6',
                      borderRadius: '4px',
                      padding: '2px 8px',
                      fontSize: '11px',
                      cursor: 'pointer'
                    }}
                  >
                    {aiMode ? '🤖 AI' : '🤖 Enable AI'}
                  </button>
                </div>
              )}
              {isAdmin && activeClientId && (
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginTop: '4px' }}>
                  <small style={{ opacity: 0.8, fontSize: '0.85em' }}>
                    Client {activeClientId}
                  </small>
                  {availableClients.size > 1 && (
                    <button
                      onClick={() => setShowClientSelector(!showClientSelector)}
                      style={{
                        background: 'transparent',
                        border: '1px solid #3b82f6',
                        color: '#3b82f6',
                        borderRadius: '4px',
                        padding: '2px 8px',
                        fontSize: '11px',
                        cursor: 'pointer'
                      }}
                    >
                      Switch ({availableClients.size})
                    </button>
                  )}
                </div>
              )}
            </div>
            <button onClick={() => setIsOpen(false)}>
              <X size={20} />
            </button>
          </div>

          {isAdmin && showClientSelector && (
            <div className="client-selector">
              <div style={{ padding: '8px 12px', borderBottom: '1px solid #262626', fontSize: '12px', color: '#a3a3a3' }}>
                Select Client:
              </div>
              {Array.from(availableClients).map(clientId => (
                <button
                  key={clientId}
                  onClick={() => handleClientSelect(clientId)}
                  className={`client-option ${clientId === activeClientId ? 'active' : ''}`}
                >
                  <User size={14} />
                  <span>Client {clientId}</span>
                  {clientId === activeClientId && <span style={{ marginLeft: 'auto', color: '#3b82f6' }}>✓</span>}
                </button>
              ))}
            </div>
          )}

          <div className="chat-messages">
            {displayedMessages.map((msg, idx) => (
              <div key={idx} className={`message message-${msg.sender}`}>
                <div className="bubble">
                  {msg.text}
                </div>
                <span className="time">
                  {new Date(msg.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                </span>
              </div>
            ))}
            <div ref={messagesEndRef} />
          </div>

          <div className="chat-input-area">
            <input
              type="text"
              placeholder={
                !isConnected
                  ? "Connecting..."
                  : isAdmin && !activeClientId
                    ? "Waiting for client messages..."
                    : "Type a message..."
              }
              value={inputValue}
              onChange={(e) => setInputValue(e.target.value)}
              onKeyDown={handleKeyPress}
              disabled={!isConnected || (isAdmin && !activeClientId)}
            />
            <button
              onClick={handleSend}
              disabled={!isConnected || !inputValue.trim() || (isAdmin && !activeClientId)}
            >
              <Send size={18} />
            </button>
          </div>
        </div>
      )}
    </div>
  )
}

export default ChatWidget