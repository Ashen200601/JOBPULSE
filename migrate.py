"""One-off schema migration. Run once:

    python migrate.py

Safe to run more than once (every statement is guarded). It:
  - adds the roles table + User.role_id FK (carrying over old role strings)
  - adds UserProfile.nic
  - moves specialization from a single FK to a many-to-many
    (profile_specializations), carrying over existing values
  - resyncs the id sequences so INSERTs stop colliding with seed rows
"""

from sqlalchemy import text

from database.connection import Base, engine

from data.Role import Role
from data.User import User
from data.UserProfile import UserProfile
from data.Post import Post
from data.Specilizations import Specilizations
from data.Gig import Gig
from data.GigOrder import GigOrder


STATEMENTS = [

    """
    CREATE TABLE IF NOT EXISTS gigs (
        id            SERIAL PRIMARY KEY,
        user_id       INTEGER NOT NULL REFERENCES users(id),
        title         VARCHAR(200) NOT NULL,
        description   TEXT NOT NULL,
        price         VARCHAR(100) NOT NULL,
        delivery_time VARCHAR(100),
        category      VARCHAR(100),
        image_path    VARCHAR(500),
        status        INTEGER NOT NULL DEFAULT 1,
        created_at    TIMESTAMP NOT NULL DEFAULT now()
    )
    """,

    """
    CREATE TABLE IF NOT EXISTS gig_specializations (
        id                SERIAL PRIMARY KEY,
        gig_id            INTEGER NOT NULL REFERENCES gigs(id),
        specialization_id INTEGER NOT NULL REFERENCES specializations(id),
        CONSTRAINT uq_gig_specialization
            UNIQUE (gig_id, specialization_id)
    )
    """,

    """
    CREATE TABLE IF NOT EXISTS gig_orders (
        id            SERIAL PRIMARY KEY,
        gig_id        INTEGER NOT NULL REFERENCES gigs(id),
        client_id     INTEGER NOT NULL REFERENCES users(id),
        freelancer_id INTEGER NOT NULL REFERENCES users(id),
        description   TEXT NOT NULL,
        contact_no    VARCHAR(50),
        notes         TEXT,
        status        VARCHAR(20) NOT NULL DEFAULT 'pending',
        start_date    DATE,
        end_date      DATE,
        created_at    TIMESTAMP NOT NULL DEFAULT now()
    )
    """,


    # backfill freelancer_points from existing gig orders (idempotent —
    # recomputed from scratch: accepted tasks x10 + completed x15)
    """
    UPDATE users u
    SET freelancer_points = COALESCE((
        SELECT
            COUNT(*) FILTER (
                WHERE o.status IN
                    ('accepted', 'started', 'delivered', 'completed')
            ) * 10
            + COUNT(*) FILTER (WHERE o.status = 'completed') * 15
        FROM gig_orders o
        WHERE o.freelancer_id = u.id
    ), 0)
    """,

    """
    CREATE TABLE IF NOT EXISTS roles (
        id   SERIAL PRIMARY KEY,
        name VARCHAR(50) NOT NULL UNIQUE
    )
    """,

    """
    INSERT INTO roles (name)
    VALUES ('employee'), ('employer'), ('freelancer')
    ON CONFLICT (name) DO NOTHING
    """,

    """
    ALTER TABLE users
    ADD COLUMN IF NOT EXISTS role_id INTEGER REFERENCES roles(id)
    """,

    """
    DO $$
    BEGIN
        IF EXISTS (
            SELECT 1 FROM information_schema.columns
            WHERE table_name = 'users' AND column_name = 'role'
        ) THEN
            UPDATE users
            SET role_id = r.id
            FROM roles r
            WHERE lower(trim(users.role)) = r.name
              AND users.role_id IS NULL;
        END IF;
    END $$
    """,

    "ALTER TABLE users DROP COLUMN IF EXISTS role",

    """
    ALTER TABLE user_profiles
    ADD COLUMN IF NOT EXISTS nic VARCHAR(20)
    """,

    """
    ALTER TABLE user_profiles
    ADD COLUMN IF NOT EXISTS gender VARCHAR(10)
    """,

    """
    ALTER TABLE user_profiles
        ADD COLUMN IF NOT EXISTS employment_status VARCHAR(20),
        ADD COLUMN IF NOT EXISTS institution        VARCHAR(200)
    """,

    """
    ALTER TABLE user_profiles
        ADD COLUMN IF NOT EXISTS company_name        VARCHAR(200),
        ADD COLUMN IF NOT EXISTS company_description VARCHAR(1000),
        ADD COLUMN IF NOT EXISTS company_website     VARCHAR(300),
        ADD COLUMN IF NOT EXISTS company_location    VARCHAR(200)
    """,

    # employers no longer get a personal profile at signup, so name/
    # birthday must be optional (their row only carries company_* fields)
    "ALTER TABLE user_profiles ALTER COLUMN name DROP NOT NULL",
    "ALTER TABLE user_profiles ALTER COLUMN birthday DROP NOT NULL",

    # post points system
    """
    ALTER TABLE posts
    ADD COLUMN IF NOT EXISTS specialization_id INTEGER
        REFERENCES specializations(id)
    """,

    "ALTER TABLE posts ADD COLUMN IF NOT EXISTS category VARCHAR(50)",

    """
    ALTER TABLE posts
    ADD COLUMN IF NOT EXISTS points_awarded INTEGER NOT NULL DEFAULT 0
    """,

    """
    ALTER TABLE users
    ADD COLUMN IF NOT EXISTS points INTEGER NOT NULL DEFAULT 0
    """,

    """
    ALTER TABLE users
    ADD COLUMN IF NOT EXISTS freelancer_points INTEGER NOT NULL DEFAULT 0
    """,

    """
    CREATE TABLE IF NOT EXISTS cv_requests (
        id          SERIAL PRIMARY KEY,
        employer_id INTEGER NOT NULL REFERENCES users(id),
        employee_id INTEGER NOT NULL REFERENCES users(id),
        message     TEXT,
        status      VARCHAR(20) NOT NULL DEFAULT 'pending',
        created_at  TIMESTAMP NOT NULL DEFAULT now(),
        CONSTRAINT uq_cv_request UNIQUE (employer_id, employee_id)
    )
    """,

    """
    CREATE TABLE IF NOT EXISTS vacancy_applications (
        id          SERIAL PRIMARY KEY,
        vacancy_id  INTEGER NOT NULL REFERENCES vacancies(id),
        employee_id INTEGER NOT NULL REFERENCES users(id),
        message     TEXT,
        status      VARCHAR(20) NOT NULL DEFAULT 'pending',
        created_at  TIMESTAMP NOT NULL DEFAULT now(),
        CONSTRAINT uq_vacancy_application UNIQUE (vacancy_id, employee_id)
    )
    """,

    """
    DO $$
    BEGIN
        IF EXISTS (
            SELECT 1 FROM information_schema.tables
            WHERE table_name = 'profile_specializations'
        ) AND NOT EXISTS (
            SELECT 1 FROM information_schema.columns
            WHERE table_name = 'profile_specializations'
              AND column_name = 'id'
        ) THEN
            ALTER TABLE profile_specializations
            RENAME TO profile_specializations_old;
        END IF;
    END $$
    """,

    """
    CREATE TABLE IF NOT EXISTS profile_specializations (
        id                SERIAL PRIMARY KEY,
        user_profile_id   INTEGER NOT NULL REFERENCES user_profiles(id),
        specialization_id INTEGER NOT NULL REFERENCES specializations(id),
        CONSTRAINT uq_profile_specialization
            UNIQUE (user_profile_id, specialization_id)
    )
    """,

    """
    DO $$
    BEGIN
        IF EXISTS (
            SELECT 1 FROM information_schema.tables
            WHERE table_name = 'profile_specializations_old'
        ) THEN
            INSERT INTO profile_specializations (
                user_profile_id, specialization_id
            )
            SELECT user_profile_id, specialization_id
            FROM profile_specializations_old
            ON CONFLICT DO NOTHING;

            DROP TABLE profile_specializations_old;
        END IF;
    END $$
    """,

    """
    DO $$
    BEGIN
        IF EXISTS (
            SELECT 1 FROM information_schema.columns
            WHERE table_name = 'user_profiles'
              AND column_name = 'specialization_id'
        ) THEN
            INSERT INTO profile_specializations (
                user_profile_id, specialization_id
            )
            SELECT id, specialization_id
            FROM user_profiles
            WHERE specialization_id IS NOT NULL
            ON CONFLICT DO NOTHING;
        END IF;
    END $$
    """,

    """
    ALTER TABLE user_profiles
    DROP COLUMN IF EXISTS specialization_id
    """,

    """
    DO $$
    DECLARE
        t text;
    BEGIN
        FOREACH t IN ARRAY ARRAY[
            'users', 'user_profiles', 'posts', 'specializations',
            'roles', 'profile_specializations', 'vacancies',
            'vacancy_specializations', 'cv_requests',
            'vacancy_applications', 'gigs', 'gig_specializations',
            'gig_orders'
        ]
        LOOP
            IF EXISTS (
                SELECT 1 FROM information_schema.tables WHERE table_name = t
            ) THEN
                EXECUTE format(
                    'SELECT setval('
                    || 'pg_get_serial_sequence(%L, %L), '
                    || 'COALESCE((SELECT MAX(id) FROM %I), 0) + 1, false)',
                    t, 'id', t
                );
            END IF;
        END LOOP;
    END $$
    """,
]


def main():

    Base.metadata.create_all(bind=engine)

    with engine.begin() as conn:

        for statement in STATEMENTS:

            print(f"-> {' '.join(statement.split())[:90]}")

            conn.execute(text(statement))

    print("Migration complete.")


if __name__ == "__main__":
    main()
