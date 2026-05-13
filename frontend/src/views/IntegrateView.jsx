/**
 * ============================================================
 * IntegrateView — API Integration Guide
 * ============================================================
 * 
 * Shows users how to integrate the Sentinel firewall with
 * external applications (n8n workflows, Python scripts, etc.)
 * 
 * Contains:
 * 1. Persistent API Key display (blurred by default, click to reveal)
 *    - Copy to clipboard button
 * 2. Quick Integration Guide with code examples:
 *    - Method, URL, Headers, Body format
 * 3. Link to full documentation
 * 
 * The API key is fetched from the user profile endpoint.
 * If no key is available, shows a placeholder.
 * ============================================================
 */

import { useState, useEffect } from 'react'
import { ExternalLink } from 'lucide-react'
import { getUserProfile } from '../api/api.js'

export default function IntegrateView() {
    const [apiKey, setApiKey] = useState('sk_live_********************************')
    const [revealed, setRevealed] = useState(false)

    /**
     * Fetch the user's persistent API key from /api/v1/auth/me
     */
    useEffect(() => {
        const fetchKey = async () => {
            try {
                const { data, ok } = await getUserProfile()
                if (ok && data.api_key) {
                    setApiKey(data.api_key)
                }
            } catch {
                // Keep placeholder if fetch fails
            }
        }
        fetchKey()
    }, [])

    /**
     * Copy API key to clipboard
     */
    const copyApiKey = () => {
        navigator.clipboard.writeText(apiKey)
        alert('API Key copied to clipboard!')
    }

    return (
        <div className="flex-grow p-8 overflow-y-auto custom-scroll">
            <div className="max-w-4xl mx-auto space-y-8">
                {/* Page Header */}
                <div>
                    <h2 className="text-2xl font-bold text-slate-900">API Integration</h2>
                    <p className="text-sm text-slate-500">
                        Connect Sentinel to your n8n workflows, Python scripts, or custom LLM applications.
                    </p>
                </div>

                <div className="bg-white p-8 rounded-2xl border border-slate-200 shadow-sm space-y-6">
                    {/* ===== API KEY SECTION ===== */}
                    <section>
                        <label className="text-[10px] font-bold text-slate-400 uppercase tracking-widest block mb-4">
                            Your Persistent API Key
                        </label>
                        <div className="flex gap-4">
                            <div className="flex-grow bg-slate-50 border border-slate-200 rounded-xl px-5 py-3 font-mono text-sm text-slate-600 flex items-center justify-between">
                                <span
                                    onClick={() => setRevealed(!revealed)}
                                    className={`cursor-pointer transition-all ${revealed ? '' : 'blur-sm hover:blur-none'}`}
                                >
                                    {apiKey}
                                </span>
                                <button
                                    onClick={copyApiKey}
                                    className="text-blue-500 hover:text-blue-700 font-bold text-xs ml-4"
                                >
                                    COPY KEY
                                </button>
                            </div>
                        </div>
                        <p className="text-[10px] text-slate-400 mt-3 font-medium">
                            Keep this key secret. It provides permanent access to the firewall from external workflows.
                        </p>
                    </section>

                    <div className="h-[1px] w-full bg-slate-100" />

                    {/* ===== INTEGRATION GUIDE ===== */}
                    <section className="space-y-4">
                        <label className="text-[10px] font-bold text-slate-400 uppercase tracking-widest block">
                            Quick Integration Guide
                        </label>

                        {/* Code block with integration example */}
                        <div className="bg-slate-900 rounded-xl p-6 font-mono text-[11px] text-slate-300 leading-relaxed overflow-x-auto">
                            <p className="text-emerald-400 mb-2"># Integrate with n8n (HTTP Request Node)</p>
                            <p>
                                <span className="text-rose-400">Method:</span> POST
                            </p>
                            <p>
                                <span className="text-rose-400">URL:</span>{' '}
                                <span>http://localhost:8000/api/v1/analyze</span>
                            </p>
                            <p>
                                <span className="text-rose-400">Headers:</span>
                            </p>
                            <p>&nbsp;&nbsp;X-API-Key: YOUR_PERSISTENT_KEY</p>
                            <p>
                                <span className="text-rose-400">Body (JSON):</span>
                            </p>
                            <p>&nbsp;&nbsp;{'{ "payload": "User input text here" }'}</p>
                        </div>

                        <a
                            href="#"
                            className="inline-flex items-center gap-2 text-xs font-bold text-blue-500 hover:underline"
                        >
                            <ExternalLink className="w-3 h-3" />
                            View Full Documentation
                        </a>
                    </section>
                </div>
            </div>
        </div>
    )
}
