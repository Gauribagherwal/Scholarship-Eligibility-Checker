-- 1. USERS
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    is_admin INTEGER NOT NULL DEFAULT 0 CHECK (is_admin IN (0, 1)),
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);

-- 2. STUDENT PROFILES
CREATE TABLE IF NOT EXISTS student_profiles (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL UNIQUE,
    date_of_birth TEXT NOT NULL,
    gender TEXT,
    state TEXT NOT NULL,
    category TEXT NOT NULL,
    annual_family_income REAL NOT NULL CHECK (annual_family_income >= 0),
    marks_percentage REAL NOT NULL CHECK (marks_percentage BETWEEN 0 AND 100),
    course_name TEXT NOT NULL,
    course_level TEXT NOT NULL,
    college_name TEXT NOT NULL,
    university_name TEXT,
    current_year INTEGER,
    updated_at TEXT NOT NULL DEFAULT (datetime('now')),
    FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
);

-- 3. SCHOLARSHIPS
CREATE TABLE IF NOT EXISTS scholarships (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    provider TEXT NOT NULL,
    description TEXT,
    amount REAL,
    amount_note TEXT,
    eligibility_summary TEXT,
    min_marks_percent REAL,
    max_family_income REAL,
    course_level TEXT,
    deadline TEXT,
    official_link TEXT,
    is_sample_data INTEGER NOT NULL DEFAULT 1 CHECK (is_sample_data IN (0, 1)),
    is_verified INTEGER NOT NULL DEFAULT 0 CHECK (is_verified IN (0, 1)),
    source_note TEXT,
    is_active INTEGER NOT NULL DEFAULT 1 CHECK (is_active IN (0, 1)),
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);

-- 4. SCHOLARSHIP CATEGORIES
CREATE TABLE IF NOT EXISTS scholarship_categories (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    scholarship_id INTEGER NOT NULL,
    category TEXT NOT NULL,
    UNIQUE (scholarship_id, category),
    FOREIGN KEY (scholarship_id) REFERENCES scholarships (id) ON DELETE CASCADE
);

-- 5. SCHOLARSHIP STATES
CREATE TABLE IF NOT EXISTS scholarship_states (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    scholarship_id INTEGER NOT NULL,
    state TEXT NOT NULL,
    UNIQUE (scholarship_id, state),
    FOREIGN KEY (scholarship_id) REFERENCES scholarships (id) ON DELETE CASCADE
);

-- 6. REQUIRED DOCUMENTS
CREATE TABLE IF NOT EXISTS required_documents (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    scholarship_id INTEGER NOT NULL,
    document_name TEXT NOT NULL,
    FOREIGN KEY (scholarship_id) REFERENCES scholarships (id) ON DELETE CASCADE
);

-- 7. SAVED SCHOLARSHIPS
CREATE TABLE IF NOT EXISTS saved_scholarships (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    scholarship_id INTEGER NOT NULL,
    saved_at TEXT NOT NULL DEFAULT (datetime('now')),
    UNIQUE (user_id, scholarship_id),
    FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE,
    FOREIGN KEY (scholarship_id) REFERENCES scholarships (id) ON DELETE CASCADE
);

-- 8. APPLICATIONS
CREATE TABLE IF NOT EXISTS applications (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    scholarship_id INTEGER NOT NULL,
    status TEXT NOT NULL DEFAULT 'Not Started'
        CHECK (status IN ('Not Started', 'In Progress', 'Submitted', 'Approved', 'Rejected')),
    notes TEXT,
    updated_at TEXT NOT NULL DEFAULT (datetime('now')),
    UNIQUE (user_id, scholarship_id),
    FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE,
    FOREIGN KEY (scholarship_id) REFERENCES scholarships (id) ON DELETE CASCADE
);

-- 9. STUDENT DOCUMENTS
CREATE TABLE IF NOT EXISTS student_documents (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    document_name TEXT NOT NULL,
    is_ready INTEGER NOT NULL DEFAULT 0 CHECK (is_ready IN (0, 1)),
    UNIQUE (user_id, document_name),
    FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
);

-- 10. EMAIL LOGS
CREATE TABLE IF NOT EXISTS email_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    subject TEXT NOT NULL,
    status TEXT NOT NULL CHECK (status IN ('sent', 'failed')),
    sent_at TEXT NOT NULL DEFAULT (datetime('now')),
    FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE SET NULL
);

-- INDEXES
CREATE INDEX IF NOT EXISTS idx_scholarships_name ON scholarships (name);
CREATE INDEX IF NOT EXISTS idx_saved_user ON saved_scholarships (user_id);
CREATE INDEX IF NOT EXISTS idx_applications_user ON applications (user_id);
