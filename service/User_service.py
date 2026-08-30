from data.User import User
from repository.user_repository import UserRepository


repository = UserRepository()


def user_register(email, password):

    try:

        user = User(
            email=email,
            password=password
        )

        repository.save(user)

        return user

    except Exception as e:

        print(f"Error: {e}")

        return None


def user_Login(email, password):

    user = repository.find_by_email(email)

    if user is None:
        return None

    if user.password == password:
        return user

    return None