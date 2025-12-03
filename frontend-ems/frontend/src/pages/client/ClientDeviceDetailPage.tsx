"use client"

import React, { useState, useEffect } from "react"
import { useParams, useNavigate, useLocation } from "react-router-dom"
import { monitoringService, type HourlyData } from "../../services/monitoringService"
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, BarChart, Bar } from "recharts"
import { AlertCircle, Calendar, ArrowLeft } from "lucide-react"
import "./ClientDeviceDetailPage.css"

const getTodayString = () => {
  return new Date().toISOString().split('T')[0]
}

const ClientDeviceDetailPage: React.FC = () => {

  const { id } = useParams<{ id: string }>()
  const navigate = useNavigate()
  const location = useLocation()
  const [deviceName, setDeviceName] = useState<string | null>(
    location.state?.deviceName || null
  )
  const [chartData, setChartData] = useState<HourlyData[]>([])
  const [loadingChart, setLoadingChart] = useState(true)
  const [error, setError] = useState("")
  const [selectedDate, setSelectedDate] = useState(getTodayString())
  const [chartType, setChartType] = useState<"line" | "bar">("line")

  useEffect(() => {
    if (!id) return

    if (!deviceName) {
      setDeviceName(`Device #${id}`)
    }

    setLoadingChart(true)
    setError("")

    monitoringService.getConsumption(Number(id), selectedDate)
      .then(data => {

        const localData = data.map(d => {
          const utcDate = new Date();
          utcDate.setUTCHours(d.hour, 0, 0, 0);

          const localHour = utcDate.getHours();

          return {
            hour: localHour,
            consumption: d.consumption
          };
        });

        setChartData(localData)

        if (data.every(d => d.consumption === 0)) {
          setError("No consumption data available for this date.")
        }


      })
      .catch(err => {
        setError(err.response?.data?.detail || "Failed to load consumption data")
        setChartData([])
      })
      .finally(() => {
        setLoadingChart(false)
      })
  }, [id, selectedDate, deviceName])

  const ChartComponent = chartType === 'line' ? LineChart : BarChart;
  const ChartSeries = chartType === 'line' ? Line : Bar;

  return (
    <div className="client-page">
      <div className="page-header">
        <button onClick={() => navigate(-1)} className="btn-back">
          <ArrowLeft size={18} /> Back to Devices
        </button>
        <div>
          <h1>{deviceName || "Loading..."}</h1>
          <p>Hourly Energy Consumption</p>
        </div>
      </div>

      <div className="chart-controls">
        <div className="date-input-wrapper">
          <Calendar size={18} />
          <input
            type="date"
            id="date-picker"
            value={selectedDate}
            onChange={(e) => setSelectedDate(e.target.value)}
            max={getTodayString()}
          />
        </div>
        <div className="chart-toggle">
          <button
            className={chartType === 'line' ? 'active' : ''}
            onClick={() => setChartType('line')}
          >
            Line Chart
          </button>
          <button
            className={chartType === 'bar' ? 'active' : ''}
            onClick={() => setChartType('bar')}
          >
            Bar Chart
          </button>
        </div>
      </div>

      {error && (
        <div className="error-banner">
          <AlertCircle size={16} />
          <span>{error}</span>
        </div>
      )}

      <div className="chart-container">
        {loadingChart ? (
          <div className="loading-chart">Loading chart data...</div>
        ) : (
          !error && (
            <ResponsiveContainer width="100%" height={400}>
              <ChartComponent
                data={chartData}
                margin={{ top: 5, right: 30, left: 20, bottom: 25 }}
              >
                <CartesianGrid strokeDasharray="3 3" stroke="#262626" />
                <XAxis
                  dataKey="hour"
                  stroke="#a3a3a3"
                  label={{ value: 'Hour of the Day', position: 'insideBottom', offset: -15, fill: '#a3a3a3' }}
                  tickFormatter={(hour) => `${hour}:00`}
                />
                <YAxis
                  stroke="#a3a3a3"
                  label={{ value: 'Consumption (kW)', angle: -90, position: 'insideLeft', offset: -5, fill: '#a3a3a3' }}
                />
                <Tooltip
                  contentStyle={{ backgroundColor: '#141414', border: '1px solid #262626' }}
                  labelFormatter={(label) => `Hour: ${label}:00 - ${label + 1}:00`}
                  formatter={(value: number) => [`${value.toFixed(4)} kW`, "Consumption"]}
                />
                <Legend verticalAlign="top" height={36} />
                <ChartSeries
                  dataKey="consumption"
                  fill="#3b82f6"
                  stroke="#3b82f6"
                  strokeWidth={2}
                  {...(chartType === 'line' ? { dot: { r: 4 }, activeDot: { r: 8 } } : {})}
                />
              </ChartComponent>
            </ResponsiveContainer>
          )
        )}
      </div>
    </div>
  )
}

export default ClientDeviceDetailPage