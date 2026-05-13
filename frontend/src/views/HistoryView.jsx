/**
 * ============================================================
 * HistoryView — Event Archive Table
 * ============================================================
 * 
 * Displays a historical table of all analyzed events.
 * Each row shows:
 *   - Timestamp
 *   - Source Range (always "Local Ingress" for MVP)
 *   - Classification (threat type/verdict)
 *   - Latency (ms)
 *   - Outcome (Mitigated for CRITICAL, Allowed for SAFE)
 * 
 * Data source: shared auditTrail array from DashboardPage.
 * 
 * Props:
 *   @param {Array} auditTrail - All audit entries
 * ============================================================
 */

export default function HistoryView({ auditTrail }) {
    return (
        <div className="flex-grow p-8 overflow-hidden flex flex-col">
            <div className="max-w-6xl mx-auto w-full flex-grow flex flex-col">
                {/* Page Header */}
                <div className="mb-8">
                    <h2 className="text-2xl font-bold text-slate-900">Event Archive</h2>
                    <p className="text-sm text-slate-500">Historical look-up of all processed requests.</p>
                </div>

                {/* Table Container */}
                <div className="bg-white rounded-2xl border border-slate-200 overflow-hidden flex flex-col flex-grow shadow-sm">
                    {/* Table Header Row */}
                    <div className="grid grid-cols-5 gap-4 px-8 py-4 bg-slate-50 border-b border-slate-100 text-[10px] font-bold text-slate-400 uppercase tracking-widest">
                        <span>Timestamp</span>
                        <span>Source Range</span>
                        <span>Classification</span>
                        <span>Latency</span>
                        <span className="text-right">Outcome</span>
                    </div>

                    {/* Table Body (scrollable) */}
                    <div className="flex-grow overflow-y-auto custom-scroll">
                        {auditTrail.length === 0 ? (
                            <div className="h-full flex items-center justify-center opacity-40">
                                <p className="text-sm font-medium">No archived events found.</p>
                            </div>
                        ) : (
                            auditTrail.map((item) => (
                                <div
                                    key={item.id}
                                    className="grid grid-cols-5 gap-4 px-8 py-5 border-b border-slate-50 items-center hover:bg-slate-50 transition-colors"
                                >
                                    <span className="text-[11px] font-medium text-slate-400">{item.time}</span>
                                    <span className="text-xs font-mono text-slate-500">Local Ingress</span>
                                    <span className={`text-xs font-bold ${item.severity === 'CRITICAL' ? 'text-rose-500' : 'text-slate-900'}`}>
                                        {item.title}
                                    </span>
                                    <span className="text-xs font-medium text-slate-500">{item.latency}ms</span>
                                    <div className="text-right">
                                        <span className={`text-[9px] font-bold px-2 py-0.5 rounded-full ${item.severity === 'CRITICAL'
                                                ? 'bg-rose-50 text-rose-600'
                                                : 'bg-emerald-50 text-emerald-600'
                                            }`}>
                                            {item.severity === 'CRITICAL' ? 'Mitigated' : 'Allowed'}
                                        </span>
                                    </div>
                                </div>
                            ))
                        )}
                    </div>
                </div>
            </div>
        </div>
    )
}
