from database.connection import SessionLocal
from data.Role import Role


ROLE_NAMES = [
    "employee",
    "employer",
    "freelancer"
]


def seed_roles():

    db = SessionLocal()

    try:

        if db.query(Role).count() == 0:

            db.add_all([
                Role(name=name)
                for name in ROLE_NAMES
            ])

            db.commit()

    finally:

        db.close()
