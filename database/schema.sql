-- Reference schema (managed by SQLAlchemy + Alembic)
-- See backend/app/models/ for canonical definitions

CREATE TYPE user_role AS ENUM ('admin', 'user');

CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    hashed_password VARCHAR(255) NOT NULL,
    full_name VARCHAR(255) NOT NULL,
    role user_role DEFAULT 'user',
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE employers (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    district VARCHAR(100),
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE workers (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    age INTEGER,
    district VARCHAR(100),
    experience_years FLOAT DEFAULT 0,
    skill_tier VARCHAR(50),
    reputation_score FLOAT DEFAULT 3,
    profile_notes TEXT,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE jobs (
    id SERIAL PRIMARY KEY,
    employer_id INTEGER REFERENCES employers(id),
    job_role_id INTEGER,
    title VARCHAR(255) NOT NULL,
    description TEXT,
    payment_unit VARCHAR(50),
    offered_wage_min FLOAT,
    offered_wage_max FLOAT,
    computed_fair_wage FLOAT,
    inferred_skill_tier VARCHAR(50),
    wage_explanation TEXT,
    urgency VARCHAR(50),
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_jobs_title ON jobs(title);
CREATE INDEX idx_workers_skill ON workers(skill_tier);
