/**
 * ============================================================
 * SENTINEL DASHBOARD — React Entry Point
 * ============================================================
 * 
 * This is the root entry point of the React application.
 * It renders the <App /> component into the DOM's #root element.
 * 
 * Global styles are imported here so they apply to the entire app.
 * ============================================================
 */

import React from 'react'
import ReactDOM from 'react-dom/client'
import App from './App.jsx'
import './index.css'

ReactDOM.createRoot(document.getElementById('root')).render(
    <React.StrictMode>
        <App />
    </React.StrictMode>,
)
