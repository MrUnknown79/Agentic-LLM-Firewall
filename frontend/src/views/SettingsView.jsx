import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { Loader2, RotateCcw } from 'lucide-react'
import { toggleAI, getSystemStatus, getSystemRules, toggleRule, resetDatabase } from '../api/api.js'

const SEV_COLOR = {
    CRITICAL: 'text-rose-600 bg-rose-50',
    HIGH: 'text-amber-600 bg-amber-50',
    MEDIUM: 'text-yellow-700 bg-yellow-50',
    LOW: 'text-blue-600 bg-blue-50',
}

export default function SettingsView({ systemStatus, onStatusChange }) {
    const navigate = useNavigate()
    const [toggling, setToggling] = useState(false)
    const [resetting, setResetting] = useState(false)
    const [rules, setRules] = useState([])
    const [selectedCategory, setSelectedCategory] = useState('ALL')

    const handleResetDatabase = async () => {
        if (!window.confirm('Reset the ENTIRE database (all users, API keys, and saved test history)? You will be redirected to Register.')) {
            return
        }
        setResetting(true)
        try {
            const { ok } = await resetDatabase()
            if (ok) {
                sessionStorage.clear()
                navigate('/login')
            }
        } catch (err) {
            console.error('Database reset failed:', err)
        } finally {
            setResetting(false)
        }
    }

    const aiEnabled = systemStatus?.tier2_ai_enabled || false
    const aiActive = systemStatus?.tier2_ai_active || false
    const primaryModel = systemStatus?.primary_model || 'MISSING'

    useEffect(() => {
        const fetchRules = async () => {
            try {
                const { data, ok } = await getSystemRules()
                if (ok && Array.isArray(data.rules)) {
                    setRules(data.rules)
                }
            } catch (err) {
                console.error('Failed to load rules:', err)
            }
        }
        fetchRules()
    }, [])

    const handleToggleAI = async () => {
        setToggling(true)
        try {
            await toggleAI(!aiEnabled)
            const { data } = await getSystemStatus()
            onStatusChange(data)
        } catch (err) {
            console.error('Toggle failed:', err)
        } finally {
            setToggling(false)
        }
    }

    const handleToggleRule = async (ruleId, currentEnabled) => {
        try {
            const { ok } = await toggleRule(ruleId, !currentEnabled)
            if (ok) {
                setRules((prev) =>
                    prev.map((r) => (r.id === ruleId ? { ...r, enabled: !currentEnabled } : r))
                )
            }
        } catch (err) {
            console.error('Rule toggle failed:', err)
        }
    }

    const categories = ['ALL', ...Array.from(new Set(rules.map((r) => r.owasp_category)))]
    const filteredRules =
        selectedCategory === 'ALL' ? rules : rules.filter((r) => r.owasp_category === selectedCategory)

    const getAIStatusText = () => {
        if (!aiEnabled) return 'AI Tier disabled by administrator.'
        if (aiActive) return `Primary judge loaded: ${primaryModel}`
        return 'Model initialization pending...'
    }

    const getAIStatusClass = () => {
        if (!aiEnabled) return 'text-[11px] font-semibold text-slate-400 mt-2 italic'
        if (aiActive) return 'text-[11px] font-bold text-emerald-600 mt-2'
        return 'text-[11px] font-bold text-amber-500 mt-2'
    }

    return (
        <div className="flex-grow p-8 overflow-y-auto custom-scroll">
            <div className="max-w-5xl mx-auto">
                <h2 className="text-2xl font-bold text-slate-900 mb-8">Rule Engine Settings</h2>

                <div className="space-y-6">
                    {/* ===== TIER 1: OWASP LLM Top-10 Rule-Based Detection ===== */}
                    <div className="bg-white p-6 rounded-2xl border border-slate-200 shadow-sm">
                        <div className="flex flex-wrap items-center justify-between gap-4 mb-6">
                            <div>
                                <h3 className="font-bold text-slate-900">
                                    Tier 1: OWASP LLM Top-10 Rule Engine ({rules.length} Rules)
                                </h3>
                                <p className="text-xs text-slate-500 mt-1">
                                    Deterministic sub-5ms pattern matching loaded from policy/rules.yaml.
                                </p>
                            </div>
                            <select
                                value={selectedCategory}
                                onChange={(e) => setSelectedCategory(e.target.value)}
                                className="px-3 py-1.5 bg-slate-50 border border-slate-200 rounded-xl text-xs font-semibold text-slate-700 focus:outline-none"
                            >
                                {categories.map((cat) => (
                                    <option key={cat} value={cat}>
                                        {cat === 'ALL' ? 'All OWASP Categories' : cat}
                                    </option>
                                ))}
                            </select>
                        </div>

                        <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                            {filteredRules.map((rule) => (
                                <div
                                    key={rule.id}
                                    className="p-4 bg-slate-50 rounded-xl border border-slate-100 flex items-center justify-between gap-3"
                                >
                                    <div className="min-w-0">
                                        <div className="flex items-center gap-2">
                                            <span className="text-sm font-semibold text-slate-800 truncate">
                                                {rule.name}
                                            </span>
                                            <span
                                                className={`text-[9px] font-bold px-1.5 py-0.5 rounded uppercase ${
                                                    SEV_COLOR[rule.severity] || 'text-slate-600 bg-slate-100'
                                                }`}
                                            >
                                                {rule.severity}
                                            </span>
                                        </div>
                                        <p className="text-[10px] text-slate-400 mt-0.5 truncate">
                                            {rule.owasp_category} · {rule.id}
                                        </p>
                                    </div>
                                    <button
                                        onClick={() => handleToggleRule(rule.id, rule.enabled)}
                                        className={`w-10 h-5 rounded-full relative flex-shrink-0 transition-colors ${
                                            rule.enabled ? 'bg-blue-600' : 'bg-slate-300'
                                        }`}
                                        title={rule.enabled ? 'Disable rule' : 'Enable rule'}
                                    >
                                        <div
                                            className="absolute top-0.5 w-4 h-4 bg-white rounded-full shadow-sm transition-all"
                                            style={{ left: rule.enabled ? '22px' : '2px' }}
                                        />
                                    </button>
                                </div>
                            ))}
                        </div>
                    </div>

                    {/* ===== TIER 2: AI Reasoning ===== */}
                    <div
                        className="bg-white p-6 rounded-2xl border border-slate-200 shadow-sm transition-all duration-300"
                        style={{ opacity: aiEnabled ? 1 : 0.6 }}
                    >
                        <div className="flex items-center justify-between mb-2">
                            <div>
                                <h3 className="font-bold text-slate-900">Tier 2: AI Reasoning (Phi-3.5)</h3>
                                <p className="text-xs text-slate-500 mt-1">
                                    Semantic analysis for zero-day prompt injections and ambiguous payloads.
                                </p>
                            </div>

                            <button
                                onClick={handleToggleAI}
                                disabled={toggling}
                                className={`w-12 h-6 rounded-full relative transition-colors duration-300 ${
                                    aiEnabled ? 'bg-blue-600' : 'bg-slate-200'
                                }`}
                            >
                                <div
                                    className="absolute top-1 w-4 h-4 bg-white rounded-full shadow-sm transition-all duration-300"
                                    style={{ left: aiEnabled ? '26px' : '4px' }}
                                />
                            </button>
                        </div>

                        {aiEnabled && !aiActive && (
                            <div className="flex items-center gap-2 text-[10px] font-bold text-blue-600 animate-pulse mt-3">
                                <Loader2 className="w-3 h-3 animate-spin" />
                                INITIALIZING GGUF TENSOR...
                            </div>
                        )}

                        <p className={getAIStatusClass()}>
                            {toggling ? 'Checking system capabilities...' : getAIStatusText()}
                        </p>
                    </div>

                    {/* ===== DATABASE & SESSION RESET ===== */}
                    <div className="bg-white p-6 rounded-2xl border border-rose-200 shadow-sm flex flex-wrap items-center justify-between gap-4">
                        <div>
                            <h3 className="font-bold text-rose-700">Database &amp; Account Reset</h3>
                            <p className="text-xs text-slate-500 mt-1">
                                Clears all registered users, API keys, and saved test history so you can register fresh.
                            </p>
                        </div>
                        <button
                            onClick={handleResetDatabase}
                            disabled={resetting}
                            className="px-4 py-2.5 bg-rose-600 text-white rounded-xl text-xs font-bold hover:bg-rose-700 flex items-center gap-2 disabled:opacity-50"
                        >
                            <RotateCcw className={`w-3.5 h-3.5 ${resetting ? 'animate-spin' : ''}`} />
                            {resetting ? 'Resetting...' : 'Reset Whole Database'}
                        </button>
                    </div>
                </div>
            </div>
        </div>
    )
}
