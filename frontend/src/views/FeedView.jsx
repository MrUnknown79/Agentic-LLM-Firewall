/**
 * ============================================================
 * FeedView — Real-time Threat Feed + Analysis Lab
 * ============================================================
 * 
 * This is the default view of the dashboard. It contains:
 * 
 * 1. THREAT ANALYSIS LAB (top):
 *    - Text input for testing payloads manually
 *    - "Analyze Payload" button that sends to /api/v1/analyze
 *    - Shows loading spinner while analyzing
 * 
 * 2. ACTIVE INGRESS LOG (middle):
 *    - Live list of all analyzed payloads
 *    - Color-coded severity badges (CRITICAL=red, SAFE=green)
 *    - Counter chips showing Critical/High/Safe counts
 *    - Click any entry to view full details in the side panel
 * 
 * 3. EVENT DETAIL PANEL (right sidebar):
 *    - Shows when an event is selected
 *    - Displays: severity badge, threat type, timestamp, latency
 *    - Full payload snippet
 *    - Risk score and analysis reasoning
 *    - Action buttons: Dismiss, Whitelist, Quarantine
 * 
 * Props:
 *   @param {Array}    auditTrail     - All audit entries
 *   @param {string}   activeEventId  - Currently selected event ID
 *   @param {function} onSelectEvent  - Select an event to inspect
 *   @param {function} onCloseDetail  - Close the detail panel
 *   @param {function} onAnalyze      - Trigger payload analysis
 *   @param {function} onWhitelist    - Whitelist current event
 *   @param {function} onQuarantine   - Quarantine current event
 * ============================================================
 */

import { useState } from 'react'
import { Search, Activity, ShieldOff, ShieldCheck, Info, Clock, Zap, AlertTriangle, ShieldAlert, Loader2 } from 'lucide-react'

