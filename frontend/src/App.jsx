/**
 * ============================================================
 * SENTINEL DASHBOARD — Root App Component
 * ============================================================
 * 
 * Defines the client-side routing structure using React Router:
 * 
 * Routes:
 *   /           → Redirects to /dashboard
 *   /login      → LoginPage (Sign In / Register)
 *   /dashboard  → DashboardPage (main firewall dashboard)
 *   /batch-test → BatchTestPage (bulk command testing tool)
 * 
 * The app uses BrowserRouter for clean URLs (no hash).
 * ============================================================
 */

import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import LoginPage from './pages/LoginPage.jsx'
import DashboardPage from './pages/DashboardPage.jsx'
import BatchTestPage from './pages/BatchTestPage.jsx'

function App() {
    return (
        <BrowserRouter>
            <Routes>
                {/* Root redirects to dashboard */}
                <Route path="/" element={<Navigate to="/dashboard" replace />} />

                {/* Login/Register page */}
                <Route path="/login" element={<LoginPage />} />

                {/* Main dashboard with all views */}
                <Route path="/dashboard" element={<DashboardPage />} />

                {/* Batch command testing tool */}
                <Route path="/batch-test" element={<BatchTestPage />} />

                {/* Catch-all: redirect to dashboard */}
                <Route path="*" element={<Navigate to="/dashboard" replace />} />
            </Routes>
        </BrowserRouter>
    )
}

export default App
