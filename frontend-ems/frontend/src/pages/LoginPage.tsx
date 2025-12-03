"use client"

import React, { useState, type FormEvent } from "react"
import { useNavigate } from "react-router-dom"
import { useAuth } from "../context/AuthContext"
import { authService } from "../services/authService"
import { Zap, AlertCircle } from "lucide-react"
import "./LoginPage.css"

const LoginPage: React.FC = () => {
  const [isRegister, setIsRegister] = useState(false)
  const [username, setUsername] = useState("")
  const [password, setPassword] = useState("")
  const [confirmPassword, setConfirmPassword] = useState("")
  const [error, setError] = useState("")
  const [loading, setLoading] = useState(false)
  const { login, user } = useAuth()
  const navigate = useNavigate()

  React.useEffect(() => {
    if (user) {
      navigate(user.role === "admin" ? "/admin" : "/client")
    }
  }, [user, navigate])

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault()
    setError("")

    // Validate password confirmation for registration
    if (isRegister && password !== confirmPassword) {
      setError("Passwords do not match")
      return
    }

    setLoading(true)

    try {
      if (isRegister) {
        // Register new user
        await authService.register({ username, password, role: 'client' })
        // After successful registration, automatically log in
        const response = await authService.login({ username, password })
        login(response.access_token)

        const decoded: any = JSON.parse(atob(response.access_token.split(".")[1]))
        navigate(decoded.role === "admin" ? "/admin" : "/client")
      } else {
        // Login existing user
        const response = await authService.login({ username, password })
        login(response.access_token)

        const decoded: any = JSON.parse(atob(response.access_token.split(".")[1]))
        navigate(decoded.role === "admin" ? "/admin" : "/client")
      }
    } catch (err: any) {
      setError(err.response?.data?.detail || (isRegister ? "Registration failed" : "Invalid credentials"))
    } finally {
      setLoading(false)
    }
  }

  const toggleMode = () => {
    setIsRegister(!isRegister)
    setError("")
    setPassword("")
    setConfirmPassword("")
  }

  return (
    <div className="login-container">
      <div className="login-card">
        <div className="login-header">
          <div className="logo">
            <Zap size={32} />
          </div>
          <h1>Energy Management System</h1>
          <p>{isRegister ? "Create a new account" : "Sign in to your account"}</p>
        </div>

        <form onSubmit={handleSubmit} className="login-form">
          {error && (
            <div className="error-message">
              <AlertCircle size={16} />
              <span>{error}</span>
            </div>
          )}

          <div className="form-group">
            <label htmlFor="username">Username</label>
            <input
              id="username"
              type="text"
              value={username}
              onChange={(e) => setUsername(e.target.value)}
              placeholder="Enter your username"
              required
              autoFocus
            />
          </div>

          <div className="form-group">
            <label htmlFor="password">Password</label>
            <input
              id="password"
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="Enter your password"
              required
            />
          </div>

          {isRegister && (
            <div className="form-group">
              <label htmlFor="confirmPassword">Confirm Password</label>
              <input
                id="confirmPassword"
                type="password"
                value={confirmPassword}
                onChange={(e) => setConfirmPassword(e.target.value)}
                placeholder="Confirm your password"
                required
              />
            </div>
          )}

          <button type="submit" className="login-button" disabled={loading}>
            {loading
              ? isRegister
                ? "Creating account..."
                : "Signing in..."
              : isRegister
                ? "Create Account"
                : "Sign In"}
          </button>
        </form>

        <div className="toggle-mode">
          <p>
            {isRegister ? "Already have an account?" : "Don't have an account?"}{" "}
            <button type="button" onClick={toggleMode} className="toggle-link">
              {isRegister ? "Sign In" : "Register"}
            </button>
          </p>
        </div>

        <div className="login-footer">
          <p>Energy Management System v1.0</p>
        </div>
      </div>
    </div>
  )
}

export default LoginPage
