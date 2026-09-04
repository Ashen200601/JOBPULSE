from sqlalchemy.orm import joinedload

from database.connection import SessionLocal
from data.User import User


class UserRepository:

    def save(self, user):

        db = SessionLocal()

        try:
            db.add(user)
            db.commit()
            db.refresh(user)

            return user

        except Exception:
            db.rollback()
            raise

        finally:
            db.close()

    def find_all(self):

        db = SessionLocal()

        try:
            return db.query(User).all()

        finally:
            db.close()

    def find_by_username(self, username):

        db = SessionLocal()

        try:
            return db.query(User).filter(
                User.username == username
            ).first()

        finally:
            db.close()

    def find_by_email(self, email):

        db = SessionLocal()

        try:
            return db.query(User).options(
                joinedload(User.role)
            ).filter(
                User.email == email
            ).first()

        finally:
            db.close()