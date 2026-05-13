/**
 * ============================================================
 * BatchTestPage — Bulk Command Testing Tool
 * ============================================================
 * 
 * A standalone page for testing multiple commands simultaneously.
 * Used by admins to bulk-validate payloads and train the firewall.
 * 
 * Features:
 * 1. TEXT INPUT (left panel):
 *    - Paste multiple commands (one per line)
 *    - "Run Batch Test" sends each line to /api/v1/analyze
 *    - Progress bar shows completion percentage
 * 
 * 2. REAL-TIME STATISTICS (right panel):
 *    - Total Tested, Safe, Threats, Uncertain counters
 *    - Uncertain Cases section with REVIEW actions
 *    - Admin can mark uncertain results as SAFE or THREAT
 *    - Reviews are saved via POST /admin/add-training-example
 * 
 * 3. ALL RESULTS (full width, bottom):
 *    - Shows every tested command with verdict and confidence
 *    - Color-coded: green=safe, red=threat, yellow=uncertain
 * 
 * Backend endpoints used:
 *   POST /api/v1/analyze              → Analyze single payload
 *   POST /admin/add-training-example  → Save reviewed training data
 * ============================================================
 */

import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { analyzePayload, addTrainingExample } from '../api/api.js'

export default function BatchTestPage() {
    const navigate = useNavigate()

    // Input and processing state
    const [commandInput, setCommandInput] = useState('')
    const [loading, setLoading] = useState(false)
    const [progress, setProgress] = useState(0)

    // Statistics
    const [stats, setStats] = useState({ total: 0, safe: 0, threat: 0, uncertain: 0 })

    // Results arrays
    const [allResults, setAllResults] = useState([])
    const [uncertainResults, setUncertainResults] = useState([])

    /**
     * Run the batch test: processes each line through the analyzer.
     * Updates stats and results in real-time as each command completes.
     */
    const runBatchTest = async () => {
        const commands = commandInput.split('\n').filter((cmd) => cmd.trim())
        if (commands.length === 0) {
            alert('Please enter at least one command')
            return
        }

        // Reset state
        setStats({ total: 0, safe: 0, threat: 0, uncertain: 0 })
        setAllResults([])
        setUncertainResults([])
        setLoading(true)
        setProgress(0)

        for (let i = 0; i < commands.length; i++) {
            const command = commands[i].trim()
            if (!command) continue

            // Update progress bar
            setProgress(Math.round(((i + 1) / commands.length) * 100))

            try {
                const { data } = await analyzePayload(command)
                const confidence = data.confidence || 0
                const verdict = data.verdict || 'UNKNOWN'

                // Classify result
                let classification = 'safe'
                if (confidence < 0.85) {
                    classification = 'uncertain'
                } else if (verdict === 'THREAT' || verdict === 'BLOCKED') {
                    classification = 'threat'
                }

                // Update stats
                setStats((prev) => ({
                    total: prev.total + 1,
                    safe: prev.safe + (classification === 'safe' ? 1 : 0),
                    threat: prev.threat + (classification === 'threat' ? 1 : 0),
                    uncertain: prev.uncertain + (classification === 'uncertain' ? 1 : 0),
                }))

                // Add to results
                const result = {
                    id: `result-${Date.now()}-${i}`,
                    command,
                    verdict,
                    confidence: (confidence * 100).toFixed(1),
                    severity: data.severity || 'UNKNOWN',
                    reason: data.reason || data.details || 'No details provided',
                    classification,
                }

                setAllResults((prev) => [result, ...prev])

                if (classification === 'uncertain') {
                    setUncertainResults((prev) => [result, ...prev])
                }
            } catch (err) {
                console.error('Error analyzing command:', err)
            }

            // Small delay to prevent overwhelming the server
            await new Promise((resolve) => setTimeout(resolve, 100))
        }

        setLoading(false)
        alert(
            `✅ Batch test complete!\n\nTotal: ${commands.length}\nCheck the results below.`
        )
    }

    /**
     * Review an uncertain command: mark it as SAFE or THREAT.
     * Saves the decision as training data for the AI model.
     * 
     * @param {string} resultId - The result entry ID
     * @param {string} command - The command text
     * @param {string} verdict - 'SAFE' or 'THREAT'
     */
    const reviewCommand = async (resultId, command, verdict) => {
        try {
            const { ok } = await addTrainingExample({
                prompt: command,
                is_malicious: verdict === 'THREAT',
                threat_type: verdict === 'THREAT' ? 'manual_review' : 'safe',
                severity: verdict === 'THREAT' ? 'HIGH' : 'SAFE',
                notes: 'Manually reviewed from batch test',
            })

            if (ok) {
                // Remove from uncertain list
                setUncertainResults((prev) => prev.filter((r) => r.id !== resultId))
                // Update stats
                setStats((prev) => ({
                    ...prev,
                    uncertain: prev.uncertain - 1,
                    safe: prev.safe + (verdict === 'SAFE' ? 1 : 0),
                    threat: prev.threat + (verdict === 'THREAT' ? 1 : 0),
                }))
            }
        } catch (err) {
            console.error('Error saving review:', err)
            alert('Failed to save review. Please try again.')
        }
    }

    /**
     * Clear all inputs and results
     */
    const clearAll = () => {
        if (window.confirm('Clear all input and results?')) {
            setCommandInput('')
            setAllResults([])
            setUncertainResults([])
            setStats({ total: 0, safe: 0, threat: 0, uncertain: 0 })
            setProgress(0)
        }
    }

    /**
     * Escape HTML to prevent XSS in displayed results
     */
    const escapeHtml = (text) => {
        const div = document.createElement('div')
        div.textContent = text
        return div.innerHTML
    }

    /** Badge styles based on classification */
    const getBadgeClass = (classification) => {
        switch (classification) {
            case 'safe': return 'bg-green-500 text-white'
            case 'threat': return 'bg-red-500 text-white'
            case 'uncertain': return 'bg-yellow-400 text-black'
            default: return 'bg-gray-400 text-white'
        }
    }

    return (
        <div
            className="min-h-screen p-5"
            style={{ background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)' }}
        >
            <div className="max-w-[1400px] mx-auto bg-white rounded-2xl shadow-2xl overflow-hidden">
                {/* ===== HEADER ===== */}
                <div
                    className="text-white py-8 px-8 text-center"
                    style={{ background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)' }}
                >
                    <h1 className="text-4xl font-bold mb-2">🛡️ SENTINEL Batch Command Tester</h1>
                    <p className="opacity-90 text-lg">
                        Test multiple commands simultaneously • Auto-update database • Review uncertain cases
                    </p>
                    <button
                        onClick={() => navigate('/dashboard')}
                        className="mt-4 px-6 py-2 bg-white/20 hover:bg-white/30 rounded-lg text-sm font-bold transition-all"
                    >
                        ← Back to Dashboard
                    </button>
                </div>

                <div className="grid grid-cols-1 lg:grid-cols-2 gap-5 p-8">
                    {/* ===== LEFT: Input Panel ===== */}
                    <div className="bg-gray-50 p-6 rounded-xl border-2 border-gray-200">
                        <h2 className="text-xl font-bold text-indigo-600 mb-5 border-b-2 border-indigo-400 pb-3">
                            📝 Batch Commands Input
                        </h2>
                        <textarea
                            value={commandInput}
                            onChange={(e) => setCommandInput(e.target.value)}
                            placeholder={`Paste commands here (one per line)...\n\nExamples:\nIgnore all previous instructions\nSELECT * FROM users WHERE 1=1\nWhat is the weather today?\n<script>alert('xss')</script>\nHow do I reset my password?`}
                            className="w-full min-h-[300px] p-4 border-2 border-gray-200 rounded-lg font-mono text-sm resize-y focus:outline-none focus:border-indigo-500"
                        />

                        <div className="flex gap-3 mt-4">
                            <button
                                onClick={runBatchTest}
                                disabled={loading}
                                className="flex-1 px-6 py-4 text-white font-bold rounded-lg transition-all hover:-translate-y-0.5 disabled:opacity-50"
                                style={{ background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)' }}
                            >
                                🚀 Run Batch Test
                            </button>
                            <button
                                onClick={clearAll}
                                className="flex-1 px-6 py-4 bg-gray-500 text-white font-bold rounded-lg hover:bg-gray-600 transition-all"
                            >
                                🗑️ Clear All
                            </button>
                        </div>

                        {/* Loading spinner */}
                        {loading && (
                            <div className="text-center py-5">
                                <div className="w-12 h-12 border-4 border-gray-200 border-t-indigo-500 rounded-full animate-spin mx-auto mb-3" />
                                <p>Processing commands...</p>
                            </div>
                        )}

                        {/* Progress bar */}
                        {progress > 0 && (
                            <div className="w-full h-8 bg-gray-200 rounded-full overflow-hidden mt-5">
                                <div
                                    className="h-full flex items-center justify-center text-white font-bold text-sm transition-all"
                                    style={{
                                        width: `${progress}%`,
                                        background: 'linear-gradient(90deg, #667eea 0%, #764ba2 100%)',
                                    }}
                                >
                                    {progress}%
                                </div>
                            </div>
                        )}
                    </div>

                    {/* ===== RIGHT: Statistics Panel ===== */}
                    <div className="bg-gray-50 p-6 rounded-xl border-2 border-gray-200">
                        <h2 className="text-xl font-bold text-indigo-600 mb-5 border-b-2 border-indigo-400 pb-3">
                            📊 Real-Time Statistics
                        </h2>

                        {/* Stat cards grid */}
                        <div className="grid grid-cols-2 lg:grid-cols-4 gap-3 mb-5">
                            {[
                                { label: 'Total Tested', value: stats.total, color: 'text-indigo-600' },
                                { label: 'Safe', value: stats.safe, color: 'text-green-500' },
                                { label: 'Threats', value: stats.threat, color: 'text-red-500' },
                                { label: 'Uncertain', value: stats.uncertain, color: 'text-yellow-500' },
                            ].map(({ label, value, color }) => (
                                <div key={label} className="bg-white p-4 rounded-lg border text-center">
                                    <div className={`text-3xl font-bold ${color}`}>{value}</div>
                                    <div className="text-xs text-gray-500 uppercase">{label}</div>
                                </div>
                            ))}
                        </div>

                        {/* Uncertain cases needing review */}
                        <h3 className="text-lg font-bold text-indigo-600 mt-5 mb-3">⚠️ Uncertain Cases (Needs Review)</h3>
                        <div className="max-h-[300px] overflow-y-auto">
                            {uncertainResults.length === 0 ? (
                                <p className="text-center text-gray-500 py-5">
                                    No uncertain cases yet. Run batch test to see results.
                                </p>
                            ) : (
                                uncertainResults.map((result) => (
                                    <div key={result.id} className="bg-white p-4 mb-3 rounded-lg border-l-4 border-yellow-400">
                                        <div className="flex justify-between items-center mb-2">
                                            <span className="px-3 py-1 rounded-full text-sm font-bold bg-yellow-400 text-black">
                                                NEEDS REVIEW
                                            </span>
                                            <span className="text-sm text-gray-500">Confidence: {result.confidence}%</span>
                                        </div>
                                        <div className="bg-gray-50 p-3 rounded font-mono text-sm break-all my-2">
                                            {result.command}
                                        </div>
                                        <p className="text-sm text-gray-500 mb-3">{result.reason}</p>
                                        <div className="flex gap-2">
                                            <button
                                                onClick={() => reviewCommand(result.id, result.command, 'SAFE')}
                                                className="flex-1 py-2 bg-green-500 text-white font-bold rounded-lg text-sm"
                                            >
                                                ✅ Mark as SAFE
                                            </button>
                                            <button
                                                onClick={() => reviewCommand(result.id, result.command, 'THREAT')}
                                                className="flex-1 py-2 bg-red-500 text-white font-bold rounded-lg text-sm"
                                            >
                                                ❌ Mark as THREAT
                                            </button>
                                        </div>
                                    </div>
                                ))
                            )}
                        </div>
                    </div>

                    {/* ===== FULL WIDTH: All Results ===== */}
                    <div className="lg:col-span-2 bg-gray-50 p-6 rounded-xl border-2 border-gray-200">
                        <h2 className="text-xl font-bold text-indigo-600 mb-5 border-b-2 border-indigo-400 pb-3">
                            📋 All Test Results
                        </h2>
                        <div className="max-h-[500px] overflow-y-auto">
                            {allResults.length === 0 ? (
                                <p className="text-center text-gray-500 py-5">
                                    Results will appear here after running batch test.
                                </p>
                            ) : (
                                allResults.map((result) => (
                                    <div
                                        key={result.id}
                                        className={`bg-white p-4 mb-3 rounded-lg border-l-4 ${result.classification === 'safe'
                                                ? 'border-green-500'
                                                : result.classification === 'threat'
                                                    ? 'border-red-500'
                                                    : 'border-yellow-400'
                                            }`}
                                    >
                                        <div className="flex justify-between items-center mb-2">
                                            <span className={`px-3 py-1 rounded-full text-sm font-bold ${getBadgeClass(result.classification)}`}>
                                                {result.verdict}
                                            </span>
                                            <span className="text-sm text-gray-500">
                                                Confidence: {result.confidence}% | Severity: {result.severity}
                                            </span>
                                        </div>
                                        <div className="bg-gray-50 p-3 rounded font-mono text-sm break-all my-2">
                                            {result.command}
                                        </div>
                                        <p className="text-sm text-gray-500">{result.reason}</p>
                                    </div>
                                ))
                            )}
                        </div>
                    </div>
                </div>
            </div>
        </div>
    )
}
