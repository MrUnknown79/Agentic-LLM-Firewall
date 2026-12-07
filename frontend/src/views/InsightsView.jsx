/*
 * InsightsView — Executive Security Intelligence Dashboard
 * Sleek Area/Line traffic trend + slim 82% cutout Doughnut + live KPI cards.
 * Powered by real persisted events from firewall.db (no random dummy data).
 */
import { useMemo, useState, useEffect } from 'react'
import { Line, Doughnut } from 'react-chartjs-2'
import {
    Chart as ChartJS,
    CategoryScale,
    LinearScale,
    PointElement,
    LineElement,
    ArcElement,
    Filler,
    Tooltip,
} from 'chart.js'
import { getThreats } from '../api/api.js'

ChartJS.register(CategoryScale, LinearScale, PointElement, LineElement, ArcElement, Filler, Tooltip)

export default function InsightsView({ stats }) {
    const [dbEvents, setDbEvents] = useState([])

    useEffect(() => {
        const load = async () => {
            try {
                const { data, ok } = await getThreats(500, null, 168)
                if (ok && Array.isArray(data.threats)) {
                    setDbEvents(data.threats)
                }
            } catch {
                // Keep session stats if fetch fails
            }
        }
        load()
    }, [stats.total])

    const blockedCount = dbEvents.length > 0
        ? dbEvents.filter((e) => e.verdict === 'BLOCKED').length
        : stats.blocked
    const safeCount = dbEvents.length > 0
        ? dbEvents.filter((e) => e.verdict !== 'BLOCKED').length
        : stats.safe
    const totalCount = Math.max(stats.total, blockedCount + safeCount)
    const blockRate = totalCount > 0 ? ((blockedCount / totalCount) * 100).toFixed(1) : '0.0'
    const avgLatency = stats.total > 0 ? Math.round(stats.totalLatency / stats.total) : 1

    // Group real events into chronological hourly/session buckets for a clean area chart
    const lineData = useMemo(() => {
        const buckets = new Map()
        const ordered = [...dbEvents].reverse()
        ordered.forEach((ev) => {
            const d = ev.timestamp ? new Date(ev.timestamp) : new Date()
            const label = d.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
            buckets.set(label, (buckets.get(label) || 0) + 1)
        })
        const labels = buckets.size > 0 ? Array.from(buckets.keys()).slice(-16) : ['Now']
        const values = buckets.size > 0 ? Array.from(buckets.values()).slice(-16) : [totalCount]
        if (labels.length === 1) {
            labels.unshift('Start')
            values.unshift(0)
        }
        return {
            labels,
            datasets: [
                {
                    label: 'Inspected Payloads',
                    data: values,
                    borderColor: '#2563eb',
                    backgroundColor: 'rgba(37, 99, 235, 0.08)',
                    fill: true,
                    borderWidth: 2,
                    tension: 0.4,
                    pointRadius: 2,
                    pointHoverRadius: 4,
                    pointBackgroundColor: '#2563eb',
                },
            ],
        }
    }, [dbEvents, totalCount])

    const doughnutData = useMemo(() => ({
        labels: ['Safe', 'Blocked'],
        datasets: [
            {
                data: totalCount > 0 ? [safeCount, blockedCount] : [1, 0],
                backgroundColor: ['#10b981', '#f43f5e'],
                borderWidth: 0,
                hoverOffset: 4,
            },
        ],
    }), [safeCount, blockedCount, totalCount])

    const lineOptions = {
        responsive: true,
        maintainAspectRatio: false,
        plugins: { legend: { display: false } },
        scales: {
            y: { beginAtZero: true, grid: { color: '#f1f5f9' }, ticks: { precision: 0, color: '#94a3b8', font: { size: 10 } } },
            x: { grid: { display: false }, ticks: { color: '#94a3b8', font: { size: 10 }, maxTicksLimit: 8 } },
        },
    }

    const doughnutOptions = {
        responsive: true,
        maintainAspectRatio: false,
        cutout: '82%',
        plugins: { legend: { display: false } },
    }

    return (
        <div className="flex-grow p-8 overflow-y-auto custom-scroll">
            <div className="max-w-7xl mx-auto space-y-8">
                {/* Header */}
                <div className="flex items-center justify-between">
                    <div>
                        <h2 className="text-2xl font-bold text-slate-900">Security Intelligence</h2>
                        <p className="text-sm text-slate-500">Real-time telemetry and threat patterns overview.</p>
                    </div>
                    <div className="flex gap-4">
                        <div className="bg-white px-4 py-3 rounded-xl border border-slate-200 text-center min-w-[125px]">
                            <p className="text-[10px] font-bold text-slate-400 uppercase">Block Rate</p>
                            <p className="text-lg font-bold text-rose-500">{blockRate}%</p>
                        </div>
                        <div className="bg-white px-4 py-3 rounded-xl border border-slate-200 text-center min-w-[125px]">
                            <p className="text-[10px] font-bold text-slate-400 uppercase">Avg Response</p>
                            <p className="text-lg font-bold text-blue-600">{avgLatency}ms</p>
                        </div>
                    </div>
                </div>

                {/* Charts Row */}
                <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
                    <div className="lg:col-span-2 bg-white p-6 rounded-2xl border border-slate-200 flex flex-col h-[380px] shadow-sm">
                        <h3 className="text-xs font-bold uppercase tracking-widest text-slate-400 mb-6">
                            Traffic Analysis (Persisted Activity)
                        </h3>
                        <div className="flex-grow relative">
                            <Line data={lineData} options={lineOptions} />
                        </div>
                    </div>

                    <div className="bg-white p-6 rounded-2xl border border-slate-200 h-[380px] flex flex-col shadow-sm">
                        <h3 className="text-xs font-bold uppercase tracking-widest text-slate-400 mb-4">
                            Threat Distribution
                        </h3>
                        <div className="flex-grow relative flex items-center justify-center">
                            <Doughnut data={doughnutData} options={doughnutOptions} />
                            <div className="absolute inset-0 flex flex-col items-center justify-center pointer-events-none">
                                <span className="text-2xl font-bold text-slate-900">{totalCount}</span>
                                <span className="text-[10px] font-bold text-slate-400 uppercase tracking-wider">Events</span>
                            </div>
                        </div>
                        <div className="flex justify-center gap-6 pt-3 text-xs font-semibold">
                            <span className="flex items-center gap-1.5 text-slate-600">
                                <span className="w-2.5 h-2.5 rounded-full bg-emerald-500" />
                                Safe ({safeCount})
                            </span>
                            <span className="flex items-center gap-1.5 text-slate-600">
                                <span className="w-2.5 h-2.5 rounded-full bg-rose-500" />
                                Blocked ({blockedCount})
                            </span>
                        </div>
                    </div>
                </div>

                {/* KPI Cards */}
                <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
                    <div className="bg-white p-6 rounded-2xl border border-slate-200 space-y-2 shadow-sm">
                        <p className="text-[10px] font-bold text-slate-400 uppercase">Total Requests</p>
                        <p className="text-3xl font-bold text-slate-900">{totalCount}</p>
                    </div>
                    <div className="bg-white p-6 rounded-2xl border border-slate-200 space-y-2 shadow-sm">
                        <p className="text-[10px] font-bold text-slate-400 uppercase">Blocked Threats</p>
                        <p className="text-3xl font-bold text-rose-500">{blockedCount}</p>
                    </div>
                    <div className="bg-white p-6 rounded-2xl border border-slate-200 space-y-2 shadow-sm">
                        <p className="text-[10px] font-bold text-slate-400 uppercase">Safe Patterns</p>
                        <p className="text-3xl font-bold text-emerald-500">{safeCount}</p>
                    </div>
                    <div className="bg-white p-6 rounded-2xl border border-slate-200 space-y-2 shadow-sm">
                        <p className="text-[10px] font-bold text-slate-400 uppercase">Active Tier-1 Rules</p>
                        <p className="text-3xl font-bold text-slate-900">14</p>
                    </div>
                </div>
            </div>
        </div>
    )
}
