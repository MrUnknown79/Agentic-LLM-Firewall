/**
 * ============================================================
 * Toast Component — Notification Popup
 * ============================================================
 * 
 * Displays a brief notification message at the bottom-right
 * of the screen. Used for success/error feedback after actions
 * like whitelisting, quarantining, or analysis.
 * 
 * Props:
 *   @param {string} message - The text to display
 *   @param {string} type - 'success' (green) or 'error' (red)
 *   @param {function} onClose - Called when toast should be removed
 * 
 * Auto-dismisses after 3 seconds.
 * ============================================================
 */

import { useEffect } from 'react'

export default function Toast({ message, type = 'success', onClose }) {
    // Auto-dismiss after 3 seconds
    useEffect(() => {
        const timer = setTimeout(() => {
            onClose?.()
        }, 3000)
        return () => clearTimeout(timer)
    }, [onClose])

    return (
        <div
            className={`fixed bottom-8 right-8 px-6 py-3 rounded-xl text-white font-bold text-xs uppercase tracking-widest shadow-2xl z-[100] transition-transform duration-300 ${type === 'success' ? 'bg-emerald-500' : 'bg-rose-500'
                }`}
        >
            {message}
        </div>
    )
}
