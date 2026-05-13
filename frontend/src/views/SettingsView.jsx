/**
 * ============================================================
 * SettingsView — Rule Engine & AI Configuration
 * ============================================================
 * 
 * Displays the two-tier security configuration:
 * 
 * TIER 1: Rule-Based Detection (always enabled)
 *   Shows the 4 rule categories with their status:
 *   - SQL Injection: Enabled
 *   - Cross-Site Scripting (XSS): Enabled
 *   - Command Injection: Enabled
 *   - Jailbreak Detection: Enabled
 * 
 * TIER 2: AI Reasoning (Phi-3.5)
 *   - Toggle switch to enable/disable AI analysis at runtime
 *   - Shows loading state while model initializes
 *   - Displays model status: LOADED, MISSING, or DISABLED
 *   - Calls POST /api/v1/system/toggle-ai when toggled
 * 
 * Props:
 *   @param {object}   systemStatus  - From /api/v1/system/status
 *   @param {function} onStatusChange - Callback to update parent state
 * ============================================================
 */

import { useState } from 'react'
import { Loader2 } from 'lucide-react'
import { toggleAI, getSystemStatus } from '../api/api.js'

export default function SettingsView({ systemStatus, onStatusChange }) {
    const [toggling, setToggling] = useState(false)

    // Current AI state from backend
    const aiEnabled = systemStatus?.tier2_ai_enabled || false
    const aiActive = systemStatus?.tier2_ai_active || false
    const primaryModel = systemStatus?.primary_model || 'MISSING'

    /**
     * Toggle the AI tier on/off.
     * Sends request to backend, then refreshes system status.
     */
    const handleToggleAI = async () => {
        setToggling(true)
        try {
            await toggleAI(!aiEnabled)
            // Refresh status after toggle
            const { data } = await getSystemStatus()
            onStatusChange(data)
        } catch (err) {
            console.error('Toggle failed:', err)
        } finally {
            setToggling(false)
        }
    }

    /**
     * Determine the AI model status message shown below the toggle
     */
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

    /** Static rule categories — these are always enabled */
    const ruleCategories = [
        'SQL Injection',
        'Cross-Site Scripting (XSS)',
        'Command Injection',
        'Jailbreak Detection',
    ]

    return (
        <div className="flex-grow p-8 overflow-y-auto custom-scroll">
            <div className="max-w-4xl mx-auto">
                <h2 className="text-2xl font-bold text-slate-900 mb-8">Rule Engine Settings</h2>

                <div className="space-y-6">
                    {/* ===== TIER 1: Rule-Based Detection ===== */}
                    <div className="bg-white p-6 rounded-2xl border border-slate-200 shadow-sm">
                        <div className="flex items-center justify-between mb-6">
                            <div>
                                <h3 className="font-bold text-slate-900">Tier 1: Rule-Based Detection</h3>
                                <p className="text-xs text-slate-500 mt-1">
                                    Foundational pattern matching for known exploits.
                                </p>
                            </div>
                            {/* Always-on toggle (visual only) */}
                            <div className="w-12 h-6 bg-blue-600 rounded-full relative cursor-default">
                                <div className="absolute right-1 top-1 w-4 h-4 bg-white rounded-full" />
                            </div>
                        </div>

                        {/* Rule category cards */}
                        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                            {ruleCategories.map((rule) => (
                                <div
                                    key={rule}
                                    className="p-4 bg-slate-50 rounded-xl border border-slate-100 flex items-center justify-between"
                                >
                                    <span className="text-sm font-medium text-slate-700">{rule}</span>
                                    <span className="text-[10px] font-bold text-emerald-600 bg-emerald-50 px-2 py-0.5 rounded">
                                        Enabled
                                    </span>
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
                                    Advanced semantic analysis for zero-day threats.
                                </p>
                            </div>

                            {/* AI toggle switch */}
                            <button
                                onClick={handleToggleAI}
                                disabled={toggling}
                                className={`w-12 h-6 rounded-full relative transition-colors duration-300 ${aiEnabled ? 'bg-blue-600' : 'bg-slate-200'
                                    }`}
                            >
                                <div
                                    className="absolute top-1 w-4 h-4 bg-white rounded-full shadow-sm transition-all duration-300"
                                    style={{ left: aiEnabled ? '26px' : '4px' }}
                                />
                            </button>
                        </div>

                        {/* Loading indicator (shown while model is initializing) */}
                        {aiEnabled && !aiActive && (
                            <div className="flex items-center gap-2 text-[10px] font-bold text-blue-600 animate-pulse mt-3">
                                <Loader2 className="w-3 h-3 animate-spin" />
                                INITIALIZING GGUF TENSOR...
                            </div>
                        )}

                        {/* Model status message */}
                        <p className={getAIStatusClass()}>
                            {toggling ? 'Checking system capabilities...' : getAIStatusText()}
                        </p>
                    </div>
                </div>
            </div>
        </div>
    )
}
