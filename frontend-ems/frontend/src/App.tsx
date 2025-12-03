import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom"
import { AuthProvider } from "./context/AuthContext"
import LoginPage from "./pages/LoginPage"
import HomePage from "./pages/HomePage"
import AdminLayout from "./layouts/AdminLayout"
import ClientLayout from "./layouts/ClientLayout"
import AdminUsersPage from "./pages/admin/AdminUsersPage"
import AdminDevicesPage from "./pages/admin/AdminDevicesPage"
import ClientDevicesPage from "./pages/client/ClientDevicesPage"
import ClientDeviceDetailPage from "./pages/client/ClientDeviceDetailPage"
import ProtectedRoute from "./components/ProtectedRoute"
import "./App.css"

function App() {
  return (
  <BrowserRouter>
    <AuthProvider>
        <Routes>
          <Route path="/" element={<HomePage />} />
          <Route path="/login" element={<LoginPage />} />

          {/* Admin Routes */}
          <Route
            path="/admin"
            element={
               <ProtectedRoute requiredRole="admin">
                <AdminLayout />
               </ProtectedRoute>
            }
          >
            <Route index element={<Navigate to="/admin/users" replace />} />
            <Route path="users" element={<AdminUsersPage />} />
            <Route path="devices" element={<AdminDevicesPage />} />
          </Route>

          {/* Client Routes */}
          <Route
            path="/client"
            element={
               <ProtectedRoute requiredRole="client">
                <ClientLayout />
               </ProtectedRoute>
            }
          >
            <Route index element={<Navigate to="/client/devices" replace />} />
            <Route path="devices" element={<ClientDevicesPage />} />
            <Route path="devices/:id" element={<ClientDeviceDetailPage />} />
          </Route>

          {/* Default redirect */}
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
    </AuthProvider>
  </BrowserRouter>
  )
}

export default App
