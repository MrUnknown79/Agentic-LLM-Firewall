/**
 * ============================================================
 * DashboardPage — Main Firewall Dashboard Layout
 * ============================================================
 * 
 * This is the primary page of the application. It composes:
 * 1. Sidebar (left panel) — navigation + system health
 * 2. Header  (top bar) — status, clock, user profile, logout
 * 3. View Container — switches between 5 views based on sidebar selection
 * 
 * Available Views (rendered inside the main area):
 *   - feed      → FeedView (Threat Analysis Lab + Ingress Log + Detail Panel)
 *   - insights  → InsightsView (Charts + Statistics)
 *   - history   → HistoryView (Event Archive table)
 *   - settings  → SettingsView (Rule Engine + AI Toggle)
 *   - integrate → IntegrateView (API Key + Integration Guide)
 * 
 * State Management:
 *   - activeView: which view is currently shown
 *   - auditTrail: array of all analyzed events (shared across views)
 *   - stats: aggregate counters (total, blocked, safe, totalLatency)
 *   - systemStatus: data from /api/v1/system/status (polled every 5s)
 *   - userProfile: current user info from /api/v1/auth/me
 *   - toast: active toast notification message
 * 
 * Backend Polling:
 *   - Polls /api/v1/system/status every 5 seconds for live updates
 *   - Fetches user profile once on mount
 * ============================================================
 */

import { useState, useEffect, useCallback } from 'react'
import { useNavigate } from 'react-router-dom'
import Sidebar from '../components/Sidebar.jsx'
import Header from '../components/Header.jsx'
import Toast from '../components/Toast.jsx'
import FeedView from '../views/FeedView.jsx'
import InsightsView from '../views/InsightsView.jsx'
import HistoryView from '../views/HistoryView.jsx'
import SettingsView from '../views/SettingsView.jsx'
import IntegrateView from '../views/IntegrateView.jsx'
import { getSystemStatus, getUserProfile, analyzePayload, whitelistPayload, quarantinePayload, getThreats } from '../api/api.js'

