CREATE TABLE IF NOT EXISTS projects (
    id SERIAL PRIMARY KEY,
    name VARCHAR(128),
    namespace VARCHAR(256),
    status VARCHAR(32) NOT NULL DEFAULT 'uploaded',
    video_path VARCHAR(1024),
    transcript TEXT,
    requirements JSONB,
    srs_markdown TEXT,
    generated_paths JSONB,
    error_message TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS ix_projects_status ON projects(status);
CREATE INDEX IF NOT EXISTS ix_projects_created_at ON projects(created_at DESC);
