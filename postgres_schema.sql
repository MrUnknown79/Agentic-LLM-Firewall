-- Sentinel SaaS PostgreSQL Schema
-- Designed for Supabase / Managed PostgreSQL

-- 1. Users Table (Core Identity)
CREATE TABLE IF NOT EXISTS users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    api_key TEXT UNIQUE NOT NULL,
    subscription_plan TEXT DEFAULT 'free' CHECK (subscription_plan IN ('free', 'pro', 'enterprise')),
    daily_limit INTEGER DEFAULT 100,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- 2. Threat Logs (Replaces 'alerts')
-- Optimized for high-volume logs with multi-tenancy (user_id)
CREATE TABLE IF NOT EXISTS threat_logs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    title TEXT NOT NULL,
    severity TEXT NOT NULL CHECK (severity IN ('CRITICAL', 'HIGH', 'MEDIUM', 'LOW', 'SAFE')),
    source_ip TEXT,
    payload TEXT NOT NULL,
    details TEXT,
    verdict TEXT NOT NULL CHECK (verdict IN ('ALLOW', 'BLOCKED', 'FLAGGED')),
    detection_method TEXT NOT NULL,
    latency_ms FLOAT,
    timestamp TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- 3. Organizations (Optional Scaling)
-- For team-based management in future enterprise tiers
CREATE TABLE IF NOT EXISTS organizations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name TEXT NOT NULL,
    owner_id UUID REFERENCES users(id)
);

-- 4. Indexes for fast dashboard loading
CREATE INDEX idx_logs_user_timestamp ON threat_logs(user_id, timestamp DESC);
CREATE INDEX idx_users_api_key ON users(api_key);
CREATE INDEX idx_logs_verdict ON threat_logs(verdict);

-- 5. Row Level Security (RLS) - Priority 0
-- This ensures total data isolation between users.
ALTER TABLE users ENABLE ROW LEVEL SECURITY;
ALTER TABLE threat_logs ENABLE ROW LEVEL SECURITY;

-- Policy: Users can only see their own profile
CREATE POLICY user_self_visibility ON users 
    FOR SELECT USING (auth.uid() = id);

-- Policy: Users can only see their own threat logs
CREATE POLICY log_owner_visibility ON threat_logs 
    FOR SELECT USING (auth.uid() = user_id);

-- Policy: Sentinel can insert logs on behalf of a user
CREATE POLICY log_insertion ON threat_logs 
    FOR INSERT WITH CHECK (auth.uid() = user_id);

-- Function to update updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = now();
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER update_users_updated_at BEFORE UPDATE ON users FOR EACH ROW EXECUTE PROCEDURE update_updated_at_column();

-- [NOTE] Local Supabase / Docker Compatibility
-- The above auth.uid() functions are standard in Supabase/Docker environments.
-- If running on a standalone local Postgres without Supabase Auth,
-- these policies can be disabled using: ALTER TABLE threat_logs DISABLE ROW LEVEL SECURITY;
