"use client"

import { useNavigate } from "react-router-dom"
import { Zap, Shield, BarChart3, Users, ArrowRight } from "lucide-react"
import "./HomePage.css"

const HomePage = () => {
  const navigate = useNavigate()

  return (
    <div className="home-page">
      <div className="home-container">
        {/* Hero Section */}
        <div className="hero-section">
          <div className="hero-icon">
            <Zap size={48} />
          </div>
          <h1 className="hero-title">Energy Management System</h1>
          <p className="hero-subtitle">
            Monitor, manage, and optimize your smart energy devices with precision and ease
          </p>
          <button className="cta-button" onClick={() => navigate("/login")}>
            Get Started
            <ArrowRight size={20} />
          </button>
        </div>

        {/* Features Grid */}
        <div className="features-grid">
          <div className="feature-card">
            <div className="feature-icon">
              <BarChart3 size={32} />
            </div>
            <h3 className="feature-title">Real-Time Monitoring</h3>
            <p className="feature-description">
              Track energy consumption across all your devices in real-time with detailed analytics and insights
            </p>
          </div>

          <div className="feature-card">
            <div className="feature-icon">
              <Shield size={32} />
            </div>
            <h3 className="feature-title">Secure & Reliable</h3>
            <p className="feature-description">
              Enterprise-grade security with role-based access control and encrypted data transmission
            </p>
          </div>

          <div className="feature-card">
            <div className="feature-icon">
              <Users size={32} />
            </div>
            <h3 className="feature-title">Multi-User Management</h3>
            <p className="feature-description">
              Efficiently manage multiple users and assign devices with granular permission controls
            </p>
          </div>

          <div className="feature-card">
            <div className="feature-icon">
              <Zap size={32} />
            </div>
            <h3 className="feature-title">Smart Device Control</h3>
            <p className="feature-description">
              Seamlessly integrate and control smart energy metering devices from a unified dashboard
            </p>
          </div>
        </div>

        {/* Stats Section */}
        <div className="stats-section">
          <div className="stat-item">
            <div className="stat-value">99.9%</div>
            <div className="stat-label">Uptime</div>
          </div>
          <div className="stat-divider"></div>
          <div className="stat-item">
            <div className="stat-value">24/7</div>
            <div className="stat-label">Monitoring</div>
          </div>
          <div className="stat-divider"></div>
          <div className="stat-item">
            <div className="stat-value">Real-Time</div>
            <div className="stat-label">Analytics</div>
          </div>
        </div>

        {/* Footer */}
        <div className="home-footer">
          <p>Distributed Systems Project - Energy Management Platform</p>
        </div>
      </div>
    </div>
  )
}

export default HomePage
