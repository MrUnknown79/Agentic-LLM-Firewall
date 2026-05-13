/**
 * ============================================================
 * LoginPage — Authentication Page
 * ============================================================
 * 
 * Full-page login/register form with a dark glassmorphism theme.
 * 
 * Features:
 * - Tab switching between "Sign In" and "Register" modes
 * - Password visibility toggle (eye icon)
 * - Auto-detects first-time setup: if no users exist, shows Register
 * - On login success: stores token in sessionStorage, redirects to /dashboard
 * - On register success: shows success message, switches to login tab
 * - Validates inputs before submitting
 * 
 * Backend endpoints used:
 *   POST /api/v1/login         → { token, email }
 *   POST /api/v1/register      → { message, email }
 *   GET  /api/v1/setup-status  → { initialized: bool }
 *   GET  /api/v1/verify-token  → { valid: bool }
 * ============================================================
 */

import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { ShieldCheck, Mail, Lock, Eye, EyeOff } from 'lucide-react'
import { login, register, checkSetupStatus, verifySessionToken } from '../api/api.js'

export default function LoginPage() {
    const navigate = useNavigate()

    // Which tab is active: 'login' or 'register'
    const [activeTab, setActiveTab] = useState('login')

    // Form fields
    const [email, setEmail] = useState('')
    const [password, setPassword] = useState('')
    const [showPassword, setShowPassword] = useState(false)

    // UI feedback message
    const [message, setMessage] = useState(null) // { text, type: 'error'|'success'|'info' }

    /**
     * On page load:
     * 1. Check if user already has a valid token → redirect to dashboard
     * 2. Check if system is initialized → show register tab if first run
     */
    useEffect(() => {
        const init = async () => {
            // 1. Check existing session
            const token = sessionStorage.getItem('sentinel_token')
            if (token) {
                try {
                    const { data } = await verifySessionToken(token)
                    if (data.valid) {
                        navigate('/dashboard')
                        return
                    }
                } catch {
                    sessionStorage.removeItem('sentinel_token')
                }
            }

            // 2. Smart setup check — auto-show Register if no users exist
            try {
                const { data } = await checkSetupStatus()
                if (!data.initialized) {
                    setActiveTab('register')
                }
            } catch {
                // If setup check fails, default to login
            }
        }
        init()
    }, [navigate])

    /**
     * Handle form submission for both login and register.
     * Calls the appropriate API endpoint based on active tab.
     */
    const handleSubmit = async () => {
        if (!email || !password) {
            setMessage({ text: 'Email and password required', type: 'error' })
            return
        }

        setMessage({ text: 'Processing...', type: 'info' })

        try {
            if (activeTab === 'login') {
                // Login flow
                const { data, ok } = await login(email, password)
                if (ok) {
                    sessionStorage.setItem('sentinel_token', data.token)
                    sessionStorage.setItem('sentinel_email', email)
                    navigate('/dashboard')
                } else {
                    setMessage({ text: data.detail || 'Authentication failed', type: 'error' })
                }
            } else {
                // Register flow
                const { data, ok } = await register(email, password)
                if (ok) {
                    setMessage({ text: 'Registration successful! Please login.', type: 'success' })
                    setTimeout(() => {
                        setActiveTab('login')
                        setPassword('')
                    }, 1500)
                } else {
                    setMessage({ text: data.detail || 'Registration failed', type: 'error' })
                }
            }
        } catch (e) {
            setMessage({ text: 'Connection error - check server', type: 'error' })
        }
    }

    /**
     * Handle Enter key press in password field → submit
     */
    const handleKeyDown = (e) => {
        if (e.key === 'Enter') handleSubmit()
    }

    return (
        <div className="dark-theme min-h-screen flex items-center justify-center overflow-hidden"
            style={{
                backgroundColor: '#0a0e1a',
                backgroundImage: 'radial-gradient(#1e293b 1px, transparent 1px)',
                backgroundSize: '40px 40px',
            }}
        >
            <div className="login-glass w-full max-w-md rounded-3xl shadow-2xl relative overflow-hidden flex flex-col">
                {/* Decorative gradient blurs */}
                <div className="absolute -top-24 -right-24 w-48 h-48 bg-blue-500 opacity-10 rounded-full blur-3xl" />
                <div className="absolute -bottom-24 -left-24 w-48 h-48 bg-purple-600 opacity-10 rounded-full blur-3xl" />

                {/* ===== TAB SWITCHES ===== */}
                <div className="flex border-b border-slate-700 relative z-10">
                    {['login', 'register'].map((tab) => (
                        <button
                            key={tab}
                            onClick={() => { setActiveTab(tab); setMessage(null) }}
                            className={`flex-1 py-5 text-sm font-bold uppercase tracking-widest transition-all ${activeTab === tab
                                ? 'text-blue-500 border-b-2 border-blue-500 bg-slate-800/50'
                                : 'text-slate-500 border-b-2 border-transparent hover:bg-slate-800/30'
                                }`}
                        >
                            {tab === 'login' ? 'Sign In' : 'Register'}
                        </button>
                    ))}
                </div>

                {/* ===== FORM CONTENT ===== */}
                <div className="p-10 space-y-8 relative z-10">
                    {/* Icon + Title */}
                    <div className="text-center">
                        <div className="w-16 h-16 bg-slate-800 mx-auto flex items-center justify-center rounded-2xl shadow-inner mb-4 border border-slate-700">
                            <ShieldCheck className="text-blue-500 w-8 h-8" />
                        </div>
                        <h2 className="text-2xl font-bold tracking-tight text-white">
                            {activeTab === 'login' ? 'Welcome Back' : 'Create Account'}
                        </h2>
                        <p className="text-slate-400 mt-2 text-sm">
                            {activeTab === 'login'
                                ? 'Sign in to access Sentinel Dashboard'
                                : 'Register for secure access'}
                        </p>
                    </div>

                    {/* Form Fields */}
                    <div className="space-y-5">
                        {/* Email input */}
                        <div className="relative group">
                            <Mail className="absolute left-4 top-1/2 -translate-y-1/2 w-5 h-5 text-slate-500 group-focus-within:text-blue-500 transition-colors z-20" />
                            <input
                                type="email"
                                placeholder="Email Address"
                                value={email}
                                onChange={(e) => setEmail(e.target.value)}
                                className="w-full bg-slate-800 border border-slate-700 rounded-xl pl-12 pr-4 py-4 text-sm text-white placeholder-slate-500 focus:border-blue-500 outline-none transition-all"
                            />
                        </div>

                        {/* Password input with toggle */}
                        <div className="relative group">
                            <Lock className="absolute left-4 top-1/2 -translate-y-1/2 w-5 h-5 text-slate-500 group-focus-within:text-blue-500 transition-colors z-20" />
                            <input
                                type={showPassword ? 'text' : 'password'}
                                placeholder="Password"
                                value={password}
                                onChange={(e) => setPassword(e.target.value)}
                                onKeyDown={handleKeyDown}
                                className="w-full bg-slate-800 border border-slate-700 rounded-xl pl-12 pr-12 py-4 text-sm text-white placeholder-slate-500 focus:border-blue-500 outline-none transition-all"
                            />
                            <button
                                type="button"
                                onClick={() => setShowPassword(!showPassword)}
                                className="absolute right-4 top-1/2 -translate-y-1/2 text-slate-500 hover:text-white transition-colors z-20 p-1"
                            >
                                {showPassword ? <EyeOff className="w-5 h-5" /> : <Eye className="w-5 h-5" />}
                            </button>
                        </div>

                        {/* Submit button */}
                        <button
                            onClick={handleSubmit}
                            className="w-full bg-blue-600 hover:bg-blue-700 text-white py-4 rounded-xl text-sm uppercase font-bold tracking-widest shadow-lg mt-2 transition-all hover:-translate-y-0.5 hover:shadow-blue-500/30"
                        >
                            {activeTab === 'login' ? 'Sign In' : 'Register'}
                        </button>

                        {/* Feedback message */}
                        {message && (
                            <div className={`p-4 rounded-xl text-xs font-bold text-center uppercase tracking-wide border transition-all ${message.type === 'error'
                                ? 'bg-red-500/10 text-red-400 border-red-500/30'
                                : message.type === 'success'
                                    ? 'bg-green-500/10 text-green-400 border-green-500/30'
                                    : 'bg-blue-500/10 text-blue-400 border-blue-500/30'
                                }`}>
                                {typeof message.text === 'object' ? JSON.stringify(message.text) : message.text}
                            </div>
                        )}
                    </div>
                </div>

                {/* Footer branding */}
                <div className="p-5 bg-slate-900 border-t border-slate-700 text-center">
                    <p className="text-[10px] text-slate-600 font-bold uppercase tracking-[0.2em] opacity-60">
                        Sentinel Secure Systems
                    </p>
                </div>
            </div>
        </div>
    )
}
