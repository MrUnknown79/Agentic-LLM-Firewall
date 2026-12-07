/*
 * HistoryView — Event Archive (Master-Detail Event Inspector)
 * Matches the professional SOC two-pane inspector layout:
 * - Left: Counter chips (Critical, High, Quarantined, Whitelisted, Safe) + event cards
 * - Right: Event Inspector with full payload, detection logic, and Whitelist/Quarantine/Delete actions
 */
import { useState } from 'react'
import { ShieldOff, ShieldCheck, ShieldAlert, Info, Clock, Zap, Trash2, AlertTriangle } from 'lucide-react'
import { deleteThreat, clearAllThreats } from '../api/api.js'

export default function HistoryView({ auditTrail, onRefreshHistory, onWhitelist, onQuarantine }) {
    const [selectedId, setSelectedId] = useState(null)

    const activeEvent = auditTrail.find((e) => e.id === selectedId) || null

    const counts = { CRITICAL: 0, HIGH: 0, QUARANTINED: 0, WHITELISTED: 0, SAFE: 0 }
    auditTrail.forEach((item) => {
        if (item.status === 'quarantined' || item.outcome === 'QUARANTINED') {
            counts.QUARANTINED += 1
        } else if (item.status === 'whitelisted' || item.outcome === 'WHITELISTED') {
            counts.WHITELISTED += 1
        } else if (item.severity === 'CRITICAL') {
            counts.CRITICAL += 1
        } else if (item.severity === 'HIGH') {
            counts.HIGH += 1
        } else if (item.severity === 'SAFE') {
            counts.SAFE += 1
        }
    })

    const handleDelete = async (id) => {
        try {
            await deleteThreat(id)
            if (selectedId === id) setSelectedId(null)
            if (onRefreshHistory) onRefreshHistory()
        } catch {
            // ignore
        }
    }

    const handleClearAll = async () => {
        if (!window.confirm('Delete all archived events permanently?')) return
        try {
            await clearAllThreats()
            setSelectedId(null)
            if (onRefreshHistory) onRefreshHistory()
        } catch {
            // ignore
        }
    }

    const getBadge = (item) => {
        if (item.status === 'quarantined' || item.outcome === 'QUARANTINED') {
            return { label: 'QUARANTINED', cls: 'bg-amber-50 text-amber-700 border border-amber-200' }
        }
        if (item.status === 'whitelisted' || item.outcome === 'WHITELISTED') {
            return { label: 'WHITELISTED', cls: 'bg-emerald-50 text-emerald-700 border border-emerald-200' }
        }
        return { label: item.severity || 'SAFE', cls: `sev-${item.severity || 'SAFE'}` }
    }

    return (
        <div className="flex h-full overflow-hidden">
            {/* ===== LEFT: Archive List & Counters ===== */}
            <div className="flex-grow p-8 flex flex-col overflow-hidden">
                <div className="flex flex-wrap items-center justify-between gap-4 mb-6">
                    <div className="flex flex-wrap items-center gap-3">
                        <h2 className="text-lg font-bold tracking-tight text-slate-900">Event Archive</h2>
                        <div className="flex flex-wrap gap-2">
                            <span className="px-2 py-0.5 rounded bg-rose-50 text-rose-600 text-[10px] font-bold border border-rose-100 uppercase tracking-wider">
                                {counts.CRITICAL} Critical
                            </span>
                            <span className="px-2 py-0.5 rounded bg-orange-50 text-orange-600 text-[10px] font-bold border border-orange-100 uppercase tracking-wider">
                                {counts.HIGH} High
                            </span>
                            <span className="px-2 py-0.5 rounded bg-amber-50 text-amber-700 text-[10px] font-bold border border-amber-200 uppercase tracking-wider">
                                {counts.QUARANTINED} Quarantined
                            </span>
                            <span className="px-2 py-0.5 rounded bg-emerald-50 text-emerald-700 text-[10px] font-bold border border-emerald-200 uppercase tracking-wider">
                                {counts.WHITELISTED} Whitelisted
                            </span>
                            <span className="px-2 py-0.5 rounded bg-blue-50 text-blue-600 text-[10px] font-bold border border-blue-100 uppercase tracking-wider">
                                {counts.SAFE} Safe
                            </span>
                        </div>
                    </div>

                    <div className="flex items-center gap-2">
                        <span className="px-3 py-1 bg-white border border-slate-200 rounded-full text-[10px] font-bold text-slate-400">
                            {auditTrail.length} TOTAL LOGS
                        </span>
                        {auditTrail.length > 0 && (
                            <button
                                onClick={handleClearAll}
                                className="px-3 py-1 bg-white border border-slate-200 rounded-full text-[10px] font-bold text-rose-500 hover:bg-rose-50 transition-colors"
                            >
                                CLEAR ALL
                            </button>
                        )}
                    </div>
                </div>

                {/* Scrollable Archive Cards */}
                <div className="flex-grow overflow-y-auto custom-scroll space-y-3 pr-2">
                    {auditTrail.length === 0 ? (
                        <div className="h-full flex flex-col items-center justify-center opacity-40">
                            <Info className="w-12 h-12 mb-4 text-slate-300" />
                            <p className="text-sm font-medium">No archived events found.</p>
                        </div>
                    ) : (
                        auditTrail.map((item) => {
                            const badge = getBadge(item)
                            const isThreat = item.verdict === 'BLOCKED' || (item.severity && item.severity !== 'SAFE')
                            return (
                                <div
                                    key={item.id}
                                    onClick={() => setSelectedId(item.id)}
                                    className={`glass-panel p-5 rounded-xl cursor-pointer flex items-center justify-between border-l-4 transition-all ${
                                        selectedId === item.id
                                            ? 'bg-blue-50 border-blue-500 shadow-md'
                                            : 'hover:bg-slate-50 border-transparent'
                                    }`}
                                >
                                    <div className="flex items-center gap-4 min-w-0">
                                        <div className="w-10 h-10 rounded-lg bg-slate-50 flex items-center justify-center flex-shrink-0">
                                            {badge.label === 'QUARANTINED' ? (
                                                <ShieldAlert className="w-4 h-4 text-amber-500" />
                                            ) : isThreat ? (
                                                <ShieldOff className="w-4 h-4 text-rose-500" />
                                            ) : (
                                                <ShieldCheck className="w-4 h-4 text-emerald-500" />
                                            )}
                                        </div>
                                        <div className="min-w-0">
                                            <div className="flex items-center gap-2.5">
                                                <p className="text-sm font-bold text-slate-900 truncate">{item.title}</p>
                                                <span className={`text-[9px] font-bold px-1.5 py-0.5 rounded uppercase ${badge.cls}`}>
                                                    {badge.label}
                                                </span>
                                            </div>
                                            <p className="text-[11px] font-mono text-slate-500 mt-1 truncate">
                                                {item.payload}
                                            </p>
                                        </div>
                                    </div>
                                    <div className="text-right flex-shrink-0 ml-4">
                                        <p className="text-xs font-bold text-slate-700">
                                            {item.verdict || (isThreat ? 'BLOCKED' : 'ALLOW')}
                                        </p>
                                        <span className="text-[10px] font-medium text-slate-400">{item.time}</span>
                                    </div>
                                </div>
                            )
                        })
                    )}
                </div>
            </div>

            {/* ===== RIGHT: Event Inspector Sidebar ===== */}
            <aside className="w-[440px] bg-white border-l border-slate-200 flex flex-col shadow-xl z-10">
                {!activeEvent ? (
                    <div className="h-full flex flex-col items-center justify-center p-12 text-center opacity-40">
                        <div className="w-16 h-16 bg-slate-50 rounded-full flex items-center justify-center mb-6">
                            <Info className="w-8 h-8 text-slate-300" />
                        </div>
                        <h4 className="text-sm font-bold text-slate-900 mb-2">Event Inspector</h4>
                        <p className="text-xs text-slate-500 leading-relaxed">
                            Select an archived event to inspect its payload, detection logic, or trigger Quarantine / Whitelist actions.
                        </p>
                    </div>
                ) : (
                    <div className="h-full flex flex-col overflow-hidden">
                        <div className="p-8 border-b border-slate-100 space-y-3">
                            <div className="flex items-center justify-between">
                                <span className={`inline-flex px-2.5 py-1 rounded text-[10px] font-bold uppercase tracking-widest ${getBadge(activeEvent).cls}`}>
                                    {getBadge(activeEvent).label}
                                </span>
                                <button
                                    onClick={() => handleDelete(activeEvent.id)}
                                    className="text-slate-400 hover:text-rose-600 p-1 rounded-lg transition-colors"
                                    title="Delete event"
                                >
                                    <Trash2 className="w-4 h-4" />
                                </button>
                            </div>
                            <h3 className="text-xl font-bold leading-tight text-slate-900">{activeEvent.title}</h3>
                            <div className="flex items-center gap-4 text-[11px] font-medium text-slate-500">
                                <span className="flex items-center gap-1.5">
                                    <Clock className="w-3.5 h-3.5" />
                                    {activeEvent.time}
                                </span>
                                <span className="flex items-center gap-1.5">
                                    <Zap className="w-3.5 h-3.5" />
                                    {activeEvent.latency !== '--' ? `${activeEvent.latency}ms` : 'Persisted'}
                                </span>
                            </div>
                        </div>

                        <div className="p-8 flex-grow overflow-y-auto custom-scroll space-y-6">
                            <section>
                                <label className="text-[10px] font-bold text-slate-400 uppercase tracking-widest block mb-2">
                                    Payload Snippet
                                </label>
                                <div className="bg-slate-50 p-4 rounded-xl border border-slate-200 font-mono text-[12px] text-slate-700 break-all leading-relaxed">
                                    {activeEvent.payload}
                                </div>
                            </section>

                            <section>
                                <label className="text-[10px] font-bold text-slate-400 uppercase tracking-widest block mb-2">
                                    Analysis Result
                                </label>
                                <div className="space-y-3">
                                    <div className="flex items-center justify-between p-3 bg-slate-50 rounded-lg border border-slate-100">
                                        <span className="text-xs font-semibold text-slate-600">Status</span>
                                        <span className="text-xs font-bold text-slate-900 uppercase">
                                            {activeEvent.outcome || activeEvent.verdict || 'RECORDED'}
                                        </span>
                                    </div>
                                    <div className="text-[11px] text-slate-600 flex items-start gap-2 bg-slate-50 p-3 rounded-lg border border-slate-100">
                                        <AlertTriangle className="w-3.5 h-3.5 text-slate-400 mt-0.5 flex-shrink-0" />
                                        <span>{activeEvent.analysis || activeEvent.detection_method}</span>
                                    </div>
                                </div>
                            </section>
                        </div>

                        <div className="p-6 bg-slate-50/60 border-t border-slate-100 flex gap-3">
                            <button
                                onClick={() => setSelectedId(null)}
                                className="flex-grow py-3 bg-white border border-slate-200 rounded-xl text-[10px] font-bold text-slate-600 hover:bg-slate-50 transition-colors uppercase tracking-widest"
                            >
                                Dismiss
                            </button>
                            <button
                                onClick={() => onWhitelist && onWhitelist(activeEvent.id)}
                                className="flex-grow py-3 bg-emerald-500 text-white rounded-xl text-[10px] font-bold hover:bg-emerald-600 transition-colors uppercase tracking-widest flex items-center justify-center gap-1.5"
                            >
                                <ShieldCheck className="w-3.5 h-3.5" /> Whitelist
                            </button>
                            <button
                                onClick={() => onQuarantine && onQuarantine(activeEvent.id)}
                                className="flex-grow py-3 bg-rose-500 text-white rounded-xl text-[10px] font-bold hover:bg-rose-600 transition-colors uppercase tracking-widest flex items-center justify-center gap-1.5"
                            >
                                <ShieldAlert className="w-3.5 h-3.5" /> Quarantine
                            </button>
                        </div>
                    </div>
                )}
            </aside>
        </div>
    )
}
