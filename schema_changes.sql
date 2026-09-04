-- Run once against the existing PostgreSQL database.
-- SQLAlchemy's create_all() creates the new "roles" table but does NOT
-- alter the existing "users" / "user_profiles" tables.
-- Easiest option: run `python migrate.py` instead of this file.

CREATE TABLE IF NOT EXISTS roles (
    id   SERIAL PRIMARY KEY,
    name VARCHAR(50) NOT NULL UNIQUE
);

INSERT INTO roles (name)
VALUES ('employee'), ('employer'), ('freelancer')
ON CONFLICT (name) DO NOTHING;

ALTER TABLE users ADD COLUMN IF NOT EXISTS role_id INTEGER REFERENCES roles(id);

-- carry over any existing role strings that match a role name
UPDATE users
SET role_id = r.id
FROM roles r
WHERE lower(trim(users.role)) = r.name
  AND users.role_id IS NULL;

ALTER TABLE users DROP COLUMN IF EXISTS role;

ALTER TABLE user_profiles ADD COLUMN IF NOT EXISTS nic VARCHAR(20);
ALTER TABLE user_profiles ALTER COLUMN specialization_id DROP NOT NULL;

-- many-to-many: a profile can have several specializations
CREATE TABLE IF NOT EXISTS profile_specializations (
    id                SERIAL PRIMARY KEY,
    user_profile_id   INTEGER NOT NULL REFERENCES user_profiles(id),
    specialization_id INTEGER NOT NULL REFERENCES specializations(id),
    CONSTRAINT uq_profile_specialization
        UNIQUE (user_profile_id, specialization_id)
);

-- carry over the existing single specialization on each profile
INSERT INTO profile_specializations (user_profile_id, specialization_id)
SELECT id, specialization_id
FROM user_profiles
WHERE specialization_id IS NOT NULL
ON CONFLICT DO NOTHING;

ALTER TABLE user_profiles DROP COLUMN IF EXISTS specialization_id;

-- resync id sequences with existing rows (fixes "duplicate key ... users_pkey")
SELECT setval(pg_get_serial_sequence('users','id'),            COALESCE((SELECT MAX(id) FROM users), 0) + 1,           false);
SELECT setval(pg_get_serial_sequence('user_profiles','id'),    COALESCE((SELECT MAX(id) FROM user_profiles), 0) + 1,   false);
SELECT setval(pg_get_serial_sequence('posts','id'),            COALESCE((SELECT MAX(id) FROM posts), 0) + 1,           false);
SELECT setval(pg_get_serial_sequence('specializations','id'),  COALESCE((SELECT MAX(id) FROM specializations), 0) + 1, false);
SELECT setval(pg_get_serial_sequence('roles','id'),            COALESCE((SELECT MAX(id) FROM roles), 0) + 1,           false);
SELECT setval(pg_get_serial_sequence('profile_specializations','id'), COALESCE((SELECT MAX(id) FROM profile_specializations), 0) + 1, false);