export default function DashboardPage() {
    const navigate = useNavigate()

    // ===== STATE =====
    const [activeView, setActiveView] = useState('feed')
    const [auditTrail, setAuditTrail] = useState([])
    const [stats, setStats] = useState({ total: 0, blocked: 0, safe: 0, totalLatency: 0 })
    const [systemStatus, setSystemStatus] = useState(null)
    const [userProfile, setUserProfile] = useState(null)
    const [toast, setToast] = useState(null)
    const [activeEventId, setActiveEventId] = useState(null)

    /**
     * Fetch system status on mount and poll every 5 seconds.
     * This data powers the Sidebar health panel and Settings AI toggle.
     */
    useEffect(() => {
        const fetchStatus = async () => {
            try {
                const { data } = await getSystemStatus()
                setSystemStatus(data)
            } catch (err) {
                console.error('Status fetch failed:', err)
            }
        }
        fetchStatus()
        const interval = setInterval(fetchStatus, 5000)
        return () => clearInterval(interval)
    }, [])

    /**
     * Fetch user profile on mount.
     * Falls back to default "AEGIS Admin" if no token or fetch fails.
     */
    const restoreHistory = useCallback(async () => {
        try {
            const { data, ok } = await getThreats(200, null, 8760)
            if (ok && Array.isArray(data.threats)) {
                const restored = data.threats.map((t) => ({
                    id: t.id,
                    title: t.threat_type || t.verdict || 'ANALYSIS',
                    severity: (t.severity || 'SAFE').toUpperCase(),
                    verdict: t.verdict || 'ALLOW',
                    status: t.status || 'active',
                    outcome: t.outcome || null,
                    detection_method: t.detection_method || 'AEGIS_DETECTION',
                    payload: t.payload || '',
                    latency: '--',
                    time: t.timestamp ? new Date(t.timestamp).toLocaleTimeString() : '',
                    reasons: [],
                    analysis: t.detection_method || 'Persisted from previous session.',
                }))
                setAuditTrail(restored)
                const blockedCount = restored.filter((r) => r.verdict === 'BLOCKED').length
                setStats({
                    total: restored.length,
                    blocked: blockedCount,
                    safe: restored.length - blockedCount,
                    totalLatency: 0,
                })
            }
        } catch (err) {
            console.error('History restore failed:', err)
        }
    }, [])

    useEffect(() => {
        const fetchProfile = async () => {
            try {
                const { data, ok } = await getUserProfile()
                if (ok) setUserProfile(data)
            } catch (err) {
                console.error('Profile fetch failed:', err)
            }
        }
        fetchProfile()
        restoreHistory()
    }, [restoreHistory])

    /**
     * Analyze a text payload through the firewall's detection engine.
     * Adding the result to the audit trail and updating statistics.
     * 
     * @param {string} text - The input text to analyze
     */
    const handleAnalyze = useCallback(async (text) => {
        const startTime = Date.now()
        const { data } = await analyzePayload(text)
        const latency = Date.now() - startTime

        // Determine if this was blocked/flagged
        const isBlocked = data.verdict === 'BLOCKED' || data.verdict === 'FLAGGED'
        const severity = (data.severity || (isBlocked ? 'CRITICAL' : 'SAFE')).toUpperCase()

        // Create audit entry
        const entry = {
            id: 'EVT-' + Math.random().toString(36).substr(2, 6).toUpperCase(),
            title: data.threat_type || data.verdict || 'ANALYSIS',
            severity,
            verdict: data.verdict || (isBlocked ? 'BLOCKED' : 'ALLOW'),
            detection_method: data.detection_method || 'RULE_BASED',
            payload: text,
            latency: data.latency_ms !== undefined ? data.latency_ms : latency,
            time: new Date().toLocaleTimeString(),
            reasons: data.policy_details?.blocked_reasons || [],
            analysis: data.details || 'Analysis performed via Two-Tier Security Engine.',
        }

        // Update state
        setAuditTrail((prev) => [entry, ...prev])
        setStats((prev) => ({
            total: prev.total + 1,
            blocked: prev.blocked + (isBlocked ? 1 : 0),
            safe: prev.safe + (isBlocked ? 0 : 1),
            totalLatency: prev.totalLatency + latency,
        }))

        // Auto-select blocked events for detail viewing
        if (isBlocked) setActiveEventId(entry.id)

        return data
    }, [])

    /**
     * Whitelist the currently selected event's payload.
     * Removes it from the "dangerous" category by adding to trusted patterns.
     */
    const handleWhitelist = useCallback(async (targetId = null) => {
        const idToUse = targetId || activeEventId
        if (!idToUse) return
        const log = auditTrail.find((l) => l.id === idToUse)
        if (!log) return

        try {
            const { data } = await whitelistPayload(log.payload, 'Manual user whitelist from dashboard', log.id)
            if (data.status === 'success') {
                setToast({ message: 'Pattern whitelisted successfully', type: 'success' })
                setAuditTrail((prev) =>
                    prev.map((item) =>
                        item.id === log.id
                            ? { ...item, status: 'whitelisted', outcome: 'WHITELISTED', severity: 'SAFE', verdict: 'ALLOW' }
                            : item
                    )
                )
                restoreHistory()
            }
        } catch {
            setToast({ message: 'Failed to whitelist pattern', type: 'error' })
        }
    }, [activeEventId, auditTrail, restoreHistory])

    /**
     * Quarantine the currently selected event's payload.
     * Flags it for manual review in audit logs and persists QUARANTINED status.
     */
    const handleQuarantine = useCallback(async (targetId = null) => {
        const idToUse = targetId || activeEventId
        if (!idToUse) return
        const log = auditTrail.find((l) => l.id === idToUse)
        if (!log) return

        try {
            const { data } = await quarantinePayload(log.payload, 'Manual user quarantine from dashboard', log.id)
            if (data.status === 'success') {
                setToast({ message: 'Payload quarantined for review', type: 'success' })
                setAuditTrail((prev) =>
                    prev.map((item) =>
                        item.id === log.id
                            ? { ...item, status: 'quarantined', outcome: 'QUARANTINED' }
                            : item
                    )
                )
                restoreHistory()
            }
        } catch {
            setToast({ message: 'Failed to quarantine payload', type: 'error' })
        }
    }, [activeEventId, auditTrail, restoreHistory])

    /**
     * Handle logout: clear session data and redirect to login
     */
    const handleLogout = () => {
        sessionStorage.clear()
        navigate('/login')
    }

    /**
     * Render the currently active view based on sidebar selection
     */
    const renderView = () => {
        switch (activeView) {
            case 'feed':
                return (
                    <FeedView
                        auditTrail={auditTrail}
                        activeEventId={activeEventId}
                        onSelectEvent={setActiveEventId}
                        onCloseDetail={() => setActiveEventId(null)}
                        onAnalyze={handleAnalyze}
                        onWhitelist={handleWhitelist}
                        onQuarantine={handleQuarantine}
                    />
                )
            case 'insights':
                return <InsightsView stats={stats} />
            case 'history':
                return (
                    <HistoryView
                        auditTrail={auditTrail}
                        onRefreshHistory={restoreHistory}
                        onWhitelist={(id) => handleWhitelist(id)}
                        onQuarantine={(id) => handleQuarantine(id)}
                    />
                )
            case 'settings':
                return <SettingsView systemStatus={systemStatus} onStatusChange={setSystemStatus} />
            case 'integrate':
                return <IntegrateView />
            default:
                return null
        }
    }

    return (
        <div className="flex h-screen select-none overflow-hidden">
            {/* Left sidebar with navigation and system health */}
            <Sidebar
                activeView={activeView}
                onViewChange={setActiveView}
                systemStatus={systemStatus}
            />

            {/* Main content area */}
            <main className="flex-grow flex flex-col bg-slate-50 overflow-hidden relative">
                {/* Top header bar */}
                <Header userProfile={userProfile} onLogout={handleLogout} />

                {/* View container — switches between Feed/Insights/History/Settings/Integration */}
                <div className="flex-grow overflow-hidden flex flex-col">
                    {renderView()}
                </div>
            </main>

            {/* Toast notification (shown after whitelist/quarantine actions) */}
            {toast && (
                <Toast
                    message={toast.message}
                    type={toast.type}
                    onClose={() => setToast(null)}
                />
            )}
        </div>
    )
}
