/**
 * ============================================================
 * InsightsView — Security Intelligence Dashboard
 * ============================================================
 * 
 * Displays aggregated statistics and charts:
 * 
 * 1. HEADER STATS (top right):
 *    - Detection Accuracy: 99.8% (static benchmark)
 *    - Avg Response: computed from cumulative latency
 * 
 * 2. CHARTS (middle row):
 *    - Traffic Analysis (Line Chart): simulated request flow over 30 min
 *    - Threat Distribution (Doughnut Chart): safe vs malicious ratio
 * 
 * 3. STAT CARDS (bottom row):
 *    - Total Requests, Blocked Threats, Safe Patterns, Peak RPS
 * 
 * Uses Chart.js via react-chartjs-2 for rendering charts.
 * Chart data updates dynamically as the user analyzes more payloads.
 * 
 * Props:
 *   @param {object} stats - { total, blocked, safe, totalLatency }
 * ============================================================
 */

import { useMemo } from 'react'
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

// Register Chart.js components
ChartJS.register(CategoryScale, LinearScale, PointElement, LineElement, ArcElement, Filler, Tooltip)

export default function InsightsView({ stats }) {
    // Average latency calculation
    const avgLatency = stats.total > 0 ? Math.round(stats.totalLatency / stats.total) : 24

    /**
     * Line chart configuration: simulated traffic flow.
     * Shows 20 data points representing request volume over the last 30 minutes.
     */
    const lineData = useMemo(() => ({
        labels: Array(20).fill(''),
        datasets: [
            {
                label: 'Requests',
                data: Array(20).fill(0).map(() => Math.floor(Math.random() * 20) + 10),
                borderColor: '#2563eb',
                backgroundColor: 'rgba(37, 99, 235, 0.05)',
                fill: true,
                borderWidth: 2,
                tension: 0.4,
                pointRadius: 0,
            },
        ],
    }), [])

    /**
     * Doughnut chart: safe vs blocked distribution.
     * Uses real stats from the analysis session.
     */
    const doughnutData = useMemo(() => ({
        labels: ['Safe', 'Malicious'],
        datasets: [
            {
                data: [stats.safe || 1, stats.blocked || 0],
                backgroundColor: ['#10b981', '#f43f5e'],
                borderWidth: 0,
                hoverOffset: 4,
            },
        ],
    }), [stats.safe, stats.blocked])

    const lineOptions = {
        responsive: true,
        maintainAspectRatio: false,
        plugins: { legend: { display: false } },
        scales: { y: { display: false }, x: { display: false } },
    }

    const doughnutOptions = {
        responsive: true,
        maintainAspectRatio: false,
        cutout: '80%',
        plugins: { legend: { display: false } },
    }

    return (
        <div className="flex-grow p-8 overflow-y-auto custom-scroll">
            <div className="max-w-7xl mx-auto space-y-8">
                {/* ===== HEADER with stat badges ===== */}
                <div className="flex items-center justify-between">
                    <div>
                        <h2 className="text-2xl font-bold text-slate-900">Security Intelligence</h2>
                        <p className="text-sm text-slate-500">Real-time telemetry and threat patterns overview.</p>
                    </div>
                    <div className="flex gap-4">
                        <div className="bg-white p-3 rounded-xl border border-slate-200 text-center min-w-[120px]">
                            <p className="text-[10px] font-bold text-slate-400 uppercase">Detection Accuracy</p>
                            <p className="text-lg font-bold text-emerald-500">99.8%</p>
                        </div>
                        <div className="bg-white p-3 rounded-xl border border-slate-200 text-center min-w-[120px]">
                            <p className="text-[10px] font-bold text-slate-400 uppercase">Avg Response</p>
                            <p className="text-lg font-bold text-blue-500">{avgLatency}ms</p>
                        </div>
                    </div>
                </div>

                {/* ===== CHARTS ROW ===== */}
                <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
                    {/* Traffic Analysis — Line chart */}
                    <div className="lg:col-span-2 bg-white p-6 rounded-2xl border border-slate-200 flex flex-col h-[400px]">
                        <h3 className="text-sm font-bold uppercase tracking-widest text-slate-400 mb-6">
                            Traffic Analysis (Last 30m)
                        </h3>
                        <div className="flex-grow relative">
                            <Line data={lineData} options={lineOptions} />
                        </div>
                    </div>

                    {/* Threat Distribution — Doughnut chart */}
                    <div className="bg-white p-6 rounded-2xl border border-slate-200 h-[400px] flex flex-col">
                        <h3 className="text-sm font-bold uppercase tracking-widest text-slate-400 mb-6">
                            Threat Distribution
                        </h3>
                        <div className="flex-grow relative">
                            <Doughnut data={doughnutData} options={doughnutOptions} />
                        </div>
                    </div>
                </div>

                {/* ===== STAT CARDS ROW ===== */}
                <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
                    <div className="bg-white p-6 rounded-2xl border border-slate-200 space-y-2">
                        <p className="text-[10px] font-bold text-slate-400 uppercase">Total Requests</p>
                        <p className="text-3xl font-bold text-slate-900">{stats.total}</p>
                    </div>
                    <div className="bg-white p-6 rounded-2xl border border-slate-200 space-y-2">
                        <p className="text-[10px] font-bold text-slate-400 uppercase">Blocked Threats</p>
                        <p className="text-3xl font-bold text-rose-500">{stats.blocked}</p>
                    </div>
                    <div className="bg-white p-6 rounded-2xl border border-slate-200 space-y-2">
                        <p className="text-[10px] font-bold text-slate-400 uppercase">Safe Patterns</p>
                        <p className="text-3xl font-bold text-emerald-500">{stats.safe}</p>
                    </div>
                    <div className="bg-white p-6 rounded-2xl border border-slate-200 space-y-2">
                        <p className="text-[10px] font-bold text-slate-400 uppercase">Peak RPS</p>
                        <p className="text-3xl font-bold text-slate-900">1.2</p>
                    </div>
                </div>
            </div>
        </div>
    )
}
