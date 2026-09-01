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


STATEMENTS = [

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
            'roles', 'profile_specializations'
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
