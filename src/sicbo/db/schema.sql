-- Sic Bo Mini — SQLite schema
-- WAL mode must be enabled at connection time: PRAGMA journal_mode=WAL;
-- All writes to data_dir (SSD), never to the UWF-protected system drive.

CREATE TABLE IF NOT EXISTS staff (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    name        TEXT    NOT NULL,
    pin_hash    TEXT    NOT NULL,   -- bcrypt hash
    role        TEXT    NOT NULL DEFAULT 'operator',
    active      INTEGER NOT NULL DEFAULT 1
);

-- Every manual credit issuance: who issued, to which member reference, how many plays.
-- member_ref is a free-text reference string; it is NOT linked to the real points system.
CREATE TABLE IF NOT EXISTS credit_issues (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    staff_id    INTEGER NOT NULL REFERENCES staff(id),
    member_ref  TEXT    NOT NULL,
    plays       INTEGER NOT NULL CHECK (plays > 0),
    note        TEXT,
    created_at  TEXT    NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now'))
);

CREATE TABLE IF NOT EXISTS sessions (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    credit_issue_id  INTEGER NOT NULL REFERENCES credit_issues(id),
    plays_remaining  INTEGER NOT NULL CHECK (plays_remaining >= 0),
    opened_at        TEXT    NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now')),
    closed_at        TEXT
);

CREATE TABLE IF NOT EXISTS rounds (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id      INTEGER NOT NULL REFERENCES sessions(id),
    state           TEXT    NOT NULL DEFAULT 'PENDING',
                            -- PENDING | RESOLVED | FAULT
    bet_choice      TEXT,   -- TAI | XIU | BO_BA | NULL (not yet bet)
    die_1           INTEGER CHECK (die_1 BETWEEN 1 AND 6),
    die_2           INTEGER CHECK (die_2 BETWEEN 1 AND 6),
    die_3           INTEGER CHECK (die_3 BETWEEN 1 AND 6),
    total           INTEGER,
    tier            TEXT,   -- DAC_BIET | NHAT | NHI | KHUYEN_KHICH
    upgraded        INTEGER NOT NULL DEFAULT 0,  -- 1 if bet_choice was correct
    prize_code      TEXT,
    image_path      TEXT,
    image_sha256    TEXT,
    reshake_count   INTEGER NOT NULL DEFAULT 0,
    started_at      TEXT    NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now')),
    resolved_at     TEXT
);

CREATE INDEX IF NOT EXISTS idx_rounds_session ON rounds(session_id);
CREATE INDEX IF NOT EXISTS idx_rounds_state   ON rounds(state);
CREATE INDEX IF NOT EXISTS idx_rounds_started ON rounds(started_at);
CREATE INDEX IF NOT EXISTS idx_credits_staff  ON credit_issues(staff_id);
