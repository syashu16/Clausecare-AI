-- ClauseCare Database Schema - Initial Migration
-- PostgreSQL (Supabase) Schema for ClauseCare AI Platform
-- Follows SRS/SDS specifications with UUID PKs, JSONB metadata, and full-text search

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_trgm"; -- for full-text search

-- ============================================================================
-- USERS TABLE
-- ============================================================================
CREATE TABLE IF NOT EXISTS users (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255),
    full_name VARCHAR(255),
    role VARCHAR(50) DEFAULT 'user' CHECK (role IN ('user', 'admin', 'analyst')),
    organization VARCHAR(255),
    is_active BOOLEAN DEFAULT TRUE,
    email_verified BOOLEAN DEFAULT FALSE,
    auth_provider VARCHAR(50) DEFAULT 'email' CHECK (auth_provider IN ('email', 'google', 'microsoft', 'supabase')),
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    last_login_at TIMESTAMP WITH TIME ZONE
);

-- Indexes for users
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_role ON users(role);
CREATE INDEX idx_users_organization ON users(organization);
CREATE INDEX idx_users_created_at ON users(created_at);

-- ============================================================================
-- SESSIONS TABLE
-- ============================================================================
CREATE TABLE IF NOT EXISTS sessions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    token_hash VARCHAR(255) UNIQUE NOT NULL,
    ip_address VARCHAR(45),
    user_agent TEXT,
    expires_at TIMESTAMP WITH TIME ZONE NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    last_activity_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Indexes for sessions
CREATE INDEX idx_sessions_user_id ON sessions(user_id);
CREATE INDEX idx_sessions_token_hash ON sessions(token_hash);
CREATE INDEX idx_sessions_expires_at ON sessions(expires_at);

-- ============================================================================
-- DOCUMENTS TABLE
-- ============================================================================
CREATE TABLE IF NOT EXISTS documents (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    filename VARCHAR(500) NOT NULL,
    original_filename VARCHAR(500) NOT NULL,
    file_path TEXT NOT NULL, -- Supabase bucket path or local path
    file_size BIGINT,
    mime_type VARCHAR(100),
    file_hash VARCHAR(64), -- SHA-256 hash for deduplication
    
    -- Document metadata
    document_type VARCHAR(100), -- contract, policy, agreement, etc.
    language VARCHAR(10) DEFAULT 'en',
    page_count INTEGER,
    word_count INTEGER,
    
    -- Processing status
    status VARCHAR(50) DEFAULT 'uploaded' CHECK (status IN ('uploaded', 'processing', 'completed', 'failed', 'archived')),
    processing_started_at TIMESTAMP WITH TIME ZONE,
    processing_completed_at TIMESTAMP WITH TIME ZONE,
    processing_error TEXT,
    
    -- Extracted content
    extracted_text TEXT,
    ocr_applied BOOLEAN DEFAULT FALSE,
    
    -- Analysis results
    overall_risk_score DECIMAL(5,2), -- 0.00 to 100.00
    risk_level VARCHAR(20) CHECK (risk_level IN ('low', 'medium', 'high', 'critical')),
    
    -- Metadata and versioning
    metadata JSONB DEFAULT '{}', -- Custom metadata, tags, classifications
    version INTEGER DEFAULT 1,
    parent_document_id UUID REFERENCES documents(id) ON DELETE SET NULL,
    
    -- Timestamps
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    deleted_at TIMESTAMP WITH TIME ZONE -- Soft delete
);

-- Indexes for documents
CREATE INDEX idx_documents_user_id ON documents(user_id);
CREATE INDEX idx_documents_status ON documents(status);
CREATE INDEX idx_documents_document_type ON documents(document_type);
CREATE INDEX idx_documents_file_hash ON documents(file_hash);
CREATE INDEX idx_documents_created_at ON documents(created_at DESC);
CREATE INDEX idx_documents_risk_level ON documents(risk_level);
CREATE INDEX idx_documents_metadata ON documents USING gin(metadata);

