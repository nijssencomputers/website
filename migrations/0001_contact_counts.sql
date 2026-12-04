-- Only aggregate counts: no raw event rows, identity, referrer or sub-day time.
CREATE TABLE IF NOT EXISTS contact_counts (
  day TEXT NOT NULL CHECK (day GLOB '[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]'),
  button TEXT NOT NULL CHECK (length(button) BETWEEN 1 AND 128),
  count INTEGER NOT NULL DEFAULT 0 CHECK (count >= 0),
  PRIMARY KEY (day, button)
) WITHOUT ROWID;