export default function FeedView({
    auditTrail,
    activeEventId,
    onSelectEvent,
    onCloseDetail,
    onAnalyze,
    onWhitelist,
    onQuarantine,
}) {
    const [inputText, setInputText] = useState('')
    const [analyzing, setAnalyzing] = useState(false)

    // Find the currently selected event for the detail panel
    const activeEvent = auditTrail.find((e) => e.id === activeEventId)

    // Count events by severity for the counter chips
    const counts = { CRITICAL: 0, HIGH: 0, SAFE: 0 }
    auditTrail.forEach((item) => {
        if (counts[item.severity] !== undefined) counts[item.severity]++
    })

    /**
     * Handle the "Analyze Payload" button click.
     * Sends the text to the backend and shows loading state.
     */
    const handleAnalyze = async () => {
        if (!inputText.trim()) return
        setAnalyzing(true)
        try {
            await onAnalyze(inputText)
            setInputText('')
        } catch (err) {
            console.error('Analysis error:', err)
        } finally {
            setAnalyzing(false)
        }
    }

    return (
        <div className="flex h-full overflow-hidden">
            {/* ===== LEFT: Feed Content ===== */}
            <div className="flex-grow p-8 flex flex-col overflow-hidden">

                {/* --- Threat Analysis Lab (input tester) --- */}
                <div className="mb-8 glass-panel p-6 rounded-2xl">
                    <h2 className="text-sm font-bold text-slate-900 mb-4 flex items-center gap-2">
                        <Search className="w-4 h-4 text-blue-500" />
                        Threat Analysis Lab
                    </h2>
                    <div className="flex gap-4">
                        <input
                            type="text"
                            value={inputText}
                            onChange={(e) => setInputText(e.target.value)}
                            onKeyDown={(e) => e.key === 'Enter' && handleAnalyze()}
                            placeholder="Type or paste a potentially malicious payload here..."
                            className="flex-1 px-4 py-2.5 bg-white border border-slate-200 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500/20 focus:border-blue-500 transition-all text-sm"
                        />
                        <button
                            onClick={handleAnalyze}
                            disabled={analyzing}
                            className="px-6 py-2.5 bg-blue-600 text-white rounded-xl hover:bg-blue-700 font-semibold text-sm transition-all shadow-lg shadow-blue-500/20 active:scale-95 disabled:opacity-50 flex items-center gap-2"
                        >
                            {analyzing ? (
                                <>
                                    <Loader2 className="w-4 h-4 animate-spin" />
                                    Analyzing...
                                </>
                            ) : (
                                'Analyze Payload'
                            )}
                        </button>
                    </div>
                </div>

                {/* --- Ingress Log Header (counters) --- */}
                <div className="flex items-center justify-between mb-6">
                    <div className="flex items-center gap-4">
                        <h2 className="text-lg font-bold tracking-tight text-slate-900">Active Ingress Log</h2>
                        <div className="flex gap-2">
                            <span className="px-2 py-0.5 rounded bg-rose-50 text-rose-600 text-[10px] font-bold border border-rose-100 uppercase tracking-wider">
                                {counts.CRITICAL} Critical
                            </span>
                            <span className="px-2 py-0.5 rounded bg-amber-50 text-amber-600 text-[10px] font-bold border border-amber-100 uppercase tracking-wider">
                                {counts.HIGH} High
                            </span>
                            <span className="px-2 py-0.5 rounded bg-blue-50 text-blue-600 text-[10px] font-bold border border-blue-100 uppercase tracking-wider">
                                {counts.SAFE} Safe
                            </span>
                        </div>
                    </div>
                    <span className="px-3 py-1 bg-white border border-slate-200 rounded-full text-[10px] font-bold text-slate-400">
                        {auditTrail.length} TOTAL LOGS
                    </span>
                </div>

                {/* --- Feed List (scrollable) --- */}
                <div className="flex-grow overflow-y-auto custom-scroll space-y-3 pr-4">
                    {auditTrail.length === 0 ? (
                        <div className="h-full flex flex-col items-center justify-center opacity-40">
                            <Activity className="w-12 h-12 mb-4 text-slate-300" />
                            <p className="text-sm font-medium">Awaiting network traffic...</p>
                        </div>
                    ) : (
                        auditTrail.map((item) => (
                            <div
                                key={item.id}
                                onClick={() => onSelectEvent(item.id)}
                                className={`glass-panel p-5 rounded-xl cursor-pointer flex items-center justify-between border-l-4 transition-all ${activeEventId === item.id
                                        ? 'bg-blue-50 border-blue-500 shadow-md'
                                        : 'hover:bg-slate-50 border-transparent'
                                    }`}
                            >
                                <div className="flex items-center gap-5">
                                    <div className="w-10 h-10 rounded-lg bg-slate-50 flex items-center justify-center">
                                        {item.severity === 'CRITICAL' ? (
                                            <ShieldOff className="w-4 h-4 text-rose-500" />
                                        ) : (
                                            <ShieldCheck className="w-4 h-4 text-emerald-500" />
                                        )}
                                    </div>
                                    <div>
                                        <div className="flex items-center gap-3">
                                            <p className="text-sm font-bold text-slate-900">{item.title}</p>
                                            <span className={`text-[8px] font-bold px-1.5 py-0.5 rounded-sm sev-${item.severity}`}>
                                                {item.severity}
                                            </span>
                                        </div>
                                        <p className="text-[11px] font-mono text-slate-500 mt-1">
                                            {item.payload.substring(0, 50)}
                                            {item.payload.length > 50 ? '...' : ''}
                                        </p>
                                    </div>
                                </div>
                                <div className="text-right space-y-1">
                                    <span className={`inline-block text-[10px] font-bold px-2 py-0.5 rounded uppercase tracking-wider sev-${item.severity}`}>
                                        {item.severity}
                                    </span>
                                    <p className="text-[10px] font-medium text-slate-400">
                                        {item.latency}ms · {item.time}
                                    </p>
                                </div>
                            </div>
                        ))
                    )}
                </div>
            </div>

            {/* ===== RIGHT: Event Detail Sidebar ===== */}
            <aside className="w-[450px] bg-white border-l border-slate-200 flex flex-col shadow-xl z-10">
                {!activeEvent ? (
                    /* Idle state — no event selected */
                    <div className="h-full flex flex-col items-center justify-center p-12 text-center opacity-40">
                        <div className="w-16 h-16 bg-slate-50 rounded-full flex items-center justify-center mb-6">
                            <Info className="w-8 h-8 text-slate-300" />
                        </div>
                        <h4 className="text-sm font-bold text-slate-900 mb-2">Event Inspector</h4>
                        <p className="text-xs text-slate-500 leading-relaxed">
                            Select an entry from the ingress log to view deep analysis results and mitigation paths.
                        </p>
                    </div>
                ) : (
                    /* Active state — showing event details */
                    <div className="h-full flex flex-col overflow-hidden">
                        {/* Detail Header */}
                        <div className="p-8 border-b border-slate-100 space-y-4">
                            <div className={`inline-flex px-2.5 py-1 rounded text-[10px] font-bold uppercase tracking-widest sev-${activeEvent.severity}`}>
                                {activeEvent.severity}
                            </div>
                            <h3 className="text-xl font-bold leading-tight text-slate-900">{activeEvent.title}</h3>
                            <div className="flex items-center gap-4 text-[11px] font-medium text-slate-500">
                                <span className="flex items-center gap-1.5">
                                    <Clock className="w-3.5 h-3.5" />
                                    {activeEvent.time}
                                </span>
                                <span className="flex items-center gap-1.5">
                                    <Zap className="w-3.5 h-3.5" />
                                    {activeEvent.latency}ms
                                </span>
                            </div>
                        </div>

                        {/* Detail Body */}
                        <div className="p-8 flex-grow overflow-y-auto custom-scroll space-y-8">
                            {/* Payload Snippet */}
                            <section>
                                <label className="text-[10px] font-bold text-slate-400 uppercase tracking-widest block mb-3">
                                    Payload Snippet
                                </label>
                                <div className="bg-slate-50 p-4 rounded-xl border border-slate-200 font-mono text-[12px] text-slate-700 break-all leading-relaxed">
                                    {activeEvent.payload}
                                </div>
                            </section>

                            {/* Analysis Result */}
                            <section>
                                <label className="text-[10px] font-bold text-slate-400 uppercase tracking-widest block mb-3">
                                    Analysis Result
                                </label>
                                <div className="space-y-4">
                                    <div className="flex items-center justify-between p-3 bg-slate-50 rounded-lg border border-slate-100">
                                        <span className="text-xs font-semibold text-slate-600">Severity &amp; Method</span>
                                        <div className="flex items-center gap-2">
                                            <span className={`text-[10px] font-bold px-2 py-0.5 rounded uppercase sev-${activeEvent.severity}`}>
                                                {activeEvent.severity}
                                            </span>
                                            <span className="text-[11px] font-mono text-slate-500">
                                                {activeEvent.detection_method || 'RULE_BASED'}
                                            </span>
                                        </div>
                                    </div>

                                    {/* Detection reasons (if any) or general analysis */}
                                    {activeEvent.reasons.length > 0 ? (
                                        <div>
                                            <p className="text-xs text-rose-600 font-semibold mb-2 uppercase tracking-wider">
                                                Detection Logic:
                                            </p>
                                            <ul className="space-y-1.5">
                                                {activeEvent.reasons.map((reason, i) => (
                                                    <li
                                                        key={i}
                                                        className="text-[11px] text-slate-600 flex items-start gap-2 bg-rose-50/50 p-2 rounded-lg border border-rose-100/50"
                                                    >
                                                        <AlertTriangle className="w-3 h-3 text-rose-500 mt-0.5 flex-shrink-0" />
                                                        {reason}
                                                    </li>
                                                ))}
                                            </ul>
                                        </div>
                                    ) : (
                                        <div>
                                            <label className="text-[10px] font-bold text-slate-400 uppercase tracking-widest block mb-1">
                                                Engine Insights
                                            </label>
                                            <p className="text-xs text-slate-500 leading-relaxed">{activeEvent.analysis}</p>
                                        </div>
                                    )}
                                </div>
                            </section>
                        </div>

                        {/* Action Buttons */}
                        <div className="p-8 bg-slate-50/50 border-t border-slate-100 flex gap-4">
                            <button
                                onClick={onCloseDetail}
                                className="flex-grow py-3 bg-white border border-slate-200 rounded-xl text-[10px] font-bold text-slate-600 hover:bg-slate-50 transition-colors uppercase tracking-widest"
                            >
                                Dismiss
                            </button>
                            <button
                                onClick={onWhitelist}
                                className="flex-grow py-3 bg-emerald-500 text-white rounded-xl text-[10px] font-bold hover:bg-emerald-600 transition-colors uppercase tracking-widest flex items-center justify-center gap-2"
                            >
                                <ShieldCheck className="w-3 h-3" /> Whitelist
                            </button>
                            <button
                                onClick={onQuarantine}
                                className="flex-grow py-3 bg-rose-500 text-white rounded-xl text-[10px] font-bold hover:bg-rose-600 transition-colors uppercase tracking-widest flex items-center justify-center gap-2"
                            >
                                <ShieldAlert className="w-3 h-3" /> Quarantine
                            </button>
                        </div>
                    </div>
                )}
            </aside>
        </div>
    )
}
