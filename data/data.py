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



FREELANCER_POST_CATEGORY = "Entertainment"



GIG_CATEGORIES = [
    "Graphics & Design",
    "Programming & Tech",
    "Digital Marketing",
    "Writing & Translation",
    "Video & Animation",
    "Music & Audio",
    "Business",
    "Photography",
    "Data",
    "Other"
]


# gig order / task lifecycle
GIG_ORDER_STATUS_LABELS = {
    "pending": "Waiting for freelancer",
    "accepted": "Accepted",
    "started": "In progress",
    "delivered": "Delivered — awaiting confirmation",
    "completed": "Completed",
    "declined": "Declined"
}


# freelancer points — a SEPARATE system from the employee post points.
# A freelancer earns points from gig tasks, not from posts.
GIG_TASK_ACCEPTED_POINTS = 10
GIG_TASK_COMPLETED_POINTS = 15

# a task counts as "accepted" once the freelancer has taken it on
GIG_ACCEPTED_STATUSES = [
    "accepted",
    "started",
    "delivered",
    "completed"
]


def calculate_freelancer_points(accepted_tasks, completed_tasks):

    return (
        accepted_tasks * GIG_TASK_ACCEPTED_POINTS
        + completed_tasks * GIG_TASK_COMPLETED_POINTS
    )


def competition_ranking(rows):

    # rows: (id, score) pairs already sorted by score desc.
    # Ties share a rank (1, 2, 2, 4 ...). Returns {id: rank}.
    rank_by_id = {}

    previous_score = None

    current_rank = 0

    for position, (row_id, score) in enumerate(rows, start=1):

        if score != previous_score:

            current_rank = position

            previous_score = score

        rank_by_id[row_id] = current_rank

    return rank_by_id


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
