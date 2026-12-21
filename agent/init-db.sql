-- MainStay — channel database
-- Run: sqlite3 agent/mainstay.db < agent/init-db.sql
--
-- This schema is the channel's operating system: assets, posts, captions,
-- analytics, and the weekly music Top-3. The channel keeps its name
-- (@mainstay); its editorial concept can broaden without changing this
-- schema. Artist roster/content are tracked separately in seed data and
-- Content-data/.

PRAGMA journal_mode=WAL;
PRAGMA foreign_keys=ON;

-- ─────────────────────────────────────────
-- ARTISTS (roster the channel currently presents)
-- ─────────────────────────────────────────
CREATE TABLE IF NOT EXISTS artists (
  id                INTEGER PRIMARY KEY AUTOINCREMENT,
  name              TEXT NOT NULL,
  genre             TEXT,
  instagram_handle  TEXT,
  tiktok_handle     TEXT,
  active_campaign   BOOLEAN DEFAULT 1,
  notes             TEXT,
  created_at         DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- ─────────────────────────────────────────
-- ASSETS (content inventory)
-- ─────────────────────────────────────────
CREATE TABLE IF NOT EXISTS assets (
  id                 INTEGER PRIMARY KEY AUTOINCREMENT,
  artist_id          INTEGER REFERENCES artists(id),
  filename           TEXT NOT NULL,
  filepath           TEXT NOT NULL UNIQUE,
  asset_type         TEXT CHECK(asset_type IN ('image','video','audio')),
  duration_seconds   INTEGER,
  file_size_kb       INTEGER,
  track_name         TEXT,
  posted_tiktok      BOOLEAN DEFAULT 0,
  posted_instagram   BOOLEAN DEFAULT 0,
  posted_whatsapp    BOOLEAN DEFAULT 0,
  last_posted_at     DATETIME,
  created_at         DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- ─────────────────────────────────────────
-- POSTS (scheduled + published log)
-- ─────────────────────────────────────────
CREATE TABLE IF NOT EXISTS posts (
  id              INTEGER PRIMARY KEY AUTOINCREMENT,
  asset_id        INTEGER REFERENCES assets(id),
  artist_id       INTEGER REFERENCES artists(id),
  platform        TEXT CHECK(platform IN (
                    'tiktok',
                    'instagram_reel',
                    'instagram_story',
                    'instagram_feed',
                    'whatsapp'
                  )),
  post_type       TEXT CHECK(post_type IN (
                    'promo','announcement','top3',
                    'story','reel','video','image'
                  )),
  scheduled_date  DATE,
  scheduled_time  TIME,
  status          TEXT CHECK(status IN (
                    'scheduled','published',
                    'skipped','failed','manual-required'
                  )) DEFAULT 'scheduled',
  published_at    DATETIME,
  screenshot_path TEXT,
  notes           TEXT,
  created_at      DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- ─────────────────────────────────────────
-- CAPTIONS
-- ─────────────────────────────────────────
CREATE TABLE IF NOT EXISTS captions (
  id            INTEGER PRIMARY KEY AUTOINCREMENT,
  post_id       INTEGER REFERENCES posts(id),
  platform      TEXT,
  hook_line     TEXT,
  body_copy     TEXT,
  call_to_action TEXT,
  hashtags      TEXT,
  full_caption  TEXT,
  created_at    DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- ─────────────────────────────────────────
-- ANALYTICS
-- ─────────────────────────────────────────
CREATE TABLE IF NOT EXISTS analytics (
  id                INTEGER PRIMARY KEY AUTOINCREMENT,
  post_id           INTEGER REFERENCES posts(id),
  platform          TEXT,
  views             INTEGER DEFAULT 0,
  likes             INTEGER DEFAULT 0,
  shares            INTEGER DEFAULT 0,
  comments          INTEGER DEFAULT 0,
  follows_gained    INTEGER DEFAULT 0,
  observation_notes TEXT,
  recorded_at       DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- ─────────────────────────────────────────
-- WEEKLY REPORTS
-- ─────────────────────────────────────────
CREATE TABLE IF NOT EXISTS weekly_reports (
  id           INTEGER PRIMARY KEY AUTOINCREMENT,
  week_label   TEXT NOT NULL,
  top1_artist  TEXT,
  top2_artist  TEXT,
  top3_artist  TEXT,
  report_path  TEXT,
  generated_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- ─────────────────────────────────────────
-- SEED DATA — roster the channel currently presents
--─────────────────────────────────────────
INSERT OR IGNORE INTO artists (id, name, genre, instagram_handle, tiktok_handle, notes) VALUES
(1, 'Delah Dube',  'R&B / Soul',      '@delahdube',  '@delahdube',
   'Track: Songbird (Interlude). Singer-songwriter from SA.'),
(2, 'GOLIDE',      'Hip-Hop / Street', '@golide_sa',  '@golide_sa',
   'Track: They Talk ft. Just Sam, Dukii, Lawkiid, Mbatha. Vaal-based.');

-- Useful views
CREATE VIEW IF NOT EXISTS unposted_assets AS
SELECT a.*, ar.name as artist_name
FROM assets a
JOIN artists ar ON a.artist_id = ar.id
WHERE a.posted_tiktok = 0
   OR a.posted_instagram = 0
   OR a.posted_whatsapp = 0;

CREATE VIEW IF NOT EXISTS this_week_schedule AS
SELECT p.*, c.full_caption, a.filename, ar.name as artist_name
FROM posts p
LEFT JOIN captions c ON c.post_id = p.id
LEFT JOIN assets a ON a.id = p.asset_id
LEFT JOIN artists ar ON ar.id = p.artist_id
WHERE p.scheduled_date BETWEEN date('now','weekday 0','-6 days') AND date('now','weekday 0');

-- ─────────────────────────────────────────
-- WEEKLY TOP 3 (YouTube-only feature)
-- ─────────────────────────────────────────
CREATE TABLE IF NOT EXISTS weekly_top3_packages (
  id                TEXT PRIMARY KEY CHECK(length(trim(id)) > 0),
  week_label        TEXT NOT NULL UNIQUE,
  video_ref         TEXT,
  title             TEXT,
  description       TEXT,
  thumbnail_ref     TEXT,
  status            TEXT NOT NULL DEFAULT 'draft' CHECK(status IN (
                      'draft','review','approved','publishing',
                      'published','rejected','unresolved'
                    )),
  approved_by       TEXT,
  approved_at       DATETIME,
  created_at        DATETIME DEFAULT CURRENT_TIMESTAMP,
  updated_at        DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS weekly_top3_tracks (
  id                  INTEGER PRIMARY KEY AUTOINCREMENT,
  package_id          TEXT NOT NULL REFERENCES weekly_top3_packages(id) ON DELETE CASCADE,
  position            INTEGER NOT NULL CHECK(position IN (1,2,3)),
  track_title         TEXT NOT NULL,
  artist_name         TEXT NOT NULL,
  editorial_source    TEXT NOT NULL,
  rights_confirmed_by TEXT,
  rights_confirmed_at DATETIME,
  UNIQUE(package_id, position),
  UNIQUE(package_id, track_title, artist_name)
);

CREATE TABLE IF NOT EXISTS weekly_top3_clearances (
  id             INTEGER PRIMARY KEY AUTOINCREMENT,
  package_id     TEXT NOT NULL REFERENCES weekly_top3_packages(id) ON DELETE CASCADE,
  media_ref      TEXT NOT NULL,
  rights_status  TEXT NOT NULL DEFAULT 'pending' CHECK(rights_status IN ('pending','confirmed')),
  confirmed_by   TEXT,
  confirmed_at   DATETIME,
  UNIQUE(package_id, media_ref),
  CHECK (
    (rights_status = 'confirmed' AND confirmed_by IS NOT NULL AND confirmed_at IS NOT NULL)
    OR (rights_status = 'pending')
  )
);

CREATE TABLE IF NOT EXISTS youtube_publication_attempts (
  id                INTEGER PRIMARY KEY AUTOINCREMENT,
  package_id        TEXT NOT NULL REFERENCES weekly_top3_packages(id) ON DELETE CASCADE,
  channel_identity  TEXT NOT NULL,
  status            TEXT NOT NULL DEFAULT 'pending' CHECK(status IN (
                      'pending','published','rejected','unresolved'
                    )),
  youtube_video_ref  TEXT,
  attempted_at      DATETIME DEFAULT CURRENT_TIMESTAMP,
  confirmed_at      DATETIME,
  outcome_note      TEXT,
  CHECK (status <> 'published' OR youtube_video_ref IS NOT NULL),
  CHECK (
    (status IN ('rejected','unresolved') AND outcome_note IS NOT NULL)
    OR (status IN ('pending','published'))
  )
);

CREATE UNIQUE INDEX IF NOT EXISTS idx_one_published_per_package
  ON youtube_publication_attempts(package_id)
  WHERE status = 'published';

-- ────────────────────────────────────────────────
-- ARTIST SPOTLIGHT PACKAGES (local, no publishing)
-- ────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS artist_spotlight_packages (
  id                  TEXT PRIMARY KEY CHECK(length(trim(id)) > 0),
  artist_name         TEXT NOT NULL CHECK(length(trim(artist_name)) > 0),
  artist_content_folder TEXT NOT NULL CHECK(
                        length(trim(artist_content_folder)) > 0
                        AND replace(artist_content_folder, '\\', '/') LIKE 'Content-data/%'
                      ),
  created_by          TEXT NOT NULL CHECK(length(trim(created_by)) > 0),
  created_at          DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  status              TEXT NOT NULL DEFAULT 'draft' CHECK(status IN (
                        'draft','review','approved','finalizing','finalized','incomplete'
                      )),
  approved_by         TEXT,
  approved_at         DATETIME,
  finalized_at        DATETIME,
  output_location     TEXT,
  notes               TEXT,
  updated_at          DATETIME DEFAULT CURRENT_TIMESTAMP,
  CHECK (
    (status IN ('approved','finalizing','finalized') AND approved_by IS NOT NULL AND approved_at IS NOT NULL)
    OR (status IN ('draft','review','incomplete'))
  ),
  CHECK (
    (status = 'finalized' AND finalized_at IS NOT NULL AND output_location IS NOT NULL
      AND replace(output_location, '\\', '/') LIKE 'Content-data/%')
    OR (status <> 'finalized')
  ),
  CHECK (status <> 'incomplete' OR (notes IS NOT NULL AND length(trim(notes)) > 0))
);

CREATE TABLE IF NOT EXISTS artist_spotlight_song_entries (
  id                  INTEGER PRIMARY KEY AUTOINCREMENT,
  package_id          TEXT NOT NULL REFERENCES artist_spotlight_packages(id) ON DELETE CASCADE,
  position            INTEGER NOT NULL CHECK(position BETWEEN 1 AND 3),
  song_title          TEXT NOT NULL CHECK(length(trim(song_title)) > 0),
  artist_name         TEXT NOT NULL CHECK(length(trim(artist_name)) > 0),
  source_audio_ref    TEXT NOT NULL CHECK(length(trim(source_audio_ref)) > 0),
  existing_video_ref  TEXT,
  visual_treatment    TEXT NOT NULL CHECK(visual_treatment IN ('existing_video','generated_visualiser')),
  editorial_source    TEXT NOT NULL CHECK(length(trim(editorial_source)) > 0),
  rights_confirmed_by TEXT,
  rights_confirmed_at DATETIME,
  UNIQUE(package_id, position),
  UNIQUE(package_id, song_title, artist_name),
  CHECK (
    (visual_treatment = 'existing_video' AND existing_video_ref IS NOT NULL AND length(trim(existing_video_ref)) > 0)
    OR (visual_treatment = 'generated_visualiser')
  )
);

CREATE TABLE IF NOT EXISTS artist_spotlight_asset_sets (
  id                INTEGER PRIMARY KEY AUTOINCREMENT,
  package_id        TEXT NOT NULL REFERENCES artist_spotlight_packages(id) ON DELETE CASCADE,
  song_position     INTEGER NOT NULL CHECK(song_position BETWEEN 1 AND 3),
  video_asset_ref   TEXT,
  voiceover_ref     TEXT,
  captions_ref      TEXT,
  graphics_ref      TEXT,
  preparation_status TEXT NOT NULL DEFAULT 'pending' CHECK(preparation_status IN (
                       'pending','ready','missing','failed'
                     )),
  output_path       TEXT,
  UNIQUE(package_id, song_position),
  FOREIGN KEY (package_id, song_position)
    REFERENCES artist_spotlight_song_entries(package_id, position) ON DELETE CASCADE,
  CHECK (
    (preparation_status = 'ready'
      AND video_asset_ref IS NOT NULL AND length(trim(video_asset_ref)) > 0
      AND voiceover_ref IS NOT NULL AND length(trim(voiceover_ref)) > 0
      AND captions_ref IS NOT NULL AND length(trim(captions_ref)) > 0
      AND graphics_ref IS NOT NULL AND length(trim(graphics_ref)) > 0)
    OR (preparation_status <> 'ready')
  )
);

CREATE TABLE IF NOT EXISTS artist_spotlight_rights_confirmations (
  id             INTEGER PRIMARY KEY AUTOINCREMENT,
  package_id     TEXT NOT NULL REFERENCES artist_spotlight_packages(id) ON DELETE CASCADE,
  item_ref       TEXT NOT NULL CHECK(length(trim(item_ref)) > 0),
  rights_status  TEXT NOT NULL DEFAULT 'pending' CHECK(rights_status IN ('pending','confirmed')),
  confirmed_by   TEXT,
  confirmed_at   DATETIME,
  notes          TEXT,
  UNIQUE(package_id, item_ref),
  CHECK (
    (rights_status = 'confirmed' AND confirmed_by IS NOT NULL AND confirmed_at IS NOT NULL)
    OR (rights_status = 'pending')
  )
);

CREATE TRIGGER IF NOT EXISTS trg_artist_spotlight_song_artist_match
BEFORE INSERT ON artist_spotlight_song_entries
FOR EACH ROW
BEGIN
  SELECT CASE
    WHEN (SELECT artist_name FROM artist_spotlight_packages WHERE id = NEW.package_id) IS NULL
      THEN RAISE(ABORT, 'spotlight package not found')
    WHEN lower(trim((SELECT artist_name FROM artist_spotlight_packages WHERE id = NEW.package_id))) <> lower(trim(NEW.artist_name))
      THEN RAISE(ABORT, 'song artist must match spotlight package artist')
  END;
END;

CREATE TRIGGER IF NOT EXISTS trg_artist_spotlight_song_artist_match_update
BEFORE UPDATE ON artist_spotlight_song_entries
FOR EACH ROW
BEGIN
  SELECT CASE
    WHEN (SELECT artist_name FROM artist_spotlight_packages WHERE id = NEW.package_id) IS NULL
      THEN RAISE(ABORT, 'spotlight package not found')
    WHEN lower(trim((SELECT artist_name FROM artist_spotlight_packages WHERE id = NEW.package_id))) <> lower(trim(NEW.artist_name))
      THEN RAISE(ABORT, 'song artist must match spotlight package artist')
  END;
END;

DROP TRIGGER IF EXISTS trg_artist_spotlight_finalize_requires_five_songs;
CREATE TRIGGER IF NOT EXISTS trg_artist_spotlight_finalize_requires_three_songs
BEFORE UPDATE ON artist_spotlight_packages
FOR EACH ROW
WHEN NEW.status IN ('approved','finalizing','finalized')
BEGIN
  SELECT CASE
    WHEN (SELECT COUNT(*) FROM artist_spotlight_song_entries WHERE package_id = NEW.id) <> 3
      THEN RAISE(ABORT, 'spotlight package requires exactly 3 song entries before approval/finalization')
    WHEN (SELECT COUNT(*) FROM artist_spotlight_song_entries
          WHERE package_id = NEW.id AND rights_confirmed_by IS NOT NULL AND rights_confirmed_at IS NOT NULL) <> 3
      THEN RAISE(ABORT, 'all 3 song entries must have rights confirmation before approval/finalization')
    WHEN (SELECT COUNT(*) FROM artist_spotlight_asset_sets
          WHERE package_id = NEW.id AND preparation_status = 'ready') <> 3
      THEN RAISE(ABORT, 'all 3 song asset sets must be ready before approval/finalization')
    WHEN EXISTS (
      SELECT 1 FROM artist_spotlight_rights_confirmations
      WHERE package_id = NEW.id AND rights_status <> 'confirmed'
    )
      THEN RAISE(ABORT, 'all rights confirmations must be confirmed before approval/finalization')
    WHEN (SELECT COUNT(*) FROM artist_spotlight_rights_confirmations WHERE package_id = NEW.id) = 0
      THEN RAISE(ABORT, 'rights confirmations are required before approval/finalization')
  END;
END;
