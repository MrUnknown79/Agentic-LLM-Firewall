/**
 * ============================================================
 * Sidebar Component — Left Navigation Panel
 * ============================================================
 * 
 * The sidebar contains:
 * 1. AEGIS branding/logo at the top
 * 2. Navigation buttons for switching views:
 *    - Real-time Feed  (activity icon)
 *    - Security Insights (line-chart icon)
 *    - Event Archive   (archive icon)
 *    - Rule Settings   (settings icon)
 *    - API Integration (plug-2 icon)
 * 3. System Health panel showing live status of:
 *    - Firewall Core (always green)
 *    - API Gateway (always green)
 *    - AI Analyzer (dynamic: green/amber/grey based on API data)
 * 4. System Load bar (shows CPU-like usage indicator)
 * 
 * Props:
 *   @param {string} activeView - Currently active view ID
 *   @param {function} onViewChange - Callback when nav button clicked
 *   @param {object} systemStatus - Object from /api/v1/system/status
 * ============================================================
 */

import { ShieldCheck, Activity, LineChart, Archive, Settings, Plug2, Shield, Zap, Brain } from 'lucide-react'

/** Navigation items configuration */
const NAV_ITEMS = [
    { id: 'feed', label: 'Real-time Feed', icon: Activity, section: 'Operations' },
    { id: 'insights', label: 'Security Insights', icon: LineChart, section: 'Operations' },
    { id: 'history', label: 'Event Archive', icon: Archive, section: 'Operations' },
    { id: 'settings', label: 'Rule Settings', icon: Settings, section: 'System Control' },
    { id: 'integrate', label: 'API Integration', icon: Plug2, section: 'System Control' },
]

export default function Sidebar({ activeView, onViewChange, systemStatus }) {
    /**
     * Determine AI Analyzer dot color based on system status:
     * - Emerald (green): AI enabled AND active (model loaded)
     * - Amber: AI enabled but model still loading
     * - Slate (grey): AI disabled
     */
    const getAIDotColor = () => {
        if (!systemStatus?.tier2_ai_enabled) return 'bg-slate-300'
        return systemStatus?.tier2_ai_active ? 'bg-emerald-500' : 'bg-amber-400'
    }

    // Group nav items by section for rendering section headers
    let currentSection = ''

    return (
        <aside className="w-72 bg-white border-r border-slate-200 flex flex-col z-50">
            {/* ===== BRANDING ===== */}
            <div className="p-8 flex items-center gap-3">
                <div className="w-10 h-10 bg-blue-600 flex items-center justify-center rounded-xl">
                    <ShieldCheck className="text-white w-6 h-6" />
                </div>
                <div>
                    <h1 className="font-bold tracking-tight text-lg leading-none text-slate-900">AEGIS</h1>
                    <p className="text-[10px] text-slate-500 font-bold uppercase tracking-widest mt-1">AI Firewall v2.0</p>
                </div>
            </div>

            {/* ===== NAVIGATION BUTTONS ===== */}
            <div className="px-4 flex-grow space-y-1 overflow-y-auto custom-scroll">
                {NAV_ITEMS.map((item) => {
                    // Render section header when section changes
                    const showSection = item.section !== currentSection
                    if (showSection) currentSection = item.section

                    const Icon = item.icon
                    return (
                        <div key={item.id}>
                            {showSection && (
                                <p className="px-4 text-[10px] font-bold text-slate-400 uppercase tracking-widest mb-4 mt-4 first:mt-0">
                                    {item.section}
                                </p>
                            )}
                            <button
                                onClick={() => onViewChange(item.id)}
                                className={`nav-btn ${activeView === item.id ? 'active' : ''}`}
                            >
                                <Icon className="w-4 h-4" />
                                {item.label}
                            </button>
                        </div>
                    )
                })}
            </div>

            {/* ===== SYSTEM HEALTH PANEL ===== */}
            <div className="p-6 border-t border-slate-100 space-y-6">
                <div className="space-y-2">
                    <p className="text-[10px] font-bold text-slate-400 uppercase tracking-widest mb-3">System Health</p>

                    {/* Firewall Core — always operational */}
                    <div className="status-pill">
                        <div className="flex items-center gap-2">
                            <Shield className="w-3 h-3 text-emerald-500" />
                            <span className="text-[11px] font-medium text-slate-600">Firewall Core</span>
                        </div>
                        <div className="pulse-dot bg-emerald-500" />
                    </div>

                    {/* API Gateway — always operational */}
                    <div className="status-pill">
                        <div className="flex items-center gap-2">
                            <Zap className="w-3 h-3 text-blue-500" />
                            <span className="text-[11px] font-medium text-slate-600">API Gateway</span>
                        </div>
                        <div className="pulse-dot bg-emerald-500" />
                    </div>

                    {/* AI Analyzer — dynamic status from backend */}
                    <div className="status-pill">
                        <div className="flex items-center gap-2">
                            <Brain className="w-3 h-3 text-purple-500" />
                            <span className="text-[11px] font-medium text-slate-600">AI Analyzer</span>
                        </div>
                        <div className={`pulse-dot ${getAIDotColor()}`} />
                    </div>
                </div>

                {/* System Load indicator (live psutil telemetry) */}
                <div className="space-y-3">
                    <p className="text-[10px] font-bold text-slate-400 uppercase tracking-widest">System Load</p>
                    <div className="space-y-2">
                        <div className="flex justify-between text-[10px]">
                            <span className="text-slate-500">CPU Usage</span>
                            <span className="text-slate-700 font-medium">
                                {systemStatus?.cpu_percent !== undefined ? `${systemStatus.cpu_percent}%` : '--'}
                            </span>
                        </div>
                        <div className="h-1.5 w-full bg-slate-100 rounded-full overflow-hidden">
                            <div
                                className="h-full bg-blue-500 transition-all duration-700"
                                style={{ width: `${Math.min(100, systemStatus?.cpu_percent ?? 0)}%` }}
                            />
                        </div>
                    </div>
                    <div className="space-y-2">
                        <div className="flex justify-between text-[10px]">
                            <span className="text-slate-500">Memory</span>
                            <span className="text-slate-700 font-medium">
                                {systemStatus?.ram_percent !== undefined
                                    ? `${systemStatus.ram_percent}% (${systemStatus.ram_used_gb ?? 0}G)`
                                    : '--'}
                            </span>
                        </div>
                        <div className="h-1.5 w-full bg-slate-100 rounded-full overflow-hidden">
                            <div
                                className="h-full bg-indigo-500 transition-all duration-700"
                                style={{ width: `${Math.min(100, systemStatus?.ram_percent ?? 0)}%` }}
                            />
                        </div>
                    </div>
                </div>
            </div>
        </aside>
    )
}
