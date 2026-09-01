from database.connection import SessionLocal
from data.Role import Role


ROLE_NAMES = [
    "employee",
    "employer",
    "freelancer"
]



SPECIALIZATION_MATCH_POINTS = 10
SPECIALIZATION_MISMATCH_POINTS = 5


CATEGORY_POINTS = {
    "Professional Experience": 10,
    "Professional Qualification": 8,
    "Self Development": 7,
    "Entertainment": 3
}


def calculate_post_points(specialization_matches, category):

    specialization_score = (
        SPECIALIZATION_MATCH_POINTS
        if specialization_matches
        else SPECIALIZATION_MISMATCH_POINTS
    )

    category_score = CATEGORY_POINTS.get(category, 0)

    return specialization_score * category_score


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
