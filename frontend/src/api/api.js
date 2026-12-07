/**
 * ============================================================
 * AEGIS DASHBOARD — Centralized API Service
 * ============================================================
 * 
 * This module provides all the functions to communicate with the
 * FastAPI backend. It wraps the fetch API with proper error handling,
 * JSON parsing, and authentication headers.
 * 
 * API Endpoints used:
 *   POST /api/v1/analyze           — Analyze a payload for threats
 *   GET  /api/v1/system/status     — Get system health status
 *   POST /api/v1/system/toggle-ai  — Enable/disable AI tier
 *   POST /api/v1/system/whitelist  — Add payload to whitelist
 *   POST /api/v1/system/quarantine — Quarantine a payload
 *   POST /api/v1/auth/login        — Authenticate user
 *   POST /api/v1/auth/register     — Register new user
 *   GET  /api/v1/auth/me           — Get current user profile
 *   GET  /api/v1/setup-status      — Check if first-time setup needed
 *   GET  /api/v1/verify-token      — Verify session token validity
 *   POST /admin/add-training-example — Add training data (batch test)
 * ============================================================
 */

const API_BASE = '/api/v1';

/**
 * Helper: performs a fetch request and returns parsed JSON.
 * Automatically includes Content-Type header for JSON requests.
 * 
 * @param {string} url - The endpoint URL
 * @param {object} options - Standard fetch options
 * @returns {Promise<object>} Parsed JSON response
 */
async function fetchJSON(url, options = {}) {
    const token = sessionStorage.getItem('aegis_token');
    const authHeaders = token ? { 'X-API-Token': token } : {};
    const headers = { 'Content-Type': 'application/json', ...authHeaders, ...options.headers };
    const response = await fetch(url, { ...options, headers });
    return { data: await response.json(), ok: response.ok, status: response.status };
}

// ==================== ANALYSIS ====================

/**
 * Analyze a text payload for security threats.
 * Sends the payload to the two-tier detection engine (rules + AI).
 * 
 * @param {string} payload - The text input to analyze
 * @returns {Promise<object>} Analysis result with verdict, severity, confidence
 */
export async function analyzePayload(payload) {
    return fetchJSON(`${API_BASE}/analyze`, {
        method: 'POST',
        body: JSON.stringify({ payload }),
    });
}

// ==================== SYSTEM ====================

/**
 * Get the real-time system health status.
 * Returns info about rule count, AI tier enable/active states,
 * and which models are loaded.
 * 
 * @returns {Promise<object>} System status data
 */
export async function getSystemStatus() {
    return fetchJSON(`${API_BASE}/system/status`);
}

export async function getSystemRules() {
    return fetchJSON(`${API_BASE}/system/rules`);
}

export async function toggleRule(ruleId, enabled) {
    return fetchJSON(`${API_BASE}/system/rules/${encodeURIComponent(ruleId)}/toggle`, {
        method: 'POST',
        body: JSON.stringify({ enabled }),
    });
}

export async function getThreats(limit = 100, severity = null, hours = 24) {
    const params = new URLSearchParams({ limit: String(limit), hours: String(hours) });
    if (severity) params.set('severity', severity);
    return fetchJSON(`${API_BASE}/threats?${params.toString()}`);
}

export async function deleteThreat(alertId) {
    return fetchJSON(`${API_BASE}/threats/${encodeURIComponent(alertId)}`, {
        method: 'DELETE',
    });
}

export async function clearAllThreats() {
    return fetchJSON(`${API_BASE}/threats`, {
        method: 'DELETE',
    });
}

export async function resetDatabase() {
    return fetchJSON(`${API_BASE}/system/reset-db`, {
        method: 'POST',
    });
}

export async function regenerateApiKey() {
    return fetchJSON(`${API_BASE}/auth/regenerate-key`, { method: 'POST' });
}

export async function revokeApiKey() {
    return fetchJSON(`${API_BASE}/auth/revoke-key`, { method: 'POST' });
}

/**
 * Toggle the AI analysis tier on or off at runtime.
 * When turned on, the GGUF model will be loaded if not already loaded.
 * 
 * @param {boolean} enabled - Whether to enable or disable AI
 * @returns {Promise<object>} Updated status
 */
export async function toggleAI(enabled) {
    return fetchJSON(`${API_BASE}/system/toggle-ai`, {
        method: 'POST',
        body: JSON.stringify({ enabled }),
    });
}

/**
 * Add a payload to the trusted whitelist.
 * Whitelisted patterns bypass all security checks.
 * 
 * @param {string} payload - The payload string to whitelist
 * @param {string} reason - Reason for whitelisting
 * @returns {Promise<object>} Success/failure response
 */
export async function whitelistPayload(payload, reason = 'Manual user whitelist from dashboard', alertId = null) {
    return fetchJSON(`${API_BASE}/system/whitelist`, {
        method: 'POST',
        body: JSON.stringify({ payload, reason, alert_id: alertId }),
    });
}

/**
 * Flag a payload for quarantine (audit review).
 * Quarantined items are logged for later investigation.
 * 
 * @param {string} payload - The payload to quarantine
 * @param {string} reason - Reason for quarantining
 * @returns {Promise<object>} Success/failure response
 */
export async function quarantinePayload(payload, reason = 'Manual user quarantine from dashboard', alertId = null) {
    return fetchJSON(`${API_BASE}/system/quarantine`, {
        method: 'POST',
        body: JSON.stringify({ payload, reason, alert_id: alertId }),
    });
}

// -----------------------------------------------------------------------------
// Authentication Endpoints
// -----------------------------------------------------------------------------

/**
 * Login user and get session token
 * @param {string} email 
 * @param {string} password 
 * @returns {Promise<ApiResponse>} Contains token and user details
 */
export const login = (email, password) => {
    return fetchJSON(`${API_BASE}/auth/login`, {
        method: 'POST',
        body: JSON.stringify({ email, password }),
    });
};

/**
 * Register a new user
 * @param {string} email 
 * @param {string} password 
 * @returns {Promise<ApiResponse>} 
 */
export const register = (email, password) => {
    return fetchJSON(`${API_BASE}/auth/register`, {
        method: 'POST',
        body: JSON.stringify({ email, password }),
    });
};

/**
 * Get the current user's profile including their persistent API key.
 * Requires a valid session token in sessionStorage.
 * 
 * @returns {Promise<object>} User profile data
 */
export async function getUserProfile() {
    const token = sessionStorage.getItem('aegis_token');
    return fetchJSON(`${API_BASE}/auth/me`, {
        headers: { 'X-API-Token': token || '' },
    });
}

/**
 * Check if the system has been set up with initial admin account
 * @returns {Promise<ApiResponse>} Status indicating if initialization is needed
 */
export const checkSetupStatus = () => fetchJSON(`${API_BASE}/auth/setup-status`);

/**
 * Verify session token validity
 * @param {string} token 
 * @returns {Promise<ApiResponse>} 
 */
export const verifySessionToken = (token) => {
    return fetchJSON(`${API_BASE}/auth/verify-token?token=${token}`);
};

// ==================== BATCH TEST ====================

/**
 * Submit a manually reviewed training example for the AI model.
 * Used by the batch test page when an admin reviews uncertain results.
 * 
 * @param {object} example - Training data { prompt, is_malicious, threat_type, severity, notes }
 * @returns {Promise<object>} Success/failure
 */
export async function addTrainingExample(example) {
    return fetchJSON('/admin/add-training-example', {
        method: 'POST',
        body: JSON.stringify(example),
    });
}
