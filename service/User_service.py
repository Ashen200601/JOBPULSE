from database.connection import SessionLocal
from data.User import User
from data.UserProfile import UserProfile
from data.Specilizations import Specilizations
from repository.user_repository import UserRepository


repository = UserRepository()


def user_register(
    email,
    password,
    full_name,
    birthday,
    nic,
    role_id,
    specialization_ids,
    gender=None,
    employment_status=None,
    institution=None
):

    db = SessionLocal()

    try:

        existing = db.query(User).filter(
            User.email == email
        ).first()

        if existing is not None:

            return None

        user = User(
            email=email,
            password=password,
            role_id=role_id
        )

        # employers don't get a personal profile at signup — they set up
        # a company profile after logging in instead
        if full_name:

            user.profile = UserProfile(
                name=full_name,
                birthday=birthday,
                nic=nic,
                gender=gender,
                employment_status=employment_status,
                institution=institution
            )

            if specialization_ids:

                user.profile.specializations = db.query(
                    Specilizations
                ).filter(
                    Specilizations.id.in_(specialization_ids)
                ).all()

        db.add(user)

        db.commit()

        db.refresh(user)

        return user

    except Exception as e:

        db.rollback()

        print(f"Error: {e}")

        return None

    finally:

        db.close()


def user_Login(email, password):

    user = repository.find_by_email(email)

    if user is None:
        return None

    if user.password == password:
        return user

    return None
