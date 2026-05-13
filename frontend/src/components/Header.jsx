/**
 * ============================================================
 * Header Component — Top Bar
 * ============================================================
 * 
 * Displays across the top of the dashboard:
 * 1. System status indicator (green dot + "Operational")
 * 2. Live UTC clock (updates every second)
 * 3. User name and avatar
 * 4. Logout button
 * 
 * Props:
 *   @param {object} userProfile - { name, picture, email }
 *   @param {function} onLogout - Called when logout is clicked
 * ============================================================
 */

import { useState, useEffect } from 'react'
import { User } from 'lucide-react'

export default function Header({ userProfile, onLogout }) {
    // Live UTC clock — updates every second
    const [clock, setClock] = useState('')

    useEffect(() => {
        const tick = () => {
            const now = new Date()
            setClock(now.toISOString().split('T')[1].split('.')[0] + ' UTC')
        }
        tick()
        const interval = setInterval(tick, 1000)
        return () => clearInterval(interval)
    }, [])

    // Display name: use profile name, or fallback to "Sentinel Admin"
    const displayName = userProfile?.name || 'Sentinel Admin'

    return (
        <header className="h-16 border-b border-slate-200 flex items-center justify-between px-8 bg-white/80 backdrop-blur-md z-40">
            {/* Left side: status + clock */}
            <div className="flex items-center gap-6">
                <div className="flex items-center gap-2">
                    <span className="w-2 h-2 rounded-full bg-emerald-500" />
                    <span className="text-[11px] font-semibold text-slate-600 uppercase tracking-tight">
                        Operational
                    </span>
                </div>
                <div className="h-4 w-[1px] bg-slate-200" />
                <span className="text-[11px] font-medium text-slate-400 uppercase tracking-tight">
                    {clock}
                </span>
            </div>

            {/* Right side: user info + logout */}
            <div className="flex items-center gap-4">
                <div className="flex items-center gap-3">
                    <span className="text-xs font-semibold text-slate-700">{displayName}</span>
                    <div className="w-8 h-8 rounded-full bg-slate-200 border-2 border-white flex items-center justify-center text-[10px] font-bold overflow-hidden">
                        {userProfile?.picture ? (
                            <img src={userProfile.picture} alt="avatar" className="w-full h-full object-cover" />
                        ) : (
                            <User className="w-4 h-4 text-slate-400" />
                        )}
                    </div>
                </div>
                <button
                    onClick={onLogout}
                    className="text-xs font-semibold text-slate-500 hover:text-slate-900 transition-colors"
                >
                    Logout
                </button>
            </div>
        </header>
    )
}