-- Full-text search on extracted text
CREATE INDEX idx_documents_extracted_text_fts ON documents USING gin(to_tsvector('english', extracted_text));

-- ============================================================================
-- CLAUSES TABLE
-- ============================================================================
CREATE TABLE IF NOT EXISTS clauses (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    document_id UUID REFERENCES documents(id) ON DELETE CASCADE,
    
    -- Clause content
    clause_text TEXT NOT NULL,
    clause_number VARCHAR(50), -- e.g., "3.1.4"
    clause_type VARCHAR(100), -- payment, liability, termination, etc.
    section_name VARCHAR(255),
    
    -- Position in document
    page_number INTEGER,
    paragraph_number INTEGER,
    start_position INTEGER,
    end_position INTEGER,
    
    -- Analysis results
    risk_score DECIMAL(5,2),
    risk_level VARCHAR(20) CHECK (risk_level IN ('low', 'medium', 'high', 'critical')),
    risk_categories TEXT[], -- Array of risk types
    
    -- Embeddings reference
    embedding_id VARCHAR(255), -- Reference to Chroma vector ID
    embedding_status VARCHAR(50) DEFAULT 'pending' CHECK (embedding_status IN ('pending', 'processing', 'completed', 'failed')),
    
    -- Metadata
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Indexes for clauses
CREATE INDEX idx_clauses_document_id ON clauses(document_id);
CREATE INDEX idx_clauses_clause_type ON clauses(clause_type);
CREATE INDEX idx_clauses_risk_level ON clauses(risk_level);
CREATE INDEX idx_clauses_embedding_status ON clauses(embedding_status);
CREATE INDEX idx_clauses_created_at ON clauses(created_at);
CREATE INDEX idx_clauses_metadata ON clauses USING gin(metadata);

-- Full-text search on clause text
CREATE INDEX idx_clauses_text_fts ON clauses USING gin(to_tsvector('english', clause_text));

-- ============================================================================
-- RISK_ASSESSMENTS TABLE
-- ============================================================================
CREATE TABLE IF NOT EXISTS risk_assessments (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    document_id UUID REFERENCES documents(id) ON DELETE CASCADE,
    clause_id UUID REFERENCES clauses(id) ON DELETE CASCADE,
    
    -- Risk details
    risk_type VARCHAR(100) NOT NULL, -- liability, compliance, financial, operational, etc.
    risk_category VARCHAR(100),
    severity VARCHAR(20) CHECK (severity IN ('low', 'medium', 'high', 'critical')),
    confidence_score DECIMAL(5,2), -- 0.00 to 100.00
    
    -- Risk description
    risk_title VARCHAR(255),
    risk_description TEXT,
    affected_clause_text TEXT,
    
    -- Model information
    model_name VARCHAR(100), -- e.g., 'rule-based-v1', 'legal-bert-v2'
    model_version VARCHAR(50),
    
    -- SHAP explanation (as per SRS)
    shap_values JSONB, -- Feature importance scores
    explanation JSONB, -- Detailed explanation with contributing factors
    
    -- Recommendations
    mitigation_suggestions TEXT[],
    alternative_clauses TEXT[],
    
    -- Metadata
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Indexes for risk_assessments
CREATE INDEX idx_risk_assessments_document_id ON risk_assessments(document_id);
CREATE INDEX idx_risk_assessments_clause_id ON risk_assessments(clause_id);
CREATE INDEX idx_risk_assessments_risk_type ON risk_assessments(risk_type);
CREATE INDEX idx_risk_assessments_severity ON risk_assessments(severity);
CREATE INDEX idx_risk_assessments_created_at ON risk_assessments(created_at DESC);
CREATE INDEX idx_risk_assessments_shap_values ON risk_assessments USING gin(shap_values);
CREATE INDEX idx_risk_assessments_explanation ON risk_assessments USING gin(explanation);

-- ============================================================================
-- QA_HISTORY TABLE
-- ============================================================================
CREATE TABLE IF NOT EXISTS qa_history (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    document_id UUID REFERENCES documents(id) ON DELETE SET NULL,
    session_id VARCHAR(255), -- For grouping related Q&A
    
    -- Question and answer
    question TEXT NOT NULL,
    answer TEXT NOT NULL,
    
    -- RAG retrieval information
    source_chunks JSONB, -- Array of retrieved chunk IDs and metadata
    chunk_ids UUID[], -- References to clause IDs used
    relevance_scores DECIMAL(5,2)[],
    retrieval_method VARCHAR(50), -- 'dense', 'sparse', 'hybrid'
    
    -- Generation metadata
    model_name VARCHAR(100), -- e.g., 'llama2', 'llama3'
    generation_time_ms INTEGER,
    tokens_used INTEGER,
    
    -- Quality metrics
    confidence_score DECIMAL(5,2),
    user_feedback INTEGER CHECK (user_feedback IN (-1, 0, 1)), -- thumbs down, neutral, thumbs up
    user_feedback_text TEXT,
    
    -- Metadata
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Indexes for qa_history
CREATE INDEX idx_qa_history_user_id ON qa_history(user_id);
CREATE INDEX idx_qa_history_document_id ON qa_history(document_id);
CREATE INDEX idx_qa_history_session_id ON qa_history(session_id);
CREATE INDEX idx_qa_history_created_at ON qa_history(created_at DESC);
CREATE INDEX idx_qa_history_source_chunks ON qa_history USING gin(source_chunks);

-- Full-text search on questions and answers
CREATE INDEX idx_qa_history_question_fts ON qa_history USING gin(to_tsvector('english', question));
CREATE INDEX idx_qa_history_answer_fts ON qa_history USING gin(to_tsvector('english', answer));

-- ============================================================================
-- ANNOTATIONS TABLE (for user markup and comments)
-- ============================================================================
CREATE TABLE IF NOT EXISTS annotations (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    document_id UUID REFERENCES documents(id) ON DELETE CASCADE,
    clause_id UUID REFERENCES clauses(id) ON DELETE SET NULL,
    
    -- Annotation content
    annotation_type VARCHAR(50) CHECK (annotation_type IN ('comment', 'highlight', 'flag', 'note')),
    annotation_text TEXT,
    annotation_color VARCHAR(20),
    
    -- Position information
    start_position INTEGER,
    end_position INTEGER,
    page_number INTEGER,
    
    -- Tags and metadata
    tags TEXT[],
    is_resolved BOOLEAN DEFAULT FALSE,
    resolved_by UUID REFERENCES users(id) ON DELETE SET NULL,
    resolved_at TIMESTAMP WITH TIME ZONE,
    
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Indexes for annotations
CREATE INDEX idx_annotations_user_id ON annotations(user_id);
CREATE INDEX idx_annotations_document_id ON annotations(document_id);
CREATE INDEX idx_annotations_clause_id ON annotations(clause_id);
CREATE INDEX idx_annotations_type ON annotations(annotation_type);
CREATE INDEX idx_annotations_created_at ON annotations(created_at DESC);

-- ============================================================================
-- PROCESSING_JOBS TABLE (for async background processing)
-- ============================================================================
CREATE TABLE IF NOT EXISTS processing_jobs (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    job_type VARCHAR(100) NOT NULL, -- 'document_processing', 'embedding_generation', 'risk_assessment'
    document_id UUID REFERENCES documents(id) ON DELETE CASCADE,
    
    status VARCHAR(50) DEFAULT 'pending' CHECK (status IN ('pending', 'processing', 'completed', 'failed', 'cancelled')),
    progress INTEGER DEFAULT 0 CHECK (progress >= 0 AND progress <= 100),
    
    -- Job execution details
    started_at TIMESTAMP WITH TIME ZONE,
    completed_at TIMESTAMP WITH TIME ZONE,
    error_message TEXT,
    retry_count INTEGER DEFAULT 0,
    max_retries INTEGER DEFAULT 3,
    
    -- Job parameters and results
    job_params JSONB DEFAULT '{}',
    job_results JSONB DEFAULT '{}',
    
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Indexes for processing_jobs
CREATE INDEX idx_processing_jobs_document_id ON processing_jobs(document_id);
CREATE INDEX idx_processing_jobs_status ON processing_jobs(status);
CREATE INDEX idx_processing_jobs_job_type ON processing_jobs(job_type);
CREATE INDEX idx_processing_jobs_created_at ON processing_jobs(created_at DESC);

-- ============================================================================
-- AUDIT_LOGS TABLE (for compliance and tracking)
-- ============================================================================
CREATE TABLE IF NOT EXISTS audit_logs (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID REFERENCES users(id) ON DELETE SET NULL,
    
    action VARCHAR(100) NOT NULL, -- 'upload', 'delete', 'update', 'view', etc.
    resource_type VARCHAR(50), -- 'document', 'clause', 'risk_assessment', etc.
    resource_id UUID,
    
    ip_address VARCHAR(45),
    user_agent TEXT,
    
    details JSONB DEFAULT '{}',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Indexes for audit_logs
CREATE INDEX idx_audit_logs_user_id ON audit_logs(user_id);
CREATE INDEX idx_audit_logs_action ON audit_logs(action);
CREATE INDEX idx_audit_logs_resource_type ON audit_logs(resource_type);
CREATE INDEX idx_audit_logs_resource_id ON audit_logs(resource_id);
CREATE INDEX idx_audit_logs_created_at ON audit_logs(created_at DESC);

-- ============================================================================
-- TRIGGERS FOR UPDATED_AT
-- ============================================================================

-- Function to update updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Apply trigger to all tables with updated_at
CREATE TRIGGER update_users_updated_at BEFORE UPDATE ON users 
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_documents_updated_at BEFORE UPDATE ON documents 
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_clauses_updated_at BEFORE UPDATE ON clauses 
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_risk_assessments_updated_at BEFORE UPDATE ON risk_assessments 
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_annotations_updated_at BEFORE UPDATE ON annotations 
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_processing_jobs_updated_at BEFORE UPDATE ON processing_jobs 
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- ============================================================================
-- ROW LEVEL SECURITY (RLS) POLICIES (for Supabase)
-- ============================================================================

-- Enable RLS on all tables
ALTER TABLE users ENABLE ROW LEVEL SECURITY;
ALTER TABLE sessions ENABLE ROW LEVEL SECURITY;
ALTER TABLE documents ENABLE ROW LEVEL SECURITY;
ALTER TABLE clauses ENABLE ROW LEVEL SECURITY;
ALTER TABLE risk_assessments ENABLE ROW LEVEL SECURITY;
ALTER TABLE qa_history ENABLE ROW LEVEL SECURITY;
ALTER TABLE annotations ENABLE ROW LEVEL SECURITY;
ALTER TABLE processing_jobs ENABLE ROW LEVEL SECURITY;
ALTER TABLE audit_logs ENABLE ROW LEVEL SECURITY;

-- Users can read their own profile
CREATE POLICY users_select_own ON users FOR SELECT
    USING (auth.uid() = id);

-- Users can update their own profile
CREATE POLICY users_update_own ON users FOR UPDATE
    USING (auth.uid() = id);

-- Users can view their own documents
CREATE POLICY documents_select_own ON documents FOR SELECT
    USING (auth.uid() = user_id);

-- Users can insert their own documents
CREATE POLICY documents_insert_own ON documents FOR INSERT
    WITH CHECK (auth.uid() = user_id);

-- Users can update their own documents
CREATE POLICY documents_update_own ON documents FOR UPDATE
    USING (auth.uid() = user_id);

-- Users can delete their own documents
CREATE POLICY documents_delete_own ON documents FOR DELETE
    USING (auth.uid() = user_id);

-- Similar policies for other tables (clauses, risk_assessments, qa_history, annotations)
-- These will inherit from documents through foreign keys

CREATE POLICY clauses_select_own ON clauses FOR SELECT
    USING (EXISTS (
        SELECT 1 FROM documents 
        WHERE documents.id = clauses.document_id 
        AND documents.user_id = auth.uid()
    ));

CREATE POLICY risk_assessments_select_own ON risk_assessments FOR SELECT
    USING (EXISTS (
        SELECT 1 FROM documents 
        WHERE documents.id = risk_assessments.document_id 
        AND documents.user_id = auth.uid()
    ));

CREATE POLICY qa_history_select_own ON qa_history FOR SELECT
    USING (auth.uid() = user_id);

CREATE POLICY qa_history_insert_own ON qa_history FOR INSERT
    WITH CHECK (auth.uid() = user_id);

CREATE POLICY annotations_select_own ON annotations FOR SELECT
    USING (auth.uid() = user_id);

CREATE POLICY annotations_insert_own ON annotations FOR INSERT
    WITH CHECK (auth.uid() = user_id);

-- ============================================================================
-- USEFUL VIEWS
-- ============================================================================

-- View: Document summary with risk stats
CREATE OR REPLACE VIEW document_summary AS
SELECT 
    d.id,
    d.user_id,
    d.filename,
    d.document_type,
    d.status,
    d.overall_risk_score,
    d.risk_level,
    d.created_at,
    d.updated_at,
    COUNT(DISTINCT c.id) as clause_count,
    COUNT(DISTINCT r.id) as risk_count,
    COUNT(DISTINCT CASE WHEN r.severity = 'critical' THEN r.id END) as critical_risks,
    COUNT(DISTINCT CASE WHEN r.severity = 'high' THEN r.id END) as high_risks,
    COUNT(DISTINCT CASE WHEN r.severity = 'medium' THEN r.id END) as medium_risks,
    COUNT(DISTINCT CASE WHEN r.severity = 'low' THEN r.id END) as low_risks
FROM documents d
LEFT JOIN clauses c ON d.id = c.document_id
LEFT JOIN risk_assessments r ON d.id = r.document_id
GROUP BY d.id;

-- View: User analytics
CREATE OR REPLACE VIEW user_analytics AS
SELECT 
    u.id as user_id,
    u.email,
    u.organization,
    COUNT(DISTINCT d.id) as document_count,
    COUNT(DISTINCT q.id) as qa_count,
    MAX(d.created_at) as last_upload_at,
    MAX(q.created_at) as last_question_at
FROM users u
LEFT JOIN documents d ON u.id = d.user_id
LEFT JOIN qa_history q ON u.id = q.user_id
GROUP BY u.id, u.email, u.organization;

-- ============================================================================
-- SAMPLE DATA (for testing)
-- ============================================================================

-- Insert a test admin user (password: 'admin123' - hashed with bcrypt)
INSERT INTO users (email, password_hash, full_name, role, organization, email_verified)
VALUES (
    'admin@clausecare.ai',
    '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYzpLHJ4O6e', -- bcrypt hash of 'admin123'
    'System Administrator',
    'admin',
    'ClauseCare AI',
    TRUE
) ON CONFLICT (email) DO NOTHING;

-- ============================================================================
-- COMMENTS AND DOCUMENTATION
-- ============================================================================

COMMENT ON TABLE users IS 'User accounts with authentication and RBAC';
COMMENT ON TABLE documents IS 'Uploaded legal documents with processing status and metadata';
COMMENT ON TABLE clauses IS 'Individual clauses extracted from documents with risk assessments';
COMMENT ON TABLE risk_assessments IS 'AI-generated risk assessments with SHAP explanations';
COMMENT ON TABLE qa_history IS 'Question-answer history with RAG retrieval metadata';
COMMENT ON TABLE annotations IS 'User annotations, comments, and highlights on documents';
COMMENT ON TABLE processing_jobs IS 'Background job tracking for async processing';
COMMENT ON TABLE audit_logs IS 'Audit trail for compliance and security';

-- Schema version tracking
CREATE TABLE IF NOT EXISTS schema_migrations (
    version INTEGER PRIMARY KEY,
    description TEXT,
    applied_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

INSERT INTO schema_migrations (version, description) 
VALUES (1, 'Initial schema with users, documents, clauses, risk_assessments, qa_history');
